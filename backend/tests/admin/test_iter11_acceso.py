"""Iteración 11 — Acceso administrativo con Google y lista de correos (docs/tdd/03 §2, T-AUT-001…007).
D-06 sigue abierta: los tests se escriben contra un VERIFICADOR DE IDENTIDAD simulado (T-AUT-007).
PROPUESTA: en producción el verificador valida el ID token de Google Identity Services."""
from pathlib import Path

import pytest
from django.test import Client, override_settings

from common.auth import identidad

pytestmark = pytest.mark.django_db

AUTORIZADO = "admin@dealmatch.test"
VERIF = "tests.admin.test_iter11_acceso.VerificadorFalso"


class VerificadorFalso:
    """El 'token' es el propio correo: simula a Google sin red."""
    def verificar(self, token):
        if not token or "@" not in token:
            raise identidad.IdentidadInvalida("token inválido")
        return token.strip()


def entrar(c, correo):
    return c.post("/admin/google/", {"credential": correo})


@pytest.fixture
def cfg(settings):
    settings.ADMIN_IDENTITY_VERIFIER = VERIF
    settings.ADMIN_ALLOWED_EMAILS = [AUTORIZADO]
    return settings


def test_T_AUT_001_cuenta_no_autorizada_ve_acceso_denegado(cfg):
    c = Client()
    r = entrar(c, "intruso@gmail.com")
    assert r.status_code == 403
    assert "Acceso denegado" in r.content.decode()
    assert c.get("/admin/").status_code == 302


def test_T_AUT_002_cuenta_autorizada_entra_al_panel(cfg):
    c = Client()
    r = entrar(c, AUTORIZADO)
    assert r.status_code == 302 and r["Location"].startswith("/admin/")
    assert c.get("/admin/").status_code == 200


def test_T_AUT_002_correo_no_distingue_mayusculas(cfg):
    c = Client()
    entrar(c, "Admin@DealMatch.test")
    assert c.get("/admin/").status_code == 200


def test_T_AUT_003_correo_retirado_de_la_lista_pierde_el_acceso(cfg):
    c = Client()
    entrar(c, AUTORIZADO)
    cfg.ADMIN_ALLOWED_EMAILS = []
    assert c.get("/admin/").status_code == 302  # sesión vigente también se corta
    assert entrar(Client(), AUTORIZADO).status_code == 403


def test_T_AUT_004_lista_y_credenciales_vienen_del_entorno(repo_root):
    base = (repo_root / "backend/config/settings/base.py").read_text()
    assert 'env_list("ADMIN_ALLOWED_EMAILS"' in base
    assert 'env("GOOGLE_OAUTH_CLIENT_ID"' in base
    ejemplo = (repo_root / ".env.example").read_text()
    for v in ("ADMIN_ALLOWED_EMAILS=", "GOOGLE_OAUTH_CLIENT_ID="):
        assert f"\n{v}\n" in f"\n{ejemplo}\n"


@pytest.mark.parametrize("ruta", ["/admin/", "/admin/stores/store/", "/admin/comparison/productmatch/",
                                  "/admin/extraction/extractionrun/"])
def test_T_AUT_005_anonimo_es_redirigido_al_acceso(cfg, ruta):
    r = Client().get(ruta)
    assert r.status_code == 302 and "/admin/login/" in r["Location"]


def test_T_AUT_006_mismo_dominio_no_basta(cfg):
    assert entrar(Client(), "otro@dealmatch.test").status_code == 403


def test_T_AUT_006_lista_vacia_no_autoriza_a_nadie(cfg):
    cfg.ADMIN_ALLOWED_EMAILS = []
    assert entrar(Client(), AUTORIZADO).status_code == 403


def test_token_invalido_es_denegado_sin_detalles(cfg):
    r = entrar(Client(), "basura")
    assert r.status_code == 403
    assert "Traceback" not in r.content.decode()


def test_usuario_staff_sin_correo_autorizado_no_entra(cfg, django_user_model):
    u = django_user_model.objects.create_user("viejo", "viejo@dealmatch.test", "x", is_staff=True, is_superuser=True)
    c = Client()
    c.force_login(u)
    assert c.get("/admin/").status_code == 302


def test_no_hay_inicio_de_sesion_con_contrasena(cfg, django_user_model):
    django_user_model.objects.create_user("x", AUTORIZADO, "clave", is_staff=True, is_superuser=True)
    r = Client().post("/admin/login/", {"username": "x", "password": "clave"})
    assert Client().get("/admin/").status_code == 302
    assert 'name="password"' not in r.content.decode()


def test_pagina_de_acceso_en_espanol_con_boton_google(cfg):
    cfg.GOOGLE_OAUTH_CLIENT_ID = "cliente-de-prueba.apps.googleusercontent.com"
    html = Client().get("/admin/login/").content.decode()
    assert "Iniciar sesión con Google" in html or "g_id_signin" in html
    assert "cliente-de-prueba" in html


def test_verificador_de_desarrollo_solo_con_debug(settings):
    settings.DEBUG = False
    with pytest.raises(identidad.IdentidadInvalida):
        identidad.VerificadorDesarrollo().verificar("admin@dealmatch.test")


def test_verificador_google_rechaza_audiencia_ajena(settings, monkeypatch):
    settings.GOOGLE_OAUTH_CLIENT_ID = "mio"
    monkeypatch.setattr(identidad, "_tokeninfo", lambda t: {
        "aud": "otro", "iss": "accounts.google.com", "email": "a@b.c", "email_verified": "true"})
    with pytest.raises(identidad.IdentidadInvalida):
        identidad.VerificadorGoogle().verificar("tok")


def test_verificador_google_rechaza_correo_no_verificado(settings, monkeypatch):
    settings.GOOGLE_OAUTH_CLIENT_ID = "mio"
    monkeypatch.setattr(identidad, "_tokeninfo", lambda t: {
        "aud": "mio", "iss": "https://accounts.google.com", "email": "a@b.c", "email_verified": "false"})
    with pytest.raises(identidad.IdentidadInvalida):
        identidad.VerificadorGoogle().verificar("tok")


def test_verificador_google_acepta_token_valido(settings, monkeypatch):
    settings.GOOGLE_OAUTH_CLIENT_ID = "mio"
    monkeypatch.setattr(identidad, "_tokeninfo", lambda t: {
        "aud": "mio", "iss": "accounts.google.com", "email": "A@B.c", "email_verified": "true"})
    assert identidad.VerificadorGoogle().verificar("tok") == "a@b.c"
