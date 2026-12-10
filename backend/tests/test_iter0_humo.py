"""Iteración 0 — Prueba de humo del esqueleto (base de T-ARQ-007)."""
from django.core.management import call_command


def test_django_check_sin_errores():
    call_command("check", fail_level="ERROR")


def test_health_responde_200(client):
    r = client.get("/api/health/")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
