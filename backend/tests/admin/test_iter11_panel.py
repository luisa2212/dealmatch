"""Iteración 11 — Panel administrativo (docs/tdd/03 §3, T-ADM-001…012; FLUJO-6)."""
import pytest
from django.test import Client

from apps.catalog.models import Category
from apps.comparison.models import MatchAuditLog, ProductMatch
from apps.comparison.service import compare
from apps.extraction.models import ExtractionRun
from apps.stores.models import Store
from tests.dominio.fixtures import escenario_p1, producto, tienda

pytestmark = pytest.mark.django_db
ADMIN = "admin@dealmatch.test"


@pytest.fixture
def admin(settings):
    settings.ADMIN_IDENTITY_VERIFIER = "tests.admin.test_iter11_acceso.VerificadorFalso"
    settings.ADMIN_ALLOWED_EMAILS = [ADMIN]
    c = Client()
    assert c.post("/admin/google/", {"credential": ADMIN}).status_code == 302
    return c


def tienda_form(**kw):
    d = {"name": "Tienda F", "base_url": "https://f.example", "logo_url": "", "is_active": "on",
         "extractor_type": "html", "extraction_allowed": "on", "request_delay_seconds": "2",
         "max_requests_per_run": "100", "credentials_env_var": ""}
    d.update(kw)
    return d


def test_T_ADM_001_002_crear_y_editar_tienda(admin):
    r = admin.post("/admin/stores/store/add/", tienda_form())
    assert r.status_code == 302, r.content.decode()[:2000]
    t = Store.objects.get(name="Tienda F")
    assert "Tienda F" in admin.get("/admin/stores/store/").content.decode()
    admin.post(f"/admin/stores/store/{t.pk}/change/", tienda_form(name="Tienda F2", base_url="https://f2.example"))
    t.refresh_from_db()
    assert (t.name, t.base_url) == ("Tienda F2", "https://f2.example")


def test_T_ADM_003_desactivar_tienda_la_saca_de_la_comparacion(admin):
    p1, o = escenario_p1()
    b = Store.objects.get(name="Tienda B")
    admin.post("/admin/stores/store/", {"action": "desactivar", "_selected_action": [b.pk]})
    b.refresh_from_db()
    assert b.is_active is False and Store.objects.filter(pk=b.pk).exists()
    tiendas = [x["store"]["name"] if isinstance(x.get("store"), dict) else x.get("store")
               for x in compare(p1)["offers"]]
    assert "Tienda B" not in str(tiendas)


def test_T_ADM_004_categorias_crear_y_desactivar_se_refleja_en_publico(admin):
    admin.post("/admin/catalog/category/add/", {"name": "Prueba", "is_active": "on",
                                                "relevant_variant_attributes": "[]"})
    cat = Category.objects.get(name="Prueba")
    assert "Prueba" in Client().get("/api/categories/").content.decode()
    admin.post("/admin/catalog/category/", {"action": "desactivar", "_selected_action": [cat.pk]})
    assert "Prueba" not in Client().get("/api/categories/").content.decode()


def test_T_ADM_005_editar_producto_canonico(admin):
    p = producto("Licuadora Y 600 W")
    r = admin.get(f"/admin/catalog/product/{p.pk}/change/")
    assert r.status_code == 200
    html = r.content.decode()
    for campo in ("name", "description", "category", "variant_attributes"):
        assert f'name="{campo}"' in html
    assert "images-TOTAL_FORMS" in html and "specifications-TOTAL_FORMS" in html


def test_T_ADM_006_coincidencias_pendientes_muestran_producto_propuesto(admin):
    p1, o = escenario_p1()
    html = admin.get("/admin/comparison/productmatch/?status__exact=pending").content.decode()
    assert "Tienda C" in html and "Teléfono X 128 GB Negro" in html
    assert "Tienda A" not in html


