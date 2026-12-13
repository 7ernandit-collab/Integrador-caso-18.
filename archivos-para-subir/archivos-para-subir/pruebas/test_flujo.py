"""Prueba del flujo completo con los 18 correos de datos-prueba/correos-de-prueba.md.

Usa un Gmail de mentira (no se conecta a internet) y una carpeta datos/ temporal
creada AQUÍ con sus propios config.csv y precios.csv (fixtures). No lee ni copia
datos/bitacora.csv, pedidos.csv ni cola.csv del repositorio, así que el resultado
no depende de lo que el flujo en la nube haya guardado y se puede correr cuantas
veces se quiera.
"""
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TEMPORAL = Path(tempfile.mkdtemp())
(TEMPORAL / "datos").mkdir()
# Fixtures propias: los mismos precios que datos-prueba/correos-de-prueba.md.
(TEMPORAL / "datos" / "precios.csv").write_text(
    "tipo,nombre,precio\n"
    "Pagina,Color,4\nPagina,Blanco y negro,1\n"
    "Acabado,Ninguno,0\nAcabado,Engrapado,3\nAcabado,Engargolado,30\n"
    "Acabado,Enmicado,20\nAcabado,Empastado,120\n", encoding="utf-8")
(TEMPORAL / "datos" / "config.csv").write_text(
    "clave,valor\nnombre_negocio,Imprenta de prueba\nvigencia_dias,7\nprefijo_folio,C18\n"
    f"procesar_desde,{(datetime.now().astimezone() - timedelta(days=1)).isoformat()}\n", encoding="utf-8")
os.environ["CARPETA_PROYECTO"] = str(TEMPORAL)  # antes de importar datos
# Conjunto de pruebas: solo estos remitentes se atienden. «z@x.com» es el intruso
# que intenta confirmar un pedido ajeno; «boletin@otro.com» queda fuera del conjunto.
os.environ["REMITENTES_PRUEBA"] = ",".join(f"{c}@x.com" for c in "abcdefghijklmnz")

import datos  # noqa: E402
import main  # noqa: E402
from correo import Mensaje, huella  # noqa: E402


class GmailFalso:
    usuario = "imprenta@x.com"

    def __init__(self):
        self.bandeja, self.enviados, self.contador = [], [], 0
        self.fallas_operador = 0   # cuántos envíos al operador fallarán (simula SMTP caído)

    def nuevo(self, de, asunto, texto, pdfs=(), responde_a=None):
        self.contador += 1
        adjuntos = [(n, (RAIZ / "datos-prueba" / n).read_bytes(), "application/pdf") for n in pdfs]
        relacionados = [] if responde_a is None else [responde_a]
        m = Mensaje(f"<m{self.contador}@x.com>", de, asunto,
                    main.ahora() + timedelta(seconds=self.contador), texto, adjuntos, relacionados)
        self.bandeja.append(m)
        return m.id

    def mensajes_recientes(self, dias, excluir_ids, maximo):
        # Igual que Gmail.mensajes_recientes: excluir_ids son huellas, no ids reales.
        return [m for m in self.bandeja if huella(m.id) not in excluir_ids][:maximo]

    def enviar(self, para, asunto, cuerpo, adjuntos=(), responde_a=None):
        if para == "operador@x.com" and self.fallas_operador > 0:
            self.fallas_operador -= 1
            raise OSError("SMTP no disponible (simulado)")
        self.contador += 1
        id_enviado = f"<enviado{self.contador}@imprenta.local>"
        self.enviados.append({"id": id_enviado, "para": para, "asunto": asunto, "cuerpo": cuerpo,
                              "adjuntos": list(adjuntos)})
        return id_enviado


