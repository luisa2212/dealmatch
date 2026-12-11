"""Registro de extracción: contexto completo y nunca secretos (RNF-06, RNF-08)."""
import logging
import re

logger = logging.getLogger("dealmatch.extraction")

_PATRONES = [
    (re.compile(r"(?i)(authorization\s*:\s*)(bearer|basic)\s+\S+"), r"\1\2 ***"),
    (re.compile(r"(?i)\bbearer\s+\S+"), "Bearer ***"),
    (re.compile(r"(?i)\b(token|access_token|api[_-]?key|password|passwd|secret|cookie|set-cookie|sessionid)"
                r"(\s*[=:]\s*)\S+"), r"\1\2***"),
]


def redact(texto) -> str:
    texto = str(texto)
    for patron, reemplazo in _PATRONES:
        texto = patron.sub(reemplazo, texto)
    return texto


def log_error(*, operation, store, exc):
    logger.error(redact(f"{type(exc).__name__}: {exc}"), extra={
        "module_name": "extraction", "operation": operation, "store": store,
        "error_type": type(exc).__name__})
