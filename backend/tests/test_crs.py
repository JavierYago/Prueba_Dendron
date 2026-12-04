import pytest
from shapely.geometry import Point
from geo.crs import validar_crs, huso_utm, EntradaInvalida


def test_crs_nulo():
    with pytest.raises(EntradaInvalida):
        validar_crs(None)


def test_crs_vacio():
    with pytest.raises(EntradaInvalida):
        validar_crs("   ")


def test_crs_invalido():
    with pytest.raises(EntradaInvalida):
        validar_crs("EPSG:999999")


def test_crs_valido():
    crs = validar_crs("EPSG:23030")
    assert crs.to_string() == "EPSG:23030"


def test_huso_utm_cuenca():
    assert huso_utm(Point(-2.08, 40.25)) == 25830


def test_huso_utm_Lugo():
    assert huso_utm(Point(-7.55, 43.01)) == 25829


def test_huso_utm_Tenerife():
    assert huso_utm(Point(-16.5, 28.3)) == 25828


def test_huso_utm_fuera_de_espana():
    with pytest.raises(EntradaInvalida):
        huso_utm(Point(-74, 40.7))
