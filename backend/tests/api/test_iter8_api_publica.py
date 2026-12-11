"""Iteración 8 — API REST pública (docs/tdd/03 §1, T-API-001…017).
Rutas PROPUESTAS (03: "el contrato es lo que se prueba"):
  GET /api/categories/                     categorías activas
  GET /api/categories/<id>/products/      exploración por categoría
  GET /api/products/?q=                    búsqueda (tarjetas)
  GET /api/products/<id>/                  detalle + comparación de ofertas
  GET /api/products/<id>/history/          historial de precios
  GET /api/offers/recent/                  ofertas recientes para inicio
T-API-010 se FIJA aquí: producto desactivado => 410 con status "inactivo"."""
import json

import pytest
from django.test import Client

from apps.catalog.models import Category, ProductImage, ProductSpecification
from apps.price_history.models import PriceRecord
from tests.dominio.fixtures import asociar, escenario_p1, hace, oferta, producto, tienda

pytestmark = pytest.mark.django_db

TECNICO = ("Traceback", "File \"", ".py", "SELECT ", "apps.", "django", "Exception", "/workspace")


@pytest.fixture
def api():
    return Client(raise_request_exception=False)


def sin_detalles_tecnicos(r):
    texto = r.content.decode()
    assert r["Content-Type"].startswith("application/json"), r["Content-Type"]
    cuerpo = json.loads(texto)
    assert isinstance(cuerpo.get("detail"), str) and cuerpo["detail"].strip()
    for marca in TECNICO:
        assert marca not in texto, f"{marca!r} filtrado en {texto}"
    return cuerpo


def detalle(api, p):
    r = api.get(f"/api/products/{p.pk}/")
    assert r.status_code == 200, r.content
    return r.json()


def mejores(det):
    return [o for o in det["comparison"]["offers"] if o["is_best_price"]]


# ---------- Búsqueda (tarjetas) ----------

CAMPOS_TARJETA = {"id", "name", "image", "brand", "model", "min_price", "currency",
                  "store_count", "has_best_price", "price_checked_at"}


def test_T_API_001_busqueda_devuelve_tarjetas_completas(api):
    p1, _ = escenario_p1()
    r = api.get("/api/products/", {"q": "telefono"})
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["count"] == 1
    (t,) = cuerpo["results"]
    assert CAMPOS_TARJETA <= set(t)
    assert (t["id"], t["min_price"], t["currency"], t["store_count"]) == (p1.pk, "779.00", "USD", 2)
    assert t["has_best_price"] is True and t["price_checked_at"]
    assert t["image"] is None and t["brand"] is None and t["model"] is None


def test_T_API_002_sin_resultados_es_200_y_lista_vacia(api):
    escenario_p1()
    r = api.get("/api/products/", {"q": "zzzz inexistente"})
    assert r.status_code == 200
    assert r.json()["results"] == [] and r.json()["count"] == 0


def test_busqueda_sin_texto_es_400_en_espanol(api):
    r = api.get("/api/products/", {"q": "   "})
    assert r.status_code == 400
    assert "busca" in sin_detalles_tecnicos(r)["detail"].lower()


def test_busqueda_parametros_invalidos_son_400(api):
    for params in ({"q": "x", "ordering": "hack"}, {"q": "x", "page": "abc"}, {"q": "x", "page": "99"},
                   {"q": "x", "page_size": "-"}, {"q": "x", "category": "abc"}):
        r = api.get("/api/products/", params)
        assert r.status_code == 400, params
        sin_detalles_tecnicos(r)


# ---------- Categorías ----------

def test_T_API_003_solo_categorias_activas_con_id_nombre_slug(api):
    Category.objects.get(name="Hogar y muebles").deactivate()
    r = api.get("/api/categories/")
    assert r.status_code == 200
    filas = r.json()["results"]
    nombres = {c["name"] for c in filas}
    assert "Hogar y muebles" not in nombres and len(filas) == 4
    assert all(set(c) == {"id", "name", "slug", "product_count", "offer_count", "preview", "min_price", "currency", "max_savings_pct"} for c in filas)  # fase 7 conteos, fase 8 bento
    tec = next(c for c in filas if c["name"] == "Tecnología y electrónica")
    assert tec["slug"] == "tecnologia-y-electronica"


def test_T_API_004_categoria_inexistente_o_inactiva_es_404_en_espanol(api):
    r = api.get("/api/categories/999999/products/")
    assert r.status_code == 404
    assert "categoría" in sin_detalles_tecnicos(r)["detail"].lower()
    hogar = Category.objects.get(name="Hogar y muebles")
    hogar.deactivate()
    assert api.get(f"/api/categories/{hogar.pk}/products/").status_code == 404


def test_exploracion_de_categoria_activa_devuelve_tarjetas(api):
    p1, _ = escenario_p1()
    r = api.get(f"/api/categories/{p1.category_id}/products/")
    assert r.status_code == 200
    assert [t["id"] for t in r.json()["results"]] == [p1.pk]


