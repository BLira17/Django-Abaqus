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