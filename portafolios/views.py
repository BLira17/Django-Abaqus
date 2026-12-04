from datetime import date

from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .calculos import calcular_evolucion, calcular_montos_diarios
from .models import Portafolio


def _consultar_serie(request, portafolio_id, nombre, obtener_serie):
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
        serie = obtener_serie(portafolio, inicio, fin)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=409)

    return JsonResponse({"portafolio_id": portafolio.pk, nombre: serie})


def _valores_diarios(portafolio, inicio, fin):
    montos_por_fecha = calcular_montos_diarios(portafolio, inicio, fin)
    # Sumamos con precisión decimal y mostramos el valor en USD con dos decimales.
    return [
        {"fecha": fecha, "valor_portafolio": format(sum(montos.values()), ".2f")}
        for fecha, montos in montos_por_fecha.items()
    ]


def _pesos_diarios(portafolio, inicio, fin):
    evolucion = calcular_evolucion(portafolio, inicio, fin)
    pesos_diarios = []
    for dia in evolucion:
        pesos = {}
        for activo, peso in dia["pesos"].items():
            pesos[activo] = format(peso, ".8f")
        pesos_diarios.append({"fecha": dia["fecha"], "pesos": pesos})
    return pesos_diarios


@require_GET
def valores(request, portafolio_id):
    return _consultar_serie(request, portafolio_id, "valores", _valores_diarios)


@require_GET
def pesos(request, portafolio_id):
    return _consultar_serie(request, portafolio_id, "pesos", _pesos_diarios)
