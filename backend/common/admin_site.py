"""Sitio administrativo de DealMatch (RF-13…RF-16, FLUJO-6, FLUJO-7).
Solo entra quien inicia sesión con Google y está en ADMIN_ALLOWED_EMAILS. Sin contraseñas."""
from django.conf import settings
from django.contrib import admin
from django.contrib.auth import get_user_model, login
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt

from common.auth import identidad


class DealMatchAdminSite(admin.AdminSite):
    site_header = "DealMatch · Administración"
    site_title = "DealMatch"
    index_title = "Mantenimiento y revisión de datos"

    def has_permission(self, request):
        u = request.user
        return bool(u.is_active and u.is_staff and identidad.correo_autorizado(u.email))

    def get_urls(self):
        return [path("google/", csrf_exempt(self.google), name="google")] + super().get_urls()

    def _pagina_acceso(self, request, status=200, denegado=False):
        return TemplateResponse(request, "admin_dealmatch/acceso.html", {
            **self.each_context(request),
            "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
            "desarrollo": identidad.es_desarrollo(),
            "denegado": denegado,
            "siguiente": request.GET.get("next", ""),
        }, status=status)

    def login(self, request, extra_context=None):
        # No hay inicio de sesión con contraseña: cualquier POST se ignora.
        if request.method == "GET" and self.has_permission(request):
            return redirect("admin:index")
        return self._pagina_acceso(request)

    def google(self, request):
        if request.method != "POST":
            return redirect("admin:login")
        # Google Identity Services envía g_csrf_token en cookie y formulario (double submit).
        cookie = request.COOKIES.get("g_csrf_token")
        if cookie and cookie != request.POST.get("g_csrf_token"):
            return self._pagina_acceso(request, status=403, denegado=True)
        try:
            correo = identidad.verificador().verificar(request.POST.get("credential", ""))
        except identidad.IdentidadInvalida:
            return self._pagina_acceso(request, status=403, denegado=True)
        if not identidad.correo_autorizado(correo):
            return self._pagina_acceso(request, status=403, denegado=True)
        User = get_user_model()
        user, _ = User.objects.get_or_create(username=correo, defaults={"email": correo})
        user.email, user.is_staff, user.is_superuser, user.is_active = correo, True, True, True
        user.set_unusable_password()
        user.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        siguiente = request.POST.get("next") or request.GET.get("next") or ""
        if siguiente and url_has_allowed_host_and_scheme(siguiente, {request.get_host()}) \
                and siguiente.startswith("/admin/"):
            return redirect(siguiente)
        return redirect("admin:index")