def test_T_ADM_007_aprobar_y_rechazar_queda_auditado_y_cambia_mejor_precio(admin):
    p1, o = escenario_p1()
    m = ProductMatch.objects.get(offer=o["C"])
    admin.post("/admin/comparison/productmatch/", {"action": "aprobar", "_selected_action": [m.pk]})
    m.refresh_from_db()
    assert m.status == "approved" and m.decided_manually
    mejor = [x for x in compare(p1)["offers"] if x["is_best_price"]]
    assert len(mejor) == 1 and str(mejor[0]["price"]).startswith("749")
    admin.post("/admin/comparison/productmatch/", {"action": "rechazar", "_selected_action": [m.pk]})
    mejor = [x for x in compare(p1)["offers"] if x["is_best_price"]]
    assert str(mejor[0]["price"]).startswith("779")
    log = MatchAuditLog.objects.filter(match=m).order_by("at")
    assert [x.action for x in log] == ["approve", "reject"]
    assert all(x.actor and x.actor.email == ADMIN for x in log)


def test_T_ADM_007_reasignar_coincidencia(admin):
    p1, o = escenario_p1()
    p2 = producto("Teléfono X 256 GB Negro")
    m = ProductMatch.objects.get(offer=o["C"])
    r = admin.post(f"/admin/comparison/productmatch/{m.pk}/reasignar/", {"product": p2.pk})
    assert r.status_code == 302
    m.refresh_from_db()
    assert m.product_id == p2.pk and m.audit.filter(action="reassign").exists()


def test_T_ADM_008_ofertas_filtrables_por_tienda_producto_y_coincidencia(admin):
    from tests.dominio.fixtures import asociar, oferta
    escenario_p1()
    # Django solo muestra un filtro si hay más de una opción: un segundo producto con oferta.
    asociar(oferta(Store.objects.get(name="Tienda A"), "35.00", title="Licuadora Y 600 W"), producto("Licuadora Y 600 W"))
    html = admin.get("/admin/offers/offer/").content.decode()
    for f in ("store__id__exact", "match__status__exact", "match__product"):
        assert f in html
    solo_a = admin.get(f"/admin/offers/offer/?store__id__exact={Store.objects.get(name='Tienda A').pk}")
    assert "799" in solo_a.content.decode() and "779" not in solo_a.content.decode()


def test_T_ADM_009_010_ejecuciones_y_errores(admin):
    c = tienda("Tienda C")
    run = ExtractionRun.objects.create(store=c, source="html", status="failed", errors=1,
                                       error_detail=["TimeoutError: la tienda no respondió"])
    html = admin.get("/admin/extraction/extractionrun/").content.decode()
    assert "Tienda C" in html and "Fallida" in html
    d = admin.get(f"/admin/extraction/extractionrun/{run.pk}/change/").content.decode()
    for texto in ("extraction", "Tienda C", "TimeoutError", "la tienda no respondió"):
        assert texto in d


def test_T_ADM_011_no_se_muestran_secretos(admin, monkeypatch):
    monkeypatch.setenv("TIENDA_F_TOKEN", "valor-super-secreto")
    t = tienda("Tienda F", credentials_env_var="TIENDA_F_TOKEN")
    for url in ("/admin/stores/store/", f"/admin/stores/store/{t.pk}/change/"):
        assert "valor-super-secreto" not in admin.get(url).content.decode()


@pytest.mark.parametrize("modelo", ["stores/store", "catalog/category", "catalog/product", "offers/offer",
                                    "comparison/productmatch", "extraction/extractionrun"])
def test_T_ADM_012_sin_borrado_fisico(admin, modelo):
    html = admin.get(f"/admin/{modelo}/").content.decode()
    assert 'value="delete_selected"' not in html


def test_T_ADM_012_borrar_por_url_esta_prohibido(admin):
    t = tienda("Tienda F")
    assert admin.post(f"/admin/stores/store/{t.pk}/delete/", {"post": "yes"}).status_code == 403
    assert Store.objects.filter(pk=t.pk).exists()


def test_panel_en_espanol_con_marca(admin):
    html = admin.get("/admin/").content.decode()
    assert "DealMatch" in html and "Tiendas" in html
