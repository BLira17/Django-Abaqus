from django.test import TestCase
from django.urls import reverse

from .models import Activo, Portafolio, Posicion, Precio


class ApiPortafolioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.portafolio = Portafolio.objects.create(
            nombre="Cartera", fecha_inicio="2022-02-15", valor_inicial=100
        )
        for nombre, precio_final in [("Europa", 30), ("UK", 10)]:
            activo = Activo.objects.create(nombre=nombre)
            Posicion.objects.create(portafolio=cls.portafolio, activo=activo, peso_inicial="0.5")
            Precio.objects.create(activo=activo, fecha="2022-02-15", valor=10)
            Precio.objects.create(activo=activo, fecha="2022-02-16", valor=precio_final)

    def consultar(self, serie, inicio, fin):
        url = reverse(f"{serie}-portafolio", args=[self.portafolio.pk])
        return self.client.get(url, {"fecha_inicio": inicio, "fecha_fin": fin})

    def test_pesos_del_rango_se_calculan_con_las_unidades_iniciales(self):
        respuesta = self.consultar("pesos", "2022-02-15", "2022-02-16")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {
            "portafolio_id": self.portafolio.pk,
            "pesos": [
                {"fecha": "2022-02-15", "pesos": {"Europa": "0.50000000", "UK": "0.50000000"}},
                {"fecha": "2022-02-16", "pesos": {"Europa": "0.75000000", "UK": "0.25000000"}},
            ],
        })
        dia = self.consultar("pesos", "2022-02-16", "2022-02-16")
        self.assertEqual(dia.json()["pesos"], respuesta.json()["pesos"][1:])

    def test_total_cero_admite_valor_pero_impide_calcular_pesos(self):
        Precio.objects.filter(fecha="2022-02-16").update(valor=0)
        respuesta = self.consultar("pesos", "2022-02-16", "2022-02-16")
        self.assertEqual(respuesta.status_code, 409)
        valores = self.consultar("valores", "2022-02-16", "2022-02-16")
        self.assertEqual(valores.json()["valores"], [{"fecha": "2022-02-16", "valor_portafolio": "0.00"}])
