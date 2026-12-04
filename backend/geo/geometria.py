from geo.errores import EntradaInvalida
import shapely.wkt
from shapely.errors import GEOSException
from geo.crs import huso_utm, transformar_crs
from shapely.validation import explain_validity

MOTIVOS = {
    "Self-intersection": "el límite se cruza consigo mismo",
    "Ring Self-intersection": "el límite se toca a sí mismo en un vértice",
    "Too few points in geometry component": "el límite tiene muy pocos vértices para encerrar un área",
    "Hole lies outside shell": "tiene un hueco que queda fuera del límite exterior",
    "Nested holes": "tiene huecos dentro de otros huecos",
    "Interior is disconnected": "los huecos parten la finca en trozos separados",
    "Nested shells": "tiene partes metidas dentro de otras",
    "Invalid Coordinate": "alguna coordenada no es un número válido",
}


def motivo_legible(geom):
    tecnico = explain_validity(geom)  # "Self-intersection[578150 4456150]"
    tipo, _, resto = tecnico.partition("[")  # "Self-intersection", "578150 4456150]"
    texto = MOTIVOS.get(tipo.strip(), "su forma no es válida")
    if resto:
        return f"{texto} (cerca del punto {resto.rstrip(']')})"
    return texto


def cargar_wkt(wkt_finca):
    if wkt_finca is None or not wkt_finca.strip():
        raise EntradaInvalida("No se ha indicado el límite de la finca.")
    try:
        return shapely.wkt.loads(wkt_finca)
    except GEOSException:
        raise EntradaInvalida("El límite de la finca no tiene un formato válido")


def validar_geometria(geom):
    if geom.is_empty:
        raise EntradaInvalida(
            "La geometría de la finca está vacía. "
            "Revisa que el límite de la finca esté correctamente definido."
        )
    if geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise EntradaInvalida(
            f"La geometría de la finca debe ser un polígono o multipolígono, "
            f"pero es un {geom.geom_type}."
        )
    if not geom.is_valid:
        raise EntradaInvalida(
            f"El límite de la finca no es válido: {motivo_legible(geom)}. "
            "Revisa el orden de los vértices."
        )


def superficie_m2(geom_4258):
    epsg = huso_utm(geom_4258)
    geom_utm = transformar_crs(geom_4258, "EPSG:4258", f"EPSG:{epsg}")
    return geom_utm.area
