from django.http import JsonResponse


def health(request):
    """Prueba de humo: la API responde (base de T-ARQ-007)."""
    return JsonResponse({"status": "ok"})


def _es_api(request):
    return request.path.startswith("/api/")


def not_found(request, exception=None):
    """404 JSON en español para /api/ (T-API-013, T-API-014)."""
    if _es_api(request):
        return JsonResponse({"detail": "No encontramos lo que buscas."}, status=404)
    from django.views.defaults import page_not_found
    return page_not_found(request, exception)


def server_error(request):
    if _es_api(request):
        return JsonResponse({"detail": "Algo salió mal. Intenta de nuevo en unos minutos."}, status=500)
    from django.views.defaults import server_error as default
    return default(request)


def api_not_found(request, *args, **kwargs):
    """Cualquier ruta /api/ desconocida: 404 JSON en español, también con DEBUG (T-API-013/014)."""
    return JsonResponse({"detail": "No encontramos lo que buscas."}, status=404)
