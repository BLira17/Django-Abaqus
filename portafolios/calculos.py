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


def calcular_montos_diarios(portafolio, fecha_inicio, fecha_fin):
    """Devuelve los montos por activo, agrupados por fecha con precios."""
    if fecha_inicio > fecha_fin:
        raise ValueError("La fecha de inicio del rango debe ser anterior o igual a la fecha final.")

    # Calculamos las cantidades con los datos del primer dia del portafolio.
    # Esas unidades quedan fijas, incluso si consultamos un rango que empieza despues
    datos = obtener_datos_iniciales(portafolio)
    cantidades = calcular_cantidades_iniciales(datos)

    #Mapeamos el nombre del activo a la cantidad inicial de unidades que tenemos de ese activo
    unidades = {}
    for fila in cantidades:
        activo = fila["activo"]
        unidades[activo] = fila["cantidad_inicial"]

    # Las claves de unidades son los nombres de los activos. Buscamos sus precios en el rango
    # solicitado a partir del inicio de la cartera. Al recorrer la consulta obtenemos tuplas
    # (fecha, nombre del activo, precio), ordenadas por fecha y nombre
    precios = Precio.objects.filter(
        activo__nombre__in=unidades,
        fecha__range=(max(fecha_inicio, portafolio.fecha_inicio), fecha_fin),
    ).order_by("fecha", "activo__nombre").values_list("fecha", "activo__nombre", "valor")

    # El monto en dolares cambia con el precio del dia: unidades fijas por precio diario
    montos_por_fecha = {}
    for fecha, activo, precio in precios:
        montos = montos_por_fecha.setdefault(fecha, {})
        montos[activo] = unidades[activo] * precio
    # diccionario de diccionarios. La clave exterior es la fecha. Dentro de cada fecha, la clave es el nombre del activo y el valor es el monto en dolares de esa posición ese día

    for fecha, montos in montos_por_fecha.items():
        faltantes = unidades.keys() - montos.keys()
        if faltantes:
            raise ValueError(f"Faltan precios para el {fecha}: {', '.join(sorted(faltantes))}.")

    return montos_por_fecha


def calcular_evolucion(portafolio, fecha_inicio, fecha_fin):
    """Devuelve el valor de la cartera, los montos y los pesos por fecha con precios."""
    montos_por_fecha = calcular_montos_diarios(portafolio, fecha_inicio, fecha_fin)
    evolucion = []
    for fecha, montos in montos_por_fecha.items():
        # Suma de todos los montos antes de calcular que fracción del total representa cada uno
        valor_portafolio = sum(montos.values())
        if valor_portafolio == 0:
            raise ValueError(f"No se pueden calcular los pesos del día porque el valor total es cero")
       
        pesos = {} # Cada clave es el nombre de un activo y cada valor es la fracción del portafolio que representa ese activo.
        for activo, monto in montos.items():
            pesos[activo] = monto / valor_portafolio


        # lista con un diccionario por cada fecha con precios, ordenada de la más antigua a la más reciente.
        evolucion.append({
            "fecha": fecha,
            "valor_portafolio": valor_portafolio,
            "montos": montos,
            "pesos": pesos,
        })
    
    return evolucion

