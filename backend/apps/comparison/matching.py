"""Evaluación de coincidencias listado ↔ producto canónico (RN-4, RNF-07).
Principio: ante la duda, pendiente; nunca forzar la asociación."""
import re
from dataclasses import dataclass, field

from django.conf import settings

from common.text import fold, normalize_attribute_value, normalize_attributes

from .models import ProductMatch

# Atributos cuyo valor se puede leer del título por su unidad (p. ej. 256gb, 220v, 600w).
UNIT_PATTERNS = {
    "capacidad": r"\d+(?:\.\d+)?(?:gb|tb|mb)",
    "voltaje": r"\d+(?:\.\d+)?v",
    "potencia": r"\d+(?:\.\d+)?w",
}


@dataclass
class MatchResult:
    status: str  # equivalent | pending | different | unrelated
    reasons: list = field(default_factory=list)


def _tokens(text):
    return set(re.findall(r"[a-z0-9]+", fold(text)))


def _listing_value(attr, product_value, title_norm, listing_attrs):
    if attr in listing_attrs:
        return listing_attrs[attr]
    patron = UNIT_PATTERNS.get(attr)
    if patron:
        encontrados = set(re.findall(rf"(?<![a-z0-9]){patron}(?![a-z0-9])", title_norm))
        if len(encontrados) == 1:
            return encontrados.pop()
        if len(encontrados) > 1:
            return product_value if product_value in encontrados else "ambiguo"
    if product_value and re.search(rf"(?<![a-z0-9]){re.escape(product_value)}(?![a-z0-9])", title_norm):
        return product_value
    return None


def evaluate(title: str, listing_attrs: dict | None, product) -> MatchResult:
    title_norm = normalize_attribute_value(title)
    listing_attrs = normalize_attributes(listing_attrs)
    variantes = product.variant_attributes or {}
    nombre = _tokens(product.name) - _tokens(" ".join(variantes.values()))
    if not nombre or not nombre <= _tokens(title_norm):
        return MatchResult("unrelated", ["el nombre del producto no aparece en el listado"])
    relevantes = product.category.relevant_variant_attributes or list(variantes)
    faltan, razones = [], []
    for attr in relevantes:
        esperado = variantes.get(attr)
        valor = _listing_value(attr, esperado, title_norm, listing_attrs)
        if esperado is None and valor is None:
            continue
        if valor is None or esperado is None or valor == "ambiguo":
            faltan.append(attr)
        elif valor != esperado:
            razones.append(f"{attr}: {valor} ≠ {esperado}")
    if razones:
        return MatchResult("different", razones)
    if faltan:
        return MatchResult("pending", [f"falta confirmar {a}" for a in faltan])
    return MatchResult("equivalent")


def link_offer(offer, candidates):
    """Asocia una oferta al mejor candidato. Respeta decisiones manuales (T-MAT-011)."""
    actual = ProductMatch.objects.filter(offer=offer).first()
    if actual and actual.decided_manually:
        return actual
    elegido, estado = None, None
    for product in candidates:
        r = evaluate(offer.title, offer.listing_attributes, product)
        if r.status == "equivalent":
            elegido, estado = product, (ProductMatch.Status.APPROVED if settings.MATCH_AUTO_APPROVE
                                        else ProductMatch.Status.PENDING)
            razon = ""
            break
        if r.status == "pending" and elegido is None:
            elegido, estado, razon = product, ProductMatch.Status.PENDING, "; ".join(r.reasons)
    if elegido is None:
        return actual  # sin candidato: se mantiene separado (T-MAT-005)
    m, _ = ProductMatch.objects.update_or_create(
        offer=offer, defaults={"product": elegido, "status": estado, "reason": razon})
    return m
