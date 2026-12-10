"""Iteración 5 — Coincidencias (docs/tdd/02 §5, T-MAT-001…011)."""
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.comparison.matching import evaluate, link_offer
from apps.comparison.models import MatchAuditLog, ProductMatch
from apps.comparison.review import approve, reassign, reject
from apps.comparison.service import compare
from apps.price_history.services import product_history
from apps.price_history.models import PriceRecord
from common.text import normalize_attribute_value

from .fixtures import asociar, categoria, hace, oferta, producto, tienda

pytestmark = pytest.mark.django_db


@pytest.fixture
def p1():
    cat = categoria()
    cat.relevant_variant_attributes = ["capacidad", "color"]
    cat.save()
    return producto("Teléfono X", cat, variant_attributes={"capacidad": "128 GB", "color": "Negro"})


@pytest.fixture
def admin():
    return get_user_model().objects.create_user("admin@example.com")


def test_T_MAT_001_capacidad_distinta_no_es_equivalente(p1):
    assert evaluate("Teléfono X 256GB Negro", {}, p1).status == "different"


def test_T_MAT_002_capacidad_ausente_queda_pendiente(p1):
    assert evaluate("Teléfono X Negro", {}, p1).status == "pending"


def test_T_MAT_003_todo_igual_puede_aprobarse(p1):
    assert evaluate("Teléfono X 128 GB Negro", {}, p1).status == "equivalent"


@pytest.mark.parametrize("attrs", [{"color": "Blanco"}, {"voltaje": "220 V"}])
def test_T_MAT_004_variante_relevante_distinta(p1, attrs):
    cat = p1.category
    cat.relevant_variant_attributes = ["capacidad", "color", "voltaje"]
    cat.save()
    p1.variant_attributes = {**p1.variant_attributes, "voltaje": "110 V"}
    p1.save()
    assert evaluate("Teléfono X 128 GB", attrs, p1).status == "different"


def test_T_MAT_005_listado_no_relacionado_se_mantiene_separado(p1):
    assert evaluate("Licuadora Y 600 W", {}, p1).status == "unrelated"
    o = oferta(tienda("Tienda A"), "40.00", title="Licuadora Y 600 W")
    assert link_offer(o, [p1]) is None and not ProductMatch.objects.exists()


def test_T_MAT_006_estados_y_transiciones(p1, admin):
    assert set(ProductMatch.Status.values) == {"pending", "approved", "rejected"}
    m = asociar(oferta(tienda("Tienda A"), "1.00"), p1, "pending")
    approve(m, admin)
    reject(m, admin)
    approve(m, admin)
    with pytest.raises(ValidationError):
        approve(m, admin)  # aprobada -> aprobada no es una transición


def test_T_MAT_007_aprobar_entra_en_comparacion(p1, admin):
    m = asociar(oferta(tienda("Tienda A"), "799.00"), p1, "pending")
    assert compare(p1)["offers"] == []
    approve(m, admin)
    assert [o["id"] for o in compare(p1)["offers"]] == [m.offer_id]


def test_T_MAT_008_rechazar_saca_de_comparacion_e_historial_sin_borrar(p1, admin):
    m = asociar(oferta(tienda("Tienda A"), "799.00"), p1)
    assert product_history(p1)
    reject(m, admin)
    assert compare(p1)["offers"] == [] and product_history(p1) == []
    assert PriceRecord.objects.filter(offer=m.offer).count() == 1


def test_T_MAT_009_reasignar_mueve_oferta_e_historial_con_auditoria(p1, admin):
    p2 = producto("Teléfono X", variant_attributes={"capacidad": "256 GB", "color": "Negro"})
    m = asociar(oferta(tienda("Tienda A"), "899.00"), p1)
    reassign(m, p2, admin)
    assert product_history(p1) == [] and len(product_history(p2)) == 1
    log = MatchAuditLog.objects.get(action="reassign")
    assert (log.actor, log.from_product_id, log.to_product_id) == (admin, p1.pk, p2.pk) and log.at


def test_T_MAT_010_normalizacion_de_capacidad():
    assert {normalize_attribute_value(v) for v in ("128GB", "128 GB", "128 gb")} == {"128gb"}


def test_T_MAT_011_rechazo_manual_no_se_revierte_automaticamente(p1, admin):
    A = tienda("Tienda A")
    o = oferta(A, "799.00", url="https://a.example/p/1")
    m = link_offer(o, [p1])
    assert m.status == "approved"
    reject(m, admin)
    o = oferta(A, "789.00", url="https://a.example/p/1", checked=hace(minutes=1))
    m = link_offer(o, [p1])
    assert m.status == "rejected"
