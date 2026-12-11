"""Listado normalizado: lo que cualquier fuente (scraping o dataset) entrega a la ingesta (T-EXT-003).
Estructura de datos pura: sin ORM ni base de datos (T-EXT-002)."""
import datetime as dt
import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

AVAILABILITY = {"instock": "in_stock", "in_stock": "in_stock", "limitedavailability": "in_stock",
                "onlineonly": "in_stock", "outofstock": "out_of_stock", "out_of_stock": "out_of_stock",
                "soldout": "out_of_stock", "discontinued": "out_of_stock"}


@dataclass(frozen=True)
class NormalizedListing:
    store: str
    url: str
    title: str
    price: Decimal
    currency: str
    checked_at: dt.datetime
    availability: str = "unknown"      # RN-8: sin dato => desconocida, nunca "agotado"
    shipping: Decimal | None = None    # RN-7: sin dato => no informado, nunca 0
    image: str = ""
    attributes: dict = field(default_factory=dict)
    origin: str = "scraping"           # scraping | dataset
    product_ref: str = ""              # referencia curada del plan de captura (D-01)


class InvalidValue(ValueError):
    pass


def parse_price(raw, allow_zero=False) -> Decimal:
    """'1,099.50', '$799', 799 -> Decimal exacto. Sin redondeos silenciosos."""
    if raw is None or isinstance(raw, bool) or str(raw).strip() == "":
        raise InvalidValue("sin precio")
    texto = re.sub(r"(?i)(us\$|usd|b/\.|\$|\s)", "", str(raw).strip())
    if "," in texto and "." in texto:
        texto = (texto.replace(".", "").replace(",", ".") if texto.rfind(",") > texto.rfind(".")
                 else texto.replace(",", ""))
    elif "," in texto:
        texto = texto.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", texto) else texto.replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d{1,2})?", texto):
        raise InvalidValue(f"precio no numérico: {raw!r}")
    try:
        valor = Decimal(texto)
    except InvalidOperation as exc:
        raise InvalidValue(f"precio no numérico: {raw!r}") from exc
    if valor < 0 or (valor == 0 and not allow_zero):
        raise InvalidValue("precio no positivo")
    return valor


def parse_availability(raw) -> str:
    if not raw:
        return "unknown"
    clave = str(raw).rsplit("/", 1)[-1].replace(" ", "").lower()
    return AVAILABILITY.get(clave, "unknown")


def parse_checked_at(raw) -> dt.datetime:
    if isinstance(raw, dt.datetime):
        valor = raw
    else:
        if not raw or not str(raw).strip():
            raise InvalidValue("sin fecha de consulta")
        try:
            valor = dt.datetime.fromisoformat(str(raw).strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise InvalidValue(f"fecha no válida: {raw!r}") from exc
    if valor.tzinfo is None:
        raise InvalidValue("fecha sin zona horaria")
    return valor
