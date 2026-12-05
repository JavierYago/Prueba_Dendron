import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_fincas.db"

import httpx  # noqa: E402
import pytest  # noqa: E402
import respx  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.config import CATASTRO_WFS_URL  # noqa: E402
from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from scripts.generar_resultados import PINAREJOS_CRS, PINAREJOS_WKT  # noqa: E402

client = TestClient(app)
PINAREJOS_XML = (Path(__file__).parent / "fixtures" / "pinarejos.xml").read_bytes()
DATOS = {"nombre": "Pinarejos", "geometria": PINAREJOS_WKT, "crs": PINAREJOS_CRS}


@pytest.fixture(autouse=True)
def base_limpia():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@respx.mock
def test_crea_finca_con_capa_ok():
    respx.get(url__startswith=CATASTRO_WFS_URL).mock(
        return_value=httpx.Response(200, content=PINAREJOS_XML)
    )
    r = client.post("/fincas", json=DATOS)
    assert r.status_code == 201
    cuerpo = r.json()
    assert cuerpo["capa"]["estado"] == "ok"
    assert len(cuerpo["capa"]["parcelas"]) == 14
    assert cuerpo["superficie_ha"] == pytest.approx(13.6, abs=0.001)
    assert cuerpo["capas"][0]["capa"] == "catastro"
    assert len(cuerpo["parcelas"]) == 14


def test_sin_crs_devuelve_422_con_texto():
    r = client.post("/fincas", json={**DATOS, "crs": ""})
    assert r.status_code == 422
    assert "sistema de coordenadas" in r.json()["detail"]


@respx.mock
def test_catastro_caido_guarda_finca_con_capa_fallida():
    respx.get(url__startswith=CATASTRO_WFS_URL).mock(
        return_value=httpx.Response(500)
    )
    r = client.post("/fincas", json=DATOS)
    assert r.status_code == 201
    capa = r.json()["capa"]
    assert capa["estado"] == "fallida"
    assert capa["parcelas"] == []


def test_finca_inexistente_404():
    r = client.get("/fincas/999")
    assert r.status_code == 404


@respx.mock
def test_listar_muestra_la_finca_creada():
    respx.get(url__startswith=CATASTRO_WFS_URL).mock(
        return_value=httpx.Response(200, content=PINAREJOS_XML)
    )
    client.post("/fincas", json=DATOS)
    r = client.get("/fincas")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["nombre"] == "Pinarejos"