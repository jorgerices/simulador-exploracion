"""Suite pytest para validar todos los casos de la tabla sobre la API FastAPI (Core Bloque 36)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from casos import CASOS, ejecutar_caso

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso_api(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:120]}"
    )


def test_documentacion_swagger_disponible():
    r = cliente.get("/docs")
    assert r.status_code == 200
    assert "Swagger UI" in r.text or "openapi" in r.text.lower()
