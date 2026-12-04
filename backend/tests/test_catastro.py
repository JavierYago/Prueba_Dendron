from pathlib import Path

import httpx
import pytest
import respx

from geo.catastro import interpretar_respuesta, parcelas_por_bbox

FIXTURES = Path(__file__).parent / "fixtures"
URL = "http://catastro.test/wfs"   # URL falsa: en estos tests nunca se llama al Catastro real


def fixture(nombre):
    return (FIXTURES / nombre).read_bytes()


# ---------- Contenido de la respuesta (sin red) ----------

def test_respuesta_con_parcelas_es_ok():
    r = interpretar_respuesta(fixture("pinarejos.xml"))
    assert r.estado == "ok"
    assert len(r.parcelas) == 19

def test_respuesta_vacia():
    r = interpretar_respuesta(fixture("vacio.xml"))
    assert r.estado == "vacio"

def test_respuesta_error():
    r = interpretar_respuesta(fixture("error.xml"))
    assert r.estado == "fallida"

def test_respuesta_que_no_es_xml_es_fallida():
    r = interpretar_respuesta(b"esto no es xml")
    assert r.estado == "fallida"


def test_respuesta_vacia_es_fallida():
    r = interpretar_respuesta(b"")
    assert r.estado == "fallida"

def test_orden_coordenadas():
    r = interpretar_respuesta(fixture("pinarejos.xml"))
    parcela = r.parcelas[0]
    assert parcela.geometria.exterior.coords[0] == (-2.081975, 40.247075)  # lon, lat

# ---------- Red simulada con respx ----------

@respx.mock
def test_timeout_es_fallida():
    respx.get(url__startswith=URL).mock(side_effect=httpx.ReadTimeout("timeout"))
    r = parcelas_por_bbox(URL, (-2.09, 40.24, -2.08, 40.25))
    assert r.estado == "fallida"

@respx.mock
def test_error_http_es_fallida():
    respx.get(url__startswith=URL).mock(return_value=httpx.Response(500))
    r = parcelas_por_bbox(URL, (-2.09, 40.24, -2.08, 40.25))
    assert r.estado == "fallida"

@respx.mock
def test_bbox_se_envia_con_latitud_primero():
    ruta = respx.get(url__startswith=URL).mock(
        return_value=httpx.Response(200, content=fixture("vacio.xml"))
    )
    parcelas_por_bbox(URL, (-2.09, 40.24, -2.08, 40.25))
    assert ruta.calls.last.request.url.params["bbox"] == "40.24,-2.09,40.25,-2.08"


