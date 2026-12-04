from .models import Precio


def obtener_datos_iniciales(portafolio):
    # Traemos cada posición junto con su activo para poder leer el nombre en la misma consulta.
    posiciones = portafolio.posiciones.select_related("activo").order_by("activo__nombre")

    # Buscamos los precios de la fecha inicial y los indexamos por activo.
    precios_iniciales = dict(
        Precio.objects.filter(
            fecha=portafolio.fecha_inicio,
            activo_id__in=portafolio.posiciones.values_list("activo_id", flat=True),
        ).values_list("activo_id", "valor")
    )

    datos = []
    for posicion in posiciones:
        if posicion.activo_id not in precios_iniciales:
            raise ValueError(
                f"Falta el precio de {posicion.activo.nombre} para el {portafolio.fecha_inicio}."
            )

        # Juntamos el peso de la posición, el capital de la cartera y el precio del activo.
        datos.append({
            "activo": posicion.activo.nombre,
            "peso_inicial": posicion.peso_inicial,
            "valor_inicial": portafolio.valor_inicial,
            "precio_inicial": precios_iniciales[posicion.activo_id],
        })
    # Salida esperada: lista de diccionarios (uno por activo), ejemplo de Europa en el portafolio 1:
    # {"activo": "Europa", "peso_inicial": Decimal("0.08700000"),
    #  "valor_inicial": Decimal("1000000000.00"), "precio_inicial": Decimal("66.03")}
    return datos

def calcular_cantidades_iniciales(datos):
    """Devuelve las unidades iniciales de cada activo del portafolio"""
    cantidades = []
    for fila in datos:
        precio = fila["precio_inicial"]
        if precio <= 0:
            raise ValueError(f"El precio inicial de {fila['activo']} debe ser mayor a cero.")

        # El peso indica que parte del capital se invierte en este activo
        monto_inicial = fila["peso_inicial"] * fila["valor_inicial"]
        cantidades.append({
            "activo": fila["activo"],
            "cantidad_inicial": monto_inicial / precio,
        })
    return cantidades