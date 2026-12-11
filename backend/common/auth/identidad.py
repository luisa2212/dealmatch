"""Verificación de identidad para el acceso administrativo (USER_FLOWS §7, T-AUT-001…007).

D-06 sigue abierta: el panel depende de una interfaz "verificador" (verificar(token) -> correo),
no de un proveedor concreto. PROPUESTA: Google Identity Services (botón "Iniciar sesión con Google")
y validación del ID token en el endpoint tokeninfo de Google. Ningún secreto se guarda en el repo (RNF-08).
"""
import json
import urllib.parse
import urllib.request

from django.conf import settings
from django.utils.module_loading import import_string

EMISORES_GOOGLE = {"accounts.google.com", "https://accounts.google.com"}


class IdentidadInvalida(Exception):
    """El token no prueba una identidad válida. El mensaje nunca se muestra al usuario."""


def _tokeninfo(token: str) -> dict:
    url = "https://oauth2.googleapis.com/tokeninfo?" + urllib.parse.urlencode({"id_token": token})
    try:
        with urllib.request.urlopen(url, timeout=10) as r:  # noqa: S310 (URL fija de Google)
            return json.load(r)
    except Exception as exc:  # token caducado, red, 400 de Google…
        raise IdentidadInvalida("Google no validó el token") from exc


class VerificadorGoogle:
    def verificar(self, token: str) -> str:
        if not settings.GOOGLE_OAUTH_CLIENT_ID:
            raise IdentidadInvalida("Falta GOOGLE_OAUTH_CLIENT_ID")
        if not token:
            raise IdentidadInvalida("Sin token")
        info = _tokeninfo(token)
        if info.get("aud") != settings.GOOGLE_OAUTH_CLIENT_ID:
            raise IdentidadInvalida("Token emitido para otra aplicación")
        if info.get("iss") not in EMISORES_GOOGLE:
            raise IdentidadInvalida("Emisor desconocido")
        if str(info.get("email_verified")).lower() != "true" or not info.get("email"):
            raise IdentidadInvalida("Correo no verificado por Google")
        return info["email"].strip().lower()


class VerificadorDesarrollo:
    """SOLO desarrollo sin credenciales de Google: el 'token' es el correo.
    Se niega a funcionar si DEBUG está apagado, así nunca sirve en producción."""
    def verificar(self, token: str) -> str:
        if not settings.DEBUG:
            raise IdentidadInvalida("El verificador de desarrollo no funciona con DEBUG apagado")
        if not token or "@" not in token:
            raise IdentidadInvalida("Correo inválido")
        return token.strip().lower()


def verificador():
    return import_string(settings.ADMIN_IDENTITY_VERIFIER)()


def es_desarrollo() -> bool:
    return settings.ADMIN_IDENTITY_VERIFIER.endswith("VerificadorDesarrollo")


def correo_autorizado(correo) -> bool:
    """Lista EXACTA de correos, leída en cada petición (T-AUT-003). Nunca por dominio (T-AUT-006)."""
    if not correo:
        return False
    permitidos = {c.strip().lower() for c in settings.ADMIN_ALLOWED_EMAILS if c and c.strip()}
    return correo.strip().lower() in permitidos