# ---------- Detalle ----------

def test_T_API_005_detalle_con_campos_ausentes_explicitos(api):
    vacio = producto("Sin nada")
    d = detalle(api, vacio)
    assert d["images"] == [] and d["specifications"] == []
    assert d["description"] is None and d["model"] is None and d["brand"] is None
    completo = producto("Con todo", description="Desc", model="M1")
    ProductImage.objects.create(product=completo, url="https://img.example/1.jpg")
    ProductSpecification.objects.create(product=completo, key="Pantalla", value="6.1 in")
    d = detalle(api, completo)
    assert d["images"] == ["https://img.example/1.jpg"]
    assert d["specifications"] == [{"key": "Pantalla", "value": "6.1 in"}]
    assert (d["description"], d["model"], d["status"]) == ("Desc", "M1", "activo")


def test_T_API_006_ofertas_con_todos_sus_campos(api):
    p1, _ = escenario_p1()
    d = detalle(api, p1)
    assert d["comparison"]["offers"]
    for o in d["comparison"]["offers"]:
        assert {"store", "price", "currency", "availability", "checked_at", "url", "is_best_price"} <= set(o)
        assert {"name", "logo_url"} <= set(o["store"])
        assert o["availability"] in {"disponible", "agotado", "no_confirmado"}


def test_T_API_007_solo_tienda_b_es_mejor_precio_y_sin_pendientes(api):
    p1, o = escenario_p1()
    d = detalle(api, p1)
    (b,) = mejores(d)
    assert (b["store"]["name"], b["price"]) == ("Tienda B", "779.00")
    ids = {x["id"] for x in d["comparison"]["offers"]}
    asociar(oferta(tienda("Tienda R"), "10.00"), p1, "rejected")
    ids = {x["id"] for x in detalle(api, p1)["comparison"]["offers"]}
    assert o["C"].pk not in ids and o["D"].pk not in ids
    assert {x["store"]["name"] for x in detalle(api, p1)["comparison"]["offers"]} == {"Tienda A", "Tienda B"}


def test_T_API_008_todo_precio_tiene_fecha_y_nada_dice_tiempo_real(api):
    p1, _ = escenario_p1()
    respuestas = [api.get("/api/products/", {"q": "telefono"}), api.get(f"/api/products/{p1.pk}/"),
                  api.get(f"/api/products/{p1.pk}/history/"), api.get("/api/offers/recent/"),
                  api.get(f"/api/categories/{p1.category_id}/products/")]
    for r in respuestas:
        assert r.status_code == 200
        texto = r.content.decode().lower()
        for prohibido in ("tiempo real", "real time", "realtime", "real-time"):
            assert prohibido not in texto
    for t in respuestas[0].json()["results"]:
        assert t["min_price"] is None or t["price_checked_at"]
    for o in respuestas[1].json()["comparison"]["offers"]:
        assert o["price"] and o["checked_at"]
    for o in respuestas[3].json()["results"]:
        assert o["price"] and o["checked_at"]


# ---------- Historial ----------

def test_T_API_009_historial_ordenado_con_origen(api):
    p1, o = escenario_p1()
    oferta(o["A"].store, "789.00", url=o["A"].listing_url, checked=hace(hours=1))
    r = api.get(f"/api/products/{p1.pk}/history/")
    assert r.status_code == 200
    regs = r.json()["results"]
    # Aprobadas: A (2 registros), B y D (tienda hoy inactiva: su historia real se conserva). C pendiente: fuera.
    assert len(regs) == PriceRecord.objects.filter(offer__in=[o["A"], o["B"], o["D"]]).count() == 4
    assert o["C"].pk not in {x["offer_id"] for x in regs}
    fechas = [x["checked_at"] for x in regs]
    assert fechas == sorted(fechas)
    for x in regs:
        assert {"checked_at", "price", "currency", "offer_id", "store"} <= set(x)
        assert isinstance(x["price"], str) and x["store"]["name"] in {"Tienda A", "Tienda B", "Tienda D"}


# ---------- Producto inactivo / inexistente ----------

def test_T_API_010_producto_desactivado_es_410_identificable(api):
    p = producto("Retirado")
    p.is_active = False
    p.save()
    for ruta in (f"/api/products/{p.pk}/", f"/api/products/{p.pk}/history/"):
        r = api.get(ruta)
        assert r.status_code == 410
        assert sin_detalles_tecnicos(r)["status"] == "inactivo"


def test_T_API_011_producto_inexistente_es_404(api):
    r = api.get("/api/products/999999/")
    assert r.status_code == 404
    sin_detalles_tecnicos(r)


# ---------- Ofertas recientes ----------

