import pytest
from shapely.geometry import Point
from geo.geometria import cargar_wkt, validar_geometria, superficie_m2 ,EntradaInvalida
from geo.crs import transformar_crs

FINCA_DUDOSA = "POLYGON ((578000 4456000, 578300 4456300, 578300 4456000, 578000 4456300, 578000 4456000))"
PINAREJOS = "POLYGON ((577778.48 4455865.50, 578228.48 4455865.50, 578228.48 4456065.50, 578008.48 4456065.50, 578008.48 4456265.50, 577778.48 4456265.50, 577778.48 4455865.50))"

def test_WKT_vacio():
    with pytest.raises(EntradaInvalida):
        cargar_wkt("   ")

def test_WKT_nulo():
    with pytest.raises(EntradaInvalida):
        cargar_wkt(None)

def test_WKT_invalido():
    with pytest.raises(EntradaInvalida):
        cargar_wkt("POLYGON ((0 0, 1 1, 1 0))")

def test_punto_no_es_finca():
    geom = cargar_wkt("POINT (578000 4456000)")
    with pytest.raises(EntradaInvalida):
        validar_geometria(geom)

def test_finca_que_se_cruza():
    geom = cargar_wkt(FINCA_DUDOSA)
    with pytest.raises(EntradaInvalida, match="se cruza consigo mismo"):
        validar_geometria(geom)

def test_poligono_vacio():
    geom = cargar_wkt("POLYGON EMPTY")
    with pytest.raises(EntradaInvalida, match="está vacía"):
        validar_geometria(geom)

def test_superficie_pinarejos():
    finca_ed50 = cargar_wkt(PINAREJOS)
    finca_4258 = transformar_crs(finca_ed50, "EPSG:23030", "EPSG:4258")
    assert superficie_m2(finca_4258) == pytest.approx(136000.60, abs=1)