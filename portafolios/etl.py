from decimal import Decimal

from openpyxl import load_workbook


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


    # Cada fila trae los precios de una fecha, uno por cada activo del encabezado.
    for fecha, *precios in filas:
        # Saltamos solo las filas completamente vacias
        if all(valor is None for valor in (fecha, *precios)):
            continue

        # zip empareja cada activo con su precio.
        for activo, precio in zip(activos, precios, strict=True):
            # Entregamos un precio por activo y fecha.
            yield {
                "fecha": fecha,
                "activo": activo,
                "precio": precio,
            }


def cargar_datos(ruta_excel):
    """Carga los pesos iniciales y los precios y devuelve los totales procesados."""
    from django.conf import settings
    from django.db import transaction
    from .models import Activo, Portafolio, Posicion, Precio

    # Leemos ambas hojas antes de cerrar el Excel y empezar a escribir en la base.
    libro = load_workbook(ruta_excel, read_only=True, data_only=True)
    try:
        # Listas de diccionarios.
        pesos = list(leer_pesos(libro["weights"]))
        precios = list(leer_precios(libro["Precios"])) 

    finally:
        libro.close()

    if not pesos or not precios:
        raise ValueError("Ambas hojas deben contener datos.")

    # Si falla algún registro, Django revierte toda la carga.
    with transaction.atomic():
        # Guardamos los objetos por nombre para reutilizarlos cuando aparecen en otra fila.
        activos = {}
        portafolios = {}
        for registro in pesos:
            nombre = registro["activo"]
            # Creamos el activo si no existe. El nombre es único, así que no hay riesgo de duplicados
            if nombre not in activos:
                activos[nombre], _ = Activo.objects.get_or_create(nombre=nombre)

            cartera = registro["portafolio"]
            if cartera not in portafolios:
                portafolios[cartera], _ = Portafolio.objects.get_or_create(
                    nombre=cartera,
                    defaults={
                        "fecha_inicio": registro["fecha"],
                        "valor_inicial": settings.CAPITAL_INICIAL_PORTAFOLIO_USD,
                    },
                )

            # El par portafolio-activo identifica la posición. Al recargar, se actualiza su peso.
            Posicion.objects.update_or_create(
                portafolio=portafolios[cartera],
                activo=activos[nombre],
                defaults={"peso_inicial": Decimal(str(registro["peso_inicial"]))},
            )

        # Hasta este punto tenemos todos los activos y portafolios creados, y sus posiciones con los pesos iniciales

        # Ahora cargamos los precios
        # Las hojas podrian ordenan los activos de forma distinta. Buscamos cada uno por su nombre.
        registros = []
        for registro in precios:
            nombre = registro["activo"]
            if nombre not in activos:
                raise ValueError(f"El activo {nombre!r} de Precios no aparece en weights.")
            registros.append(Precio(
                activo=activos[nombre],
                fecha=registro["fecha"],
                valor=Decimal(str(registro["precio"])),
            ))

        # Guardamos los precios por lotes en la BD. Si uno ya existe para ese activo y fecha, actualizamos su valor.
        Precio.objects.bulk_create(
            registros,
            update_conflicts=True,
            unique_fields=["activo", "fecha"],
            update_fields=["valor"],
        )

    return {
        "activos": len(activos),
        "portafolios": len(portafolios),
        "posiciones": len(pesos),
        "precios": len(registros),
    }