class PruebaFlujoCompleto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Estado inicial limpio: ni bitácora, ni pedidos, ni cola.
        for nombre in ("bitacora", "pedidos", "cola"):
            assert not (datos.DATOS / f"{nombre}.csv").exists()

        g = cls.gmail = GmailFalso()
        g.nuevo("Ana <a@x.com>", "P1", "Color: 1-3, 8\nBlanco y negro: 4-7, 9-12\nAcabado: Engargolado\nCopias: 2", ["tesis-12p.pdf"])
        g.nuevo("Beto <b@x.com>", "P2", "Color: todas\nCopias: 100", ["volante-1p.pdf"])
        g.nuevo("Caro <c@x.com>", "P3", "Color: 1, 15-16, 30\nAcabado: Engrapado\nCopias: 3", ["reporte-30p.pdf"])
        g.nuevo("Dani <d@x.com>", "P4", "Color: 1-5\nB/N: 6-25\nAcabado: Empastado", ["reporte-30p.pdf"])
        g.nuevo("Eli <e@x.com>", "P5", "B/N: 1-10", ["tesis-12p.pdf"])
        g.nuevo("Fer <f@x.com>", "P6", "Color: 1-2; B/N: 3-12; Acabado: enmicado; Copias: 4", ["tesis-12p.pdf"])
        g.nuevo("Gabi <g@x.com>", "P7", "Color: 1-3\nBlanco y negro: 3-12", ["tesis-12p.pdf"])
        g.nuevo("Hugo <h@x.com>", "P8", "Color: 1-3")
        g.nuevo("Iris <i@x.com>", "P9", "Color: 1", ["danado.pdf"])
        g.nuevo("Juan <j@x.com>", "P10", "Color: 1", ["no-es-pdf.pdf"])
        g.nuevo("Karla <k@x.com>", "P11", "Color: 1, 31-35", ["reporte-30p.pdf"])
        g.nuevo("Luis <l@x.com>", "P12", "Color: 1\nAcabado: laminado dorado\nCopias: dos", ["tesis-12p.pdf"])
        g.nuevo("Mona <m@x.com>", "P13", "Hola, me lo imprimen por favor", ["tesis-12p.pdf"])
        g.nuevo("Nico <n@x.com>", "P14", "Color: 1", ["tesis-12p.pdf", "volante-1p.pdf"])
        g.nuevo("Boletín <boletin@otro.com>", "Ofertas", "Correo ajeno a las pruebas", ["volante-1p.pdf"])
        main.revisar_correo(g, "operador@x.com")

        # Message-ID real de cada cotización enviada (en pedidos.csv solo queda su huella).
        cotizaciones = {e["asunto"].split()[1]: e["id"] for e in g.enviados if e["asunto"].startswith("Cotización")}
        g.nuevo("Ana <a@x.com>", "Re: Cotización C18-0001 - P1", "CONFIRMO\n\nEl jue, Imprenta escribió:\n> x")
        g.nuevo("Ana <a@x.com>", "Re: Cotización C18-0001 - P1", "confirmo de nuevo")
        g.nuevo("Beto <b@x.com>", "Re: P2", "Mejor cancelen, gracias", responde_a=cotizaciones["C18-0002"])
        g.nuevo("Caro <c@x.com>", "Re: Cotización C18-0003 - P3", "gracias!")
        g.nuevo("Intruso <z@x.com>", "Re: Cotización C18-0003 - P3", "CONFIRMO")
        g.fallas_operador = 1          # el primer aviso al operador falla
        main.revisar_correo(g, "operador@x.com")
        cls.aviso_tras_falla = datos.leer("cola")[0]["aviso"]
        main.revisar_correo(g, "operador@x.com")   # siguiente vuelta: reintenta el aviso
        main.reporte_diario(g, "operador@x.com")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMPORAL, ignore_errors=True)

    def test_rf1_cada_correo_una_vez_en_bitacora(self):
        # 18 correos de prueba + el boletín ajeno + el intruso = 20
        ids = [f["id_mensaje"] for f in datos.leer("bitacora")]
        self.assertEqual(len(ids), 20)
        self.assertEqual(len(set(ids)), 20)

    def test_rnf4_bitacora_sin_datos_personales(self):
        texto = (datos.DATOS / "bitacora.csv").read_text(encoding="utf-8")
        self.assertEqual(texto.splitlines()[0], "fecha,id_mensaje,tipo,resultado")
        self.assertNotIn("@", texto)            # ni remitentes ni Message-ID reales
        self.assertNotIn("Boletín", texto)
        for p in datos.leer("pedidos"):          # los ids de pedidos también son huellas
            self.assertNotIn("@", p["id_mensaje"] + p["id_cotizacion"])

    def test_rnf4_remitente_ajeno_ignorado_sin_respuesta(self):
        ignorados = [f for f in datos.leer("bitacora") if f["resultado"] == "Remitente fuera del conjunto de pruebas"]
        self.assertEqual(len(ignorados), 1)
        self.assertFalse([e for e in self.gmail.enviados if "otro.com" in e["para"]])

    def test_rf7_confirmacion_de_otra_cuenta_rechazada(self):
        rechazados = [f for f in datos.leer("bitacora") if f["tipo"] == "RECHAZADO"]
        self.assertEqual(len(rechazados), 1)
        estados = {p["folio"]: p["estado"] for p in datos.leer("pedidos")}
        self.assertEqual(estados["C18-0003"], "COTIZADO")
        self.assertFalse([e for e in self.gmail.enviados if e["para"].startswith("Intruso")])

    def test_rf7_aviso_al_operador_se_reintenta(self):
        self.assertEqual(self.aviso_tras_falla, "REINTENTAR")
        self.assertEqual(datos.leer("cola")[0]["aviso"], "ENVIADO")

    def test_rf3_rf5_totales_de_p1_a_p6(self):
        totales = [float(p["total"]) for p in datos.leer("pedidos")]
        self.assertEqual(totales, [108, 400, 135, 165, 18, 152])

    def test_rf3_paginas_color_y_bn(self):
        p = {x["folio"]: x for x in datos.leer("pedidos")}
        self.assertEqual((p["C18-0001"]["rangos_color"], p["C18-0001"]["rangos_bn"]), ("1-3, 8", "4-7, 9-12"))
        self.assertEqual((p["C18-0005"]["rangos_color"], p["C18-0005"]["rangos_bn"]), ("11-12", "1-10"))
        self.assertIn("26-30", p["C18-0004"]["notas"])

    def test_rf4_ocho_errores_sin_cotizar(self):
        errores = [f for f in datos.leer("bitacora") if f["tipo"] == "ERROR"]
        self.assertEqual(len(errores), 8)
        self.assertEqual(len(datos.leer("pedidos")), 6)

    def test_rf6_cotizacion_con_pdf(self):
        a_ana = [e for e in self.gmail.enviados if e["para"].startswith("Ana") and e["adjuntos"]]
        self.assertEqual(a_ana[0]["adjuntos"][0][0], "Cotizacion-C18-0001.pdf")
        self.assertIn("TOTAL: $108.00", a_ana[0]["cuerpo"])

    def test_rf7_cola_sin_duplicar_y_cancelacion(self):
        cola = datos.leer("cola")
        self.assertEqual([(c["turno"], c["folio"]) for c in cola], [("1", "C18-0001")])
        estados = {p["folio"]: p["estado"] for p in datos.leer("pedidos")}
        self.assertEqual((estados["C18-0001"], estados["C18-0002"], estados["C18-0003"]),
                         ("CONFIRMADO", "CANCELADO", "COTIZADO"))
        aviso = [e for e in self.gmail.enviados if e["asunto"].startswith("Cola de impresión")]
        self.assertEqual(len(aviso), 1)
        self.assertTrue(aviso[0]["adjuntos"][0][0].startswith("Turno-001_C18-0001"))

    def test_rf8_reporte_diario(self):
        reporte = self.gmail.enviados[-1]
        self.assertEqual(reporte["asunto"], "Imprenta: reporte diario")
        self.assertIn("Cotizaciones enviadas: 6", reporte["cuerpo"])
        self.assertIn("Turno 1 | C18-0001", reporte["cuerpo"])
        self.assertIn("Avisos al operador por reintentar: 0", reporte["cuerpo"])


if __name__ == "__main__":
    unittest.main()
