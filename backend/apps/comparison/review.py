"""Revisión manual de coincidencias por el administrador (RF-15, FLUJO-6)."""
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import MatchAuditLog, ProductMatch

S = ProductMatch.Status
TRANSICIONES = {
    (S.PENDING, S.APPROVED), (S.PENDING, S.REJECTED),
    (S.APPROVED, S.REJECTED), (S.REJECTED, S.APPROVED),
}


@transaction.atomic
def _cambiar(match, nuevo, actor, action):
    if (match.status, nuevo) not in TRANSICIONES:
        raise ValidationError(f"Transición no permitida: {match.status} → {nuevo}")
    MatchAuditLog.objects.create(match=match, actor=actor, action=action, from_status=match.status,
                                 to_status=nuevo, from_product_id=match.product_id,
                                 to_product_id=match.product_id)
    match.status = nuevo
    match.decided_manually = True
    match.save()
    return match


def approve(match, actor):
    return _cambiar(match, S.APPROVED, actor, "approve")


def reject(match, actor):
    """Saca la oferta de la comparación y del historial del producto, sin borrar registros."""
    return _cambiar(match, S.REJECTED, actor, "reject")


@transaction.atomic
def reassign(match, product, actor):
    """Mueve la oferta (y con ella su historial) a otro producto canónico."""
    if product.pk == match.product_id:
        raise ValidationError("La oferta ya está asociada a ese producto.")
    MatchAuditLog.objects.create(match=match, actor=actor, action="reassign", from_status=match.status,
                                 to_status=S.APPROVED, from_product_id=match.product_id,
                                 to_product_id=product.pk)
    match.product = product
    match.status = S.APPROVED
    match.decided_manually = True
    match.save()
    return match
