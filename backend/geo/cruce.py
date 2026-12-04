from geo.crs import transformar_crs, huso_utm
from dataclasses import dataclass
from shapely.geometry.base import BaseGeometry

@dataclass
class ParcelaCruce:
    refcat: str
    ha_dentro: float
    pct_finca: float
    pct_parcela: float
    geometria: BaseGeometry  # recorte de la parcela dentro de la finca, en EPSG:4258 (para el mapa)


def cruzar(finca_4258, parcelas):
    epsg = f"EPSG:{huso_utm(finca_4258)}"
    finca_utm = transformar_crs(finca_4258, "EPSG:4258", epsg)
    area_finca = finca_utm.area

    resultado = []
    for parcela in parcelas:
        parcela_utm = transformar_crs(parcela.geometria, "EPSG:4258", epsg)
        inter = parcela_utm.intersection(finca_utm)
        if inter.area < 1:
            continue
        ha_dentro = inter.area / 10000
        pct_finca = inter.area / area_finca * 100
        pct_parcela = inter.area / parcela_utm.area * 100

        recorte_4258 = transformar_crs(inter, epsg, "EPSG:4258")
        resultado.append(ParcelaCruce(parcela.refcat, ha_dentro, pct_finca, pct_parcela, recorte_4258))

    return resultado