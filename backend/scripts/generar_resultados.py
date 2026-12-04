import json
import os
from pathlib import Path

from geo.catastro import parcelas_por_refcat, parcelas_por_bbox
from geo.crs import transformar_crs, validar_crs
from geo.cruce import cruzar
from geo.geometria import cargar_wkt, superficie_m2, validar_geometria
from geo.errores import EntradaInvalida
from pyproj import Geod

URL_CATASTRO = os.environ.get("CATASTRO_WFS_URL", "http://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx")
SALIDA = Path(__file__).resolve().parents[2] / "resultados.json"

PINAREJOS_WKT = "POLYGON ((577778.48 4455865.50, 578228.48 4455865.50, 578228.48 4456065.50, 578008.48 4456065.50, 578008.48 4456265.50, 577778.48 4456265.50, 577778.48 4455865.50))"
PINAREJOS_CRS = "EPSG:23030"
OTRAS_REFCATS = ["27023A14100219", "38043A01700438"]
DUDOSA_WKT = "POLYGON ((578000 4456000, 578300 4456300, 578300 4456000, 578000 4456300, 578000 4456000))"
DUDOSA_CRS = None

def pregunta_1_y_2():
    crs = validar_crs(PINAREJOS_CRS)
    finca = cargar_wkt(PINAREJOS_WKT)
    validar_geometria(finca)
    finca_4258 = transformar_crs(finca, crs, "EPSG:4258")

    superficie_ha = superficie_m2(finca_4258) / 10000
    resultado = parcelas_por_bbox(URL_CATASTRO, finca_4258.bounds)

    if resultado.estado != "ok":
        raise RuntimeError(f"Catastro: {resultado.estado} – {resultado.motivo}")

    cruces = cruzar(finca_4258, resultado.parcelas)

    parcelas = [
        {"refcat": c.refcat, "ha_dentro": round(c.ha_dentro, 4), "pct_finca": round(c.pct_finca, 2), "pct_parcela": round(c.pct_parcela, 2)} 
        for c in cruces
    ]

    parcelas = sorted(parcelas, key=lambda p: p["pct_finca"], reverse=True)

    return superficie_ha, parcelas

def pregunta_3():
    otras = {}
    for refcat in OTRAS_REFCATS:
        resultado = parcelas_por_refcat(URL_CATASTRO, refcat)

        if resultado.estado != "ok":
            raise RuntimeError(f"Catastro: {resultado.estado} – {resultado.motivo}")

        parcela = resultado.parcelas[0]
        superficie_calculada_m2 = superficie_m2(parcela.geometria)

        area_huso30 = transformar_crs(parcela.geometria, "EPSG:4258", "EPSG:25830").area
        area_geo = abs(Geod(ellps="GRS80").geometry_area_perimeter(parcela.geometria)[0])

        otras[refcat] = {
            "superficie_calculada_m2": round(superficie_calculada_m2, 2),
            "superficie_catastro_m2": round(parcela.area_catastro_m2, 2),
        }

    return otras

def pregunta_4():
    motivos = []

    try:
        crs = validar_crs(DUDOSA_CRS)
    except EntradaInvalida as e:
        motivos.append(str(e))

    try:
        finca = cargar_wkt(DUDOSA_WKT)
        validar_geometria(finca)
    except EntradaInvalida as e:
        motivos.append(str(e))

    if motivos:
        return {"aceptada": False, "superficie_ha": None, "motivo": " ".join(motivos)}

    finca_4258 = transformar_crs(finca, crs, "EPSG:4258")
    return {"aceptada": True, "superficie_ha": round(superficie_m2(finca_4258) / 10000, 4), "motivo": None}

if __name__ == "__main__":
    superficie_ha, parcelas = pregunta_1_y_2()

    resultado = {
        "superficie_ha": round(superficie_ha, 4),
        "parcelas": parcelas,
        "otras_parcelas": pregunta_3(),
        "finca_dudosa": pregunta_4(),
    }

    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(resultado, f, indent=2, ensure_ascii=False)