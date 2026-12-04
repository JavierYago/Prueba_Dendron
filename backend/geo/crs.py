from pyproj import CRS, Transformer
from pyproj.exceptions import CRSError
import pyproj
import shapely
import math
from geo.errores import EntradaInvalida
from pathlib import Path

pyproj.datadir.append_data_dir(str(Path(__file__).parent / "proj_data"))

def validar_crs(texto):
    if texto is None or not texto.strip():
        raise EntradaInvalida(
            "No se ha indicado el sistema de coordenadas de la finca."
        )
    try:
        return CRS.from_user_input(texto.strip())
    except CRSError:
        raise EntradaInvalida(
            f"El sistema de coordenadas de la finca '{texto}' no es válido"
        )


def transformar_crs(geom, crs_origen, crs_destino):
    transformer = Transformer.from_crs(crs_origen, crs_destino, always_xy=True)
    return shapely.transform(geom, transformer.transform, interleaved=False)


def huso_utm(geom):
    lon = geom.centroid.x
    huso = math.floor((lon + 180) / 6) + 1

    if not 28 <= huso <= 31:
        raise EntradaInvalida(
            "La finca no está en España. Revisa que el sistema de coordenadas indicado sea el correcto."
        )
    return 25800 + huso
