# Práctica de Abaqus Solutions

Proyecto en Django que calcula la evolución diaria de dos portafolios de inversión a partir de los datos de la práctica de Abaqus Solutions. Cada portafolio parte con USD 1.000.000.000 el 15 de febrero de 2022. Las cantidades de los 17 activos se mantienen fijas desde esa fecha. Al cambiar los precios, cambian tanto el valor total de la cartera como la participación de cada activo.

## Qué se implementó

1. **Modelo de datos.** Django guarda los activos, portafolios, posiciones iniciales y precios diarios en SQLite. Cada posición vincula un activo con un portafolio y su peso inicial. El precio de un activo se guarda una sola vez por fecha y se comparte entre ambos portafolios. [Modelos](portafolios/models.py)
2. **Carga desde Excel.** La función `cargar_datos` lee las hojas `weights` y `Precios` con openpyxl, relaciona los activos por nombre y guarda los registros mediante el ORM de Django. Toda la carga se realiza en una transacción. Volver a cargar el archivo actualiza los pesos y precios existentes sin duplicarlos. [Carga de datos](portafolios/etl.py)
3. **Cálculo de la cartera.** Para cada activo, la cantidad inicial se obtiene multiplicando su peso inicial por el capital del portafolio y dividiendo por su precio inicial. Cada día se multiplica esa cantidad por el precio del día. La suma de los montos da el valor del portafolio, y al dividir cada monto por ese total se obtiene su peso diario. Los cálculos usan aritmética decimal. [Cálculos](portafolios/calculos.py)
4. **Consulta por API.** Dos endpoints GET entregan los resultados en JSON por portafolio y rango de fechas. Ambos incluyen los extremos del rango y ordenan los resultados del día más antiguo al más reciente. [Vistas](portafolios/views.py)

## Ejecución local

Desde la carpeta que contiene `manage.py`, crea el entorno virtual, instala las dependencias y prepara la base de datos. Comandos para PowerShell en Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install Django==5.2.19 openpyxl==3.1.5
.\.venv\Scripts\python.exe manage.py migrate
```

Para cargar los datos necesitas el archivo `datos.xlsx` entregado con la práctica. Ajusta la ruta del siguiente comando según dónde lo hayas guardado y luego inicia el servidor.

```powershell
.\.venv\Scripts\python.exe manage.py shell -c "from portafolios.etl import cargar_datos; print(cargar_datos('../Pregunta + Data/datos.xlsx'))"
.\.venv\Scripts\python.exe manage.py runserver
```

## Consultas de ejemplo

Con el servidor en ejecución, estas consultas muestran los dos primeros días del portafolio 1. Para consultar la otra cartera, cambia el identificador en la ruta.

| Consulta | Resultado |
| --- | --- |
| [Valores diarios](http://127.0.0.1:8000/api/portafolios/1/valores/?fecha_inicio=2022-02-15&fecha_fin=2022-02-16) | Valor total del portafolio por fecha, en USD con dos decimales. |
| [Pesos diarios](http://127.0.0.1:8000/api/portafolios/1/pesos/?fecha_inicio=2022-02-15&fecha_fin=2022-02-16) | Peso de cada activo por fecha, expresado como fracción con ocho decimales. Un peso de `0.25000000` equivale al 25 %. |

## Pruebas

Las pruebas crean una cartera de ejemplo y verifican cómo cambian los pesos cuando varían los precios. También comprueban que, si el valor total llega a cero, la API de valores devuelva `0.00` y la de pesos responda con HTTP 409 porque la división por cero está indefinida. Se ejecutan en una base de datos temporal.

```powershell
.\.venv\Scripts\python.exe manage.py test
```
