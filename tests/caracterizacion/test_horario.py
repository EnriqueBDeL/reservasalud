from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "status", "detalle"),
    [
        pytest.param(7, 45, 422, "Fuera del horario de consulta", id="antes-apertura-07:45"),
        pytest.param(12, 0, 201, None, id="horario-valido-12:00"),
        pytest.param(19, 45, 422, "Fuera del horario de consulta", id="despues-limite-19:45"),
        pytest.param(8, 1, 422, "Las citas empiezan cada 15 minutos", id="minuto-no-valido-08:01"),
        pytest.param(8, 0, 201, None, id="apertura-08:00"),
        pytest.param(8, 15, 201, None, id="despues-apertura-08:15"),
        pytest.param(19, 15, 201, None, id="antes-limite-19:15"),
        pytest.param(19, 30, 201, None, id="ultimo-inicio-19:30"),
    ],
)
def test_horario_y_valores_limite(cliente, hora, minuto, status, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)
    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="dermatologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == status
    if detalle is not None:
        assert r.json() == {"detail": detalle}
    else:
        assert r.json()["inicio"] == inicio.isoformat()


def test_reservar_en_fin_de_semana_devuelve_422(cliente):
    dia_entre_semana = dia_laborable(dias_vista=14)
    sabado = dia_entre_semana + timedelta(days=5 - dia_entre_semana.weekday())
    inicio = sabado.replace(hour=10, minute=0, second=0, microsecond=0)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_se_acepta_y_termina_a_las_2015(cliente):
    inicio = dia_laborable(hora=19, minuto=30)
    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()
    assert r.json()["fin"].endswith("20:15:00")
