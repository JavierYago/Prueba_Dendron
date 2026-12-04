import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
import httpx
from shapely.geometry import Polygon, MultiPolygon

NS = {
    "wfs": "http://www.opengis.net/wfs/2.0",
    "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    "gml": "http://www.opengis.net/gml/3.2",
    "ows": "http://www.opengis.net/ows/1.1",
}
TIMEOUT_SEGUNDOS = 20
PARAMS_BASE = {
    "service": "wfs",
    "version": "2",
    "request": "getfeature",
    "srsname": "EPSG::4258",
}

@dataclass
class Parcela:
    refcat: str
    area_catastro_m2: float
    geometria: Polygon | MultiPolygon


@dataclass
class ResultadoCatastro:
    estado: str
    motivo: str | None = None
    parcelas: list[Parcela] = field(default_factory=list)


def parcelas_por_bbox(url, bbox):
    lon_min, lat_min, lon_max, lat_max = bbox
    params = {
        **PARAMS_BASE,
        "typenames": "cp:CadastralParcel",
        "bbox": f"{lat_min},{lon_min},{lat_max},{lon_max}",
    }
    return _consultar(url, params)

def parcelas_por_refcat(url, refcat):
    params = {**PARAMS_BASE, "STOREDQUERIE_ID": "GetParcel", "refcat": refcat}
    return _consultar(url, params)

def _consultar(url, params):
    try:
        r = httpx.get(url, params=params, timeout=TIMEOUT_SEGUNDOS)
    except httpx.TimeoutException:
        return ResultadoCatastro("fallida", "El Catastro no ha respondido a tiempo.")
    except httpx.HTTPError:
        return ResultadoCatastro("fallida", "No se ha podido conectar con el Catastro.")

    if r.status_code != 200:
        return ResultadoCatastro("fallida", f"El Catastro ha respondido con un error (HTTP {r.status_code}).")

    return interpretar_respuesta(r.content)

def interpretar_respuesta(contenido):
    try:
        raiz = ET.fromstring(contenido)
    except ET.ParseError:
        return ResultadoCatastro("fallida", "El Catastro ha respondido con un XML no válido.")

    if raiz.tag.endswith("ExceptionReport"):
        motivo = raiz.findtext(".//ows:ExceptionText", default="", namespaces=NS)
        if "No records founded" in motivo:
            return ResultadoCatastro("vacio", "No hay parcelas catastrales en esta zona.")
        return ResultadoCatastro("fallida", f"El Catastro ha devuelto un error: {motivo.strip()}")

    if raiz.tag == f"{{{NS['wfs']}}}FeatureCollection":
        try:
            parcelas = [_parsear_parcela(p) for p in raiz.findall(".//cp:CadastralParcel", NS)]
        except (TypeError, ValueError, AttributeError, IndexError):
            return ResultadoCatastro("fallida", "El Catastro ha devuelto datos de parcelas incompletos.")
        if not parcelas:
            return ResultadoCatastro("vacio", "No hay parcelas catastrales en esta zona.")
        return ResultadoCatastro("ok", None, parcelas)

    return ResultadoCatastro("fallida", "El Catastro ha devuelto un XML inesperado.")

def _coords(texto_postlist):
    nums = [float(n) for n in texto_postlist.split()]
    return list(zip(nums[1::2], nums[0::2]))

def _parsear_parcela(elem):
    refcat = elem.findtext("cp:nationalCadastralReference", namespaces=NS)
    area_catastro = float(elem.findtext("cp:areaValue", namespaces=NS))

    poligonos = []
    for path in elem.findall(".//gml:PolygonPatch", NS):
        exterior = _coords(path.find(".//gml:exterior//gml:posList", NS).text)
        huecos = [_coords(p.text) for p in path.findall(".//gml:interior//gml:posList", NS)]
        poligonos.append(Polygon(exterior, huecos))

    geometria = poligonos[0] if len(poligonos) == 1 else MultiPolygon(poligonos)
    return Parcela(refcat, area_catastro, geometria)