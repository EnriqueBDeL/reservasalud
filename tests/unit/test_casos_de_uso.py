"""Pruebas unitarias de los casos de uso sin base de datos, red ni reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from citas_api.dominio.modelos import Cita
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)

    cita = reservar("Paciente Dos", "600111333", "dermatologia", LUNES_10)

    assert cita.profesional.id == 5


def test_sin_profesionales_libres_no_envia_sms(reservar, espia):
    reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    reservar("Paciente Dos", "600111333", "dermatologia", LUNES_10)
    enviados_antes = espia.enviados.copy()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("Paciente Tres", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == enviados_antes


def _cita_para_cancelar(inicio: datetime) -> Cita:
    return Cita(
        id=1,
        profesional=RepositorioEnMemoria().profesionales_de("dermatologia")[0],
        paciente="Paciente Uno",
        telefono="600111222",
        especialidad="dermatologia",
        inicio=inicio,
        fin=inicio + timedelta(minutes=30),
    )


def test_cancelar_cita_inexistente_no_envia_sms(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada_no_envia_sms(repo, espia):
    cita = repo.guardar(_cita_para_cancelar(AHORA - timedelta(minutes=1)))
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert espia.enviados == []


@pytest.mark.parametrize(
    ("antelacion", "permitida"),
    [
        pytest.param(timedelta(hours=24, minutes=1), True, id="24-horas-y-1-minuto"),
        pytest.param(timedelta(hours=24), True, id="exactamente-24-horas"),
        pytest.param(timedelta(hours=23, minutes=59), False, id="23-horas-59-minutos"),
    ],
)
def test_cancelacion_respeta_limite_de_24_horas(repo, espia, antelacion, permitida):
    cita = repo.guardar(_cita_para_cancelar(AHORA + antelacion))
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    if permitida:
        cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "cancelada"
        assert len(espia.enviados) == 1
    else:
        with pytest.raises(OperacionNoPermitida, match="24 horas de antelación"):
            cancelar(cita.id)
        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []
