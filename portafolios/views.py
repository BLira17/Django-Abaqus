from datetime import date

from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .calculos import calcular_montos_diarios
from .models import Portafolio


@require_GET
def valores(request, portafolio_id):
    try:
        inicio = date.fromisoformat(request.GET.get("fecha_inicio", ""))
        fin = date.fromisoformat(request.GET.get("fecha_fin", ""))
    except ValueError:
        return JsonResponse({"error": "Indica fecha_inicio y fecha_fin en formato AAAA-MM-DD."}, status=400)
    if inicio > fin:
        return JsonResponse({"error": "fecha_inicio debe ser anterior o igual a fecha_fin."}, status=400)

    try:
        portafolio = Portafolio.objects.get(pk=portafolio_id)
    except Portafolio.DoesNotExist:
        return JsonResponse({"error": "Portafolio inexistente."}, status=404)

    try:
        montos_por_fecha = calcular_montos_diarios(portafolio, inicio, fin)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=409)

    # Sumamos con precisión decimal y mostramos el valor en USD con dos decimales.
    valores_diarios = [
        {"fecha": fecha, "valor_portafolio": format(sum(montos.values()), ".2f")}
        for fecha, montos in montos_por_fecha.items()
    ]
    return JsonResponse({"portafolio_id": portafolio.pk, "valores": valores_diarios})
