
import shapely.wkt
from pyproj import Transformer
from shapely.ops import transform
from shapely.geometry import Polygon
import xml.etree.ElementTree as ET

NS = {
    "cp":  "http://inspire.ec.europa.eu/schemas/cp/4.0",
    "gml": "http://www.opengis.net/gml/3.2",
}

WKT = "POLYGON ((577778.48 4455865.50, 578228.48 4455865.50, 578228.48 4456065.50, 578008.48 4456065.50, 578008.48 4456265.50, 577778.48 4456265.50, 577778.48 4455865.50))"

def cargar_wkt(wkt_finca):

    return shapely.wkt.loads(wkt_finca)

def transformar(wkt_finca, crs_origen, crs_destino):
    transformer = Transformer.from_crs(crs_origen, crs_destino, always_xy=True)
    return transform(transformer.transform, wkt_finca)


#Main
if __name__ == "__main__":
    finca_ed50 = cargar_wkt(WKT)
    finca_4258 = transformar(finca_ed50, "EPSG:23030", "EPSG:4258")
    finca_25830 = transformar(finca_4258, "EPSG:4258", "EPSG:25830")
    arbol = ET.parse("wfsCP.xml")
    raiz = arbol.getroot()
    parcelas = raiz.findall(".//cp:CadastralParcel", NS)

    area_finca = finca_25830.area
    suma_pct = 0
    suma_ha = 0

    for parcela in parcelas:
        refcat = parcela.findtext("cp:nationalCadastralReference", namespaces=NS)
        area_catastro = float(parcela.findtext("cp:areaValue", namespaces=NS))
        texto = parcela.find(".//gml:exterior//gml:posList", NS).text

        nums = [float(n) for n in texto.split()]
        coords = list(zip(nums[1::2], nums[0::2]))

        geom_4258 = Polygon(coords)
        geom_25830 = transformar(geom_4258, "EPSG:4258", "EPSG:25830")
        area_calculada = geom_25830.area

        inter = geom_25830.intersection(finca_25830)
        if inter.area < 1:
            continue

        ha_dentro = inter.area / 10000
        pct_finca = inter.area / area_finca * 100
        pct_parcela = inter.area / area_calculada * 100

        suma_pct += pct_finca
        suma_ha += ha_dentro

        print(refcat, round(ha_dentro, 4), round(pct_finca, 2), round(pct_parcela, 2))


    print("Suma de porcentajes de la finca:", round(suma_pct, 2))
    print("Raíz del XML:", raiz.tag)
    print("Longitud de parcelas:", len(parcelas))
    print(f"Área ED50:  {finca_ed50.area:.2f} m²")
    print(f"Área 25830: {finca_25830.area:.2f} m²")
    print(f"Bounds ETRS89 (grados): {finca_4258.bounds}")
    print(f"Bounds ED50:  {finca_ed50.bounds}")
    print(f"Bounds 25830: {finca_25830.bounds}")
    print(f"Hectáreas dentro de la finca: {suma_ha:.4f} ha")
