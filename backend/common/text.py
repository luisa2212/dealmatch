"""Normalización de texto compartida por catálogo, búsqueda y coincidencias."""
import re
import unicodedata


def fold(text: str | None) -> str:
    """Minúsculas, sin tildes y con espacios colapsados (comparación en español)."""
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFKD", str(text))
    sin_tildes = "".join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sin_tildes).strip().casefold()


def normalize_attribute_value(value) -> str:
    """'128 GB', '128GB', '128 gb' -> '128gb' (RNF-07, T-MAT-010)."""
    v = fold(value)
    return re.sub(r"(\d)\s+([a-z])", r"\1\2", v)


def normalize_attributes(attrs: dict | None) -> dict:
    return {fold(k): normalize_attribute_value(v) for k, v in (attrs or {}).items() if fold(k)}
