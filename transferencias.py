"""Clasificación de transferencias (misma regla que la actividad integradora de la Unidad 7)."""

LIMITE_SIN_VALIDACION = 100_000


def clasificar_transferencia(monto):
    """Devuelve la clasificación de una transferencia según su monto."""
    if monto <= 0:
        return "MONTO_INVALIDO"
    if monto <= LIMITE_SIN_VALIDACION:
        return "APROBADA"
    return "REQUIERE_VALIDACION"