def test_T_API_012_recientes_solo_confiables_y_mas_nueva_primero(api):
    p1, o = escenario_p1()
    r = api.get("/api/offers/recent/")
    assert r.status_code == 200
    filas = r.json()["results"]
    ids = [x["id"] for x in filas]
    assert o["C"].pk not in ids and o["D"].pk not in ids          # pendiente / tienda inactiva
    assert ids == [o["A"].pk, o["B"].pk]                            # A (hace 2 h) antes que B (hace 1 día)
    fechas = [x["checked_at"] for x in filas]
    assert all(fechas) and fechas == sorted(fechas, reverse=True)
    assert filas[0]["product"] == {"id": p1.pk, "name": p1.name, "image": None}  # fase 7 añade imagen


def test_recientes_excluye_productos_inactivos(api):
    p1, _ = escenario_p1()
    p1.is_active = False
    p1.save()
    assert api.get("/api/offers/recent/").json()["results"] == []


# ---------- Errores ----------

def test_T_API_013_ruta_desconocida_es_json_en_espanol(api):
    r = api.get("/api/no-existe/")
    assert r.status_code == 404
    sin_detalles_tecnicos(r)


def test_T_API_013_error_interno_no_filtra_detalles(api, monkeypatch):
    def explota(*a, **k):
        raise RuntimeError("SELECT * FROM secreto en /workspace/apps/x.py")
    monkeypatch.setattr("apps.catalog.api.search_products", explota)
    r = api.get("/api/products/", {"q": "telefono"})
    assert r.status_code == 500
    assert "intenta" in sin_detalles_tecnicos(r)["detail"].lower()


# ---------- Superficie de la API ----------

@pytest.mark.parametrize("ruta", ["/api/auth/login/", "/api/login/", "/api/register/", "/api/auth/register/",
                                  "/api/users/", "/api/favorites/", "/api/me/favorites/"])
def test_T_API_014_no_hay_cuentas_ni_favoritos_de_servidor(api, ruta):
    assert api.get(ruta).status_code == 404
    assert api.post(ruta, {}).status_code == 404


def test_T_API_015_anonimo_no_puede_escribir(api):
    p1, _ = escenario_p1()
    rutas = ["/api/categories/", "/api/products/", f"/api/products/{p1.pk}/",
             f"/api/products/{p1.pk}/history/", "/api/offers/recent/",
             f"/api/categories/{p1.category_id}/products/"]
    for ruta in rutas:
        for metodo in ("post", "put", "patch", "delete"):
            r = getattr(api, metodo)(ruta, {}, content_type="application/json")
            assert r.status_code in (401, 403, 405), (metodo, ruta, r.status_code)
            assert "permitid" in sin_detalles_tecnicos(r)["detail"].lower()
    assert api.get(f"/api/products/{p1.pk}/").status_code == 200   # nada cambió


def test_T_API_016_url_de_compra_es_la_de_la_tienda(api):
    p1, o = escenario_p1()
    urls = {x["id"]: x["url"] for x in detalle(api, p1)["comparison"]["offers"]}
    assert urls[o["A"].pk] == o["A"].listing_url == "https://tiendaa.example/p/799.00"
    assert all(u.startswith("https://tienda") and "testserver" not in u for u in urls.values())


# ---------- Consistencia tarjeta ↔ detalle ----------

def _tarjeta(api, p):
    return next(t for t in api.get("/api/products/", {"q": p.name}).json()["results"] if t["id"] == p.pk)


def test_T_API_017_precio_de_tarjeta_coincide_con_mejor_precio(api):
    p1, _ = escenario_p1()
    (b,) = mejores(detalle(api, p1))
    t = _tarjeta(api, p1)
    assert (t["min_price"], t["price_checked_at"]) == (b["price"], b["checked_at"])


def test_T_API_017_coincide_tambien_cuando_se_suma_envio(api):
    """A: 100 + 50 envío; B: 120 + 0 envío -> Mejor precio B (RN-7). La tarjeta no puede decir 100."""
    p = producto("Licuadora Z")
    asociar(oferta(tienda("Tienda A"), "100.00", shipping_cost="50.00"), p)
    asociar(oferta(tienda("Tienda B"), "120.00", shipping_cost="0.00"), p)
    (b,) = mejores(detalle(api, p))
    t = _tarjeta(api, p)
    assert b["store"]["name"] == "Tienda B"
    assert t["min_price"] == b["price"] == "120.00" and t["has_best_price"] is True


def test_T_API_013_404_de_api_es_json_incluso_con_debug(api, settings):
    """En desarrollo (DEBUG=True) Django mostraría su página HTML de depuración."""
    settings.DEBUG = True
    r = api.get("/api/favorites/")
    assert r.status_code == 404
    sin_detalles_tecnicos(r)


def test_D16_oferta_expone_su_origen_para_que_la_interfaz_no_llame_tienda_a_un_dataset(api):
    p1, _ = escenario_p1()
    d = detalle(api, p1)
    for o in d["comparison"]["offers"]:
        assert o["source"] in {"scraping", "dataset"}
