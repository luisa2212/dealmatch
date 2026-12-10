"""Utilidades de la API pública: errores siempre en español y sin detalles técnicos (T-API-013, RNF-02)."""
import logging

from django.core.exceptions import ValidationError
from rest_framework import exceptions as drf
from rest_framework.response import Response

logger = logging.getLogger("dealmatch.api")

MENSAJES = {
    400: "La solicitud no es válida.",
    401: "Necesitas iniciar sesión para hacer esto.",
    403: "No tienes permiso para hacer esto.",
    404: "No encontramos lo que buscas.",
    405: "Esta acción no está permitida.",
    406: "Formato de respuesta no disponible.",
    410: "Este contenido ya no está disponible.",
    415: "Formato de datos no admitido.",
    429: "Demasiadas solicitudes. Espera un momento e intenta de nuevo.",
    500: "Algo salió mal. Intenta de nuevo en unos minutos.",
}


def error(http_status, detail=None, **extra):
    return Response({"detail": detail or MENSAJES.get(http_status, MENSAJES[500]), **extra}, status=http_status)


def exception_handler(exc, context):
    """Nunca deja escapar trazas, SQL, rutas ni nombres internos."""
    if isinstance(exc, ValidationError):
        return error(400, exc.messages[0] if exc.messages else None)
    if isinstance(exc, drf.APIException):
        status = exc.status_code
        detail = MENSAJES.get(status) if status != 400 else None
        return error(status, detail)
    logger.exception("Error no controlado en la API")
    return error(500)


def int_param(request, name, default=None, minimum=1):
    """Parámetro entero de consulta; inválido => 400 en español."""
    valor = request.query_params.get(name)
    if valor in (None, ""):
        return default
    try:
        n = int(valor)
    except (TypeError, ValueError):
        raise ValidationError(f"El parámetro «{name}» debe ser un número.")
    if n < minimum:
        raise ValidationError(f"El parámetro «{name}» debe ser {minimum} o mayor.")
    return n
