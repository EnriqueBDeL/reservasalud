"""Pruebas de la traducción de errores de dominio a respuestas HTTP."""

from datetime import datetime

from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria


def _cliente():
    deps = Dependencias(
        RepositorioEnMemoria(),
        NotificadorEspia(),
        RelojFijo(datetime(2026, 11, 23, 9, 0)),
    )
    return TestClient(crear_app(deps))


def test_api_traduce_cita_inexistente_a_404():
    with _cliente() as cliente:
        respuesta = cliente.delete("/citas/999")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "La cita no existe"}


def test_api_traduce_datos_invalidos_a_422():
    with _cliente() as cliente:
        respuesta = cliente.post(
            "/citas",
            json={
                "paciente": "Paciente Uno",
                "telefono": "600111222",
                "especialidad": "traumatologia",
                "inicio": "2026-11-30T10:00:00",
            },
        )

    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "Especialidad desconocida"}
