from datetime import timedelta

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable()
    reserva = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    assert reserva.status_code == 201

    r = cliente.delete(f"/citas/{reserva.json()['id']}")

    assert r.status_code == 204
    mensajes = buzon_sms.mensajes()
    assert len(mensajes) == 2
    assert mensajes[-1]["asunto"] == "Cita cancelada"


def test_cancelar_dos_veces_devuelve_409(cliente):
    inicio = dia_laborable()
    reserva = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    cita_id = reserva.json()["id"]

    primera = cliente.delete(f"/citas/{cita_id}")
    segunda = cliente.delete(f"/citas/{cita_id}")

    assert primera.status_code == 204
    assert segunda.status_code == 409
    assert segunda.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/999999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable()
    primera = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    assert primera.status_code == 201
    cancelacion = cliente.delete(f"/citas/{primera.json()['id']}")

    segunda = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Dos", inicio=inicio.isoformat()),
    )

    assert cancelacion.status_code == 204
    assert segunda.status_code == 201
    assert segunda.json()["profesional"] == primera.json()["profesional"]


def test_historial_ordenado_por_fecha_muestra_estado_de_citas(cliente):
    anterior = dia_laborable()
    posterior = anterior + timedelta(days=7)
    reserva_posterior = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Uno", inicio=posterior.isoformat()),
    )
    reserva_anterior = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Uno", inicio=anterior.isoformat()),
    )
    assert reserva_posterior.status_code == 201
    assert reserva_anterior.status_code == 201
    cancelacion = cliente.delete(f"/citas/{reserva_posterior.json()['id']}")

    r = cliente.get("/pacientes/%2B34600111222/citas")

    assert cancelacion.status_code == 204
    assert r.status_code == 200
    assert [(cita["inicio"], cita["estado"]) for cita in r.json()] == [
        (anterior.isoformat(), "activa"),
        (posterior.isoformat(), "cancelada"),
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/34600999888/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_tres_especialidades_y_duraciones(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert {
        especialidad["especialidad"]: especialidad["duracion_min"]
        for especialidad in r.json()
    } == {
        "cardiologia": 45,
        "dermatologia": 30,
        "medicina_general": 30,
    }
