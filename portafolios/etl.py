def leer_pesos(hoja):
    
    filas = hoja.values # Leer todas las filas de la hoja

    encabezado = next(filas)
    portafolios = list(encabezado[2:])  # Desde la tercera columna hasta el final
    # ['portafolio 1', 'portafolio 2']

    # Cada fila corresponde a un activo. *pesos recoge sus pesos en el orden de las columnas.
    for fecha, activo, *pesos in filas:
        # Saltamos solo las filas completamente vacias
        if all(valor is None for valor in (fecha, activo, *pesos)):
            continue

        # zip empareja cada portafolio del encabezado con el peso de esa misma columna.
        for portafolio, peso in zip(portafolios, pesos, strict=True):
            # yield entrega una posición por vez y continúa cuando se pide la siguiente.
            yield {
                "fecha": fecha,
                "activo": activo,
                "portafolio": portafolio,
                "peso_inicial": peso,
            }

def leer_precios(hoja):
    
    filas = hoja.values

    encabezado = next(filas)
    activos = list(encabezado[1:])  # 2nda col hasta fin ["EEUU", "Europa", "Japon"....]


    # Cada fila corresponde a un activo. *precios recoge sus precios en el orden de las columnas.
    for fecha, *precios in filas:
        # Saltamos solo las filas completamente vacias
        if all(valor is None for valor in (fecha, *precios)):
            continue

        # zip empareja cada activo con su precio.
        for activo, precio in zip(activos, precios, strict=True):
            # yield entrega una posición por vez y continúa cuando se pide la siguiente.
            yield {
                "fecha": fecha,
                "activo": activo,
                "precio": precio,
            }
