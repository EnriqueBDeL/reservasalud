"""Errores de negocio sin dependencia de HTTP."""


class ErrorDeDominio(Exception):
    """Base de los errores de negocio."""


class DatosNoValidos(ErrorDeDominio):
    """La solicitud incumple una regla de validación."""


class SinDisponibilidad(ErrorDeDominio):
    """No queda ningún profesional libre en esa franja."""


class CitaNoEncontrada(ErrorDeDominio):
    """La cita pedida no existe."""


class OperacionNoPermitida(ErrorDeDominio):
    """La operación choca con el estado actual de la cita."""
