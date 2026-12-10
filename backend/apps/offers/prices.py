"""Normalización de precios a Decimal exacto (T-OFF-007, T-OFF-008)."""
import re
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError


def normalize_price(raw, allow_zero=False) -> Decimal:
    if raw is None or isinstance(raw, bool):
        raise ValidationError("Precio ausente.")
    texto = str(raw).strip()  # str(1299.99) == '1299.99': sin pasar por binario
    texto = re.sub(r"(?i)(us\$|usd|b/\.|\$|\s)", "", texto)
    if "," in texto and "." in texto:
        if texto.rfind(",") > texto.rfind("."):
            texto = texto.replace(".", "").replace(",", ".")
        else:
            texto = texto.replace(",", "")
    elif "," in texto:
        texto = texto.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", texto) else texto.replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d+)?", texto):
        raise ValidationError(f"Precio no numérico: {raw!r}")
    try:
        valor = Decimal(texto)
    except InvalidOperation as exc:
        raise ValidationError(f"Precio no numérico: {raw!r}") from exc
    if valor < 0 or (valor == 0 and not allow_zero):
        raise ValidationError("El precio debe ser mayor que cero.")
    if valor.as_tuple().exponent < -2:
        raise ValidationError("Más de 2 decimales: no se redondea en silencio.")
    return valor


def normalize_shipping(raw):
    """Envío: ausente => None (dato desconocido); 0.00 => envío gratis informado (RN-7)."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return None
    return normalize_price(raw, allow_zero=True)
