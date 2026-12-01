from django.db import models

class Activo(models.Model):
    nombre = models.CharField(max_length=120, unique=True) #EEUU, Europa, UK, etc

    def __str__(self):
        return self.nombre

class Portafolio(models.Model):
    nombre = models.CharField(max_length=50, unique=True) #ej portafolio1, portafolio2
    fecha_inicio = models.DateField() 
    valor_inicial = models.DecimalField(max_digits=18, decimal_places=2) # ej, 1.000.000.000 (USD)

    def __str__(self):
        return self.nombre


# Guarda el peso inicial de un activo dentro de un portafolio
class Posicion(models.Model):

    # Al borrar un portafolio, también se borran sus posiciones
    portafolio = models.ForeignKey(
        Portafolio, on_delete=models.CASCADE, related_name="posiciones"
    )

    # Si alguna posición usa el activo, Django impide borrarlo
    activo = models.ForeignKey(Activo, on_delete=models.PROTECT)
    peso_inicial = models.DecimalField(max_digits=9, decimal_places=8)

    # Un activo puede aparecer en varios portafolios, pero solo una vez en cada uno
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["portafolio", "activo"],
                name="posicion_unica_por_portafolio_y_activo",
            ),
        ]

# Guarda el precio de un activo en una fecha. Todos los portafolios usan ese precio
class Precio(models.Model):
    activo = models.ForeignKey(
        Activo, on_delete=models.PROTECT, related_name="precios"
    )
    fecha = models.DateField()
    valor = models.DecimalField(max_digits=16, decimal_places=8)

    class Meta:
        # Cada activo puede tener un solo precio por día.
        constraints = [
            models.UniqueConstraint(
                fields=["activo", "fecha"],
                name="precio_unico_por_activo_y_fecha",
            ),
        ]