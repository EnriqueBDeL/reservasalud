from datetime import datetime, timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=9)
    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=10)
    primero = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            paciente="Paciente Uno",
            inicio=inicio.isoformat(),
        ),
    )
    segundo = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            paciente="Paciente Dos",
            inicio=inicio.isoformat(),
        ),
    )

    assert primero.status_code == 201
    assert segundo.status_code == 201
    assert primero.json()["profesional"] == "Dra. Lucía Ferrer"
    assert segundo.json()["profesional"] == "Dr. Andrés Molina"


def test_dos_reservas_a_la_misma_hora_usan_profesionales_en_orden(cliente):
    inicio = dia_laborable(hora=11)
    respuestas = [
        cliente.post(
            "/citas",
            json=solicitud(
                paciente=f"Paciente {numero}",
                especialidad="dermatologia",
                inicio=inicio.isoformat(),
            ),
        )
        for numero in (1, 2)
    ]

    assert [r.status_code for r in respuestas] == [201, 201]
    assert [r.json()["profesional"] for r in respuestas] == [
        "Dr. Pablo Santos",
        "Dra. Elena Vidal",
    ]


def test_todos_los_dermatologos_ocupados_devuelve_409(cliente):
    inicio = dia_laborable(hora=12)
    for numero in (1, 2):
        r = cliente.post(
            "/citas",
            json=solicitud(
                paciente=f"Paciente {numero}",
                especialidad="dermatologia",
                inicio=inicio.isoformat(),
            ),
        )
        assert r.status_code == 201

    tercera = cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Tres",
            especialidad="dermatologia",
            inicio=inicio.isoformat(),
        ),
    )

    assert tercera.status_code == 409
    assert tercera.json() == {"detail": "No hay profesionales libres"}


def test_telefono_con_espacios_se_normaliza_en_destinatario(cliente, buzon_sms):
    inicio = dia_laborable(hora=13)
    r = cliente.post(
        "/citas",
        json=solicitud(telefono="+34 600 111 222", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["para"] == "34600111222@sms.reservasalud.test"


def test_texto_sms_de_confirmacion_es_exacto(cliente, buzon_sms):
    inicio = dia_laborable(hora=14)
    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["texto"] == (
        f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} "
        f"a las {inicio:%H:%M} con Dr. Pablo Santos. Ref. 1"
    )


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "12345678"}, "Teléfono no válido"),
        ({"telefono": "+34-600-111-222"}, "Teléfono no válido"),
        ({"inicio": "no-es-una-fecha"}, "Fecha no válida"),
        (
            {"inicio": (datetime.now() - timedelta(days=1)).isoformat()},
            "No se puede reservar en el pasado",
        ),
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(cliente, buzon_sms, cambios, detalle):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_dos_citas_de_cardio_a_10_y_10_15_se_asignan_a_lucia(cliente):
    inicio = dia_laborable(hora=10)
    respuestas = [
        cliente.post(
            "/citas",
            json=solicitud(
                paciente=f"Paciente {numero}",
                especialidad="cardiologia",
                inicio=(inicio + timedelta(minutes=minuto)).isoformat(),
            ),
        )
        for numero, minuto in ((1, 0), (2, 15))
    ]

    assert [r.status_code for r in respuestas] == [201, 201]
    assert [r.json()["profesional"] for r in respuestas] == [
        "Dra. Lucía Ferrer",
        "Dra. Lucía Ferrer",
    ]
