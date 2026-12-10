"""Iteración 2 — Tiendas (docs/tdd/02 §2, T-STO-001…006)."""
import pytest
from django.core.exceptions import ValidationError

from apps.stores.models import Store
from apps.stores.representation import store_summary

from .fixtures import tienda

pytestmark = pytest.mark.django_db


def test_T_STO_001_crear_tienda_activa():
    t = tienda("Tienda A", logo_url="https://a.example/logo.png")
    t.refresh_from_db()
    assert t.is_active and t.base_url == "https://tiendaa.example"


def test_T_STO_001_url_base_invalida_se_rechaza():
    with pytest.raises(ValidationError):
        Store(name="Mala", base_url="tienda.example").full_clean()


def test_T_STO_002_desactivar_no_borra_ni_recopila():
    t = tienda("Tienda D")
    t.deactivate()
    t.refresh_from_db()
    assert Store.objects.filter(pk=t.pk).exists()
    assert not t.is_active and not t.can_be_collected()
    # T-STO-002 "sus ofertas dejan de ser vigentes" se verifica en T-OFF-015.


def test_T_STO_003_configuracion_de_fuente():
    t = tienda("Tienda B", extractor_type="html", requires_javascript=True,
               extraction_allowed=True, request_delay_seconds=3, max_requests_per_run=50)
    t.refresh_from_db()
    assert (t.extractor_type, t.requires_javascript, t.extraction_allowed) == ("html", True, True)
    assert (t.request_delay_seconds, t.max_requests_per_run) == (3, 50)


def test_T_STO_004_extraccion_no_permitida_no_se_recopila():
    assert tienda("Tienda E", extraction_allowed=False).can_be_collected() is False
    assert tienda("Tienda A").can_be_collected() is True


def test_T_STO_005_sin_credenciales_en_texto_plano():
    campos = {f.name.lower() for f in Store._meta.get_fields()}
    prohibidos = ("password", "secret", "token", "api_key", "apikey", "clave", "contrasena")
    assert [c for c in campos if any(p in c for p in prohibidos)] == []
    t = tienda("Tienda S", credentials_env_var="TIENDA_S_API_KEY")
    with pytest.raises(ValidationError):
        Store(name="X", base_url="https://x.example", credentials_env_var="sk-123 abc!").full_clean()
    assert t.credentials_env_var == "TIENDA_S_API_KEY"


def test_T_STO_006_tienda_sin_logo_muestra_solo_nombre():
    s = store_summary(tienda("Tienda A"))
    assert s == {"id": s["id"], "name": "Tienda A", "logo_url": None}
