from django.http import JsonResponse


def health(request):
    """Prueba de humo: la API responde (base de T-ARQ-007)."""
    return JsonResponse({"status": "ok"})
