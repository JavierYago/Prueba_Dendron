import pytest
from pathlib import Path
from shapely.geometry import box
from geo.catastro import Parcela, interpretar_respuesta
from geo.cruce import cruzar
from geo.crs import transformar_crs
from geo.geometria import cargar_wkt

FIXTURES = Path(__file__).parent / "fixtures"
PINAREJOS = "POLYGON ((577778.48 4455865.50, 578228.48 4455865.50, 578228.48 4456065.50, 578008.48 4456065.50, 578008.48 4456265.50, 577778.48 4456265.50, 577778.48 4455865.50))"

def fixture(nombre):
    return (FIXTURES / nombre).read_bytes()

def test_cruce_pinarejos():
    finca_4258 = transformar_crs(cargar_wkt(PINAREJOS), "EPSG:23030", "EPSG:4258")
    parcelas = interpretar_respuesta(fixture("pinarejos.xml")).parcelas

    resultado = cruzar(finca_4258, parcelas)

    assert len(resultado) == 14
    assert sum(p.pct_finca for p in resultado) == pytest.approx(100, abs=0.01)
    assert sum(p.ha_dentro for p in resultado) == pytest.approx(13.6, abs=0.001)

def test_finca_media_parcela():
    parcela = Parcela("TEST", 0, box(-2.0, 40.0, -1.99, 40.01))
    finca = box(-2.0, 40.0, -1.995, 40.01)

    [r] = cruzar(finca, [parcela])

    assert r.pct_parcela == pytest.approx(50, abs=0.1)
    assert r.pct_finca == pytest.approx(100, abs=0.01)

def test_parcela_no_toca_finca():
    parcela = Parcela("TEST", 0, box(-1.98, 40.0, -1.97, 40.01))
    finca = box(-2.0, 40.0, -1.995, 40.01)

    assert cruzar(finca, [parcela]) == []