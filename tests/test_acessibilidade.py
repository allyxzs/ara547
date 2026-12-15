import json
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from acessibilidade.core import (analisar_par, auditar_html, contraste,
                                 corrigir, demo, grafico_svg, legibilidade,
                                 luminancia, parse_cor, simular)
from acessibilidade.server import Manipulador
from acessibilidade.cli import main


class TestContraste(unittest.TestCase):
    def test_preto_branco_e_21(self):
        self.assertAlmostEqual(contraste("#000000", "#ffffff"), 21.0, places=2)

    def test_mesma_cor_e_1(self):
        self.assertAlmostEqual(contraste("#336699", "#336699"), 1.0, places=6)

    def test_cinza_limite_aa(self):
        # #767676 sobre branco é o cinza clássico que mal passa no AA.
        r = analisar_par("#767676", "#ffffff")
        self.assertTrue(4.5 <= r["razao"] <= 4.6)
        self.assertTrue(r["aa_normal"])
        self.assertFalse(r["aaa_normal"])

    def test_parse_formatos(self):
        self.assertEqual(parse_cor("#fff"), (255, 255, 255))
        self.assertEqual(parse_cor("rgb(29, 111, 184)"), (29, 111, 184))
        self.assertEqual(parse_cor("white"), (255, 255, 255))
        with self.assertRaises(ValueError):
            parse_cor("azul-bebê")

    def test_luminancia_extremos(self):
        self.assertEqual(luminancia((0, 0, 0)), 0.0)
        self.assertAlmostEqual(luminancia((255, 255, 255)), 1.0, places=6)

    def test_correcao_atinge_meta(self):
        c = corrigir("#9aa0a6", "#ffffff", 4.5)
        self.assertGreaterEqual(contraste(c["cor"], "#ffffff"), 4.5)
        self.assertEqual(c["ajuste"], "escurecer")

    def test_correcao_clareia_no_escuro(self):
        c = corrigir("#555555", "#000000", 4.5)
        self.assertGreaterEqual(contraste(c["cor"], "#000000"), 4.5)
        self.assertEqual(c["ajuste"], "clarear")

    def test_correcao_sem_ajuste(self):
        c = corrigir("#000000", "#ffffff")
        self.assertTrue(c["ajuste"].startswith("nenhum"))

    def test_simulacao_acromatopsia_e_cinza(self):
        cor = simular("#ff0000", "acromatopsia")
        r, g, b = parse_cor(cor)
        self.assertEqual(r, g)
        self.assertEqual(g, b)


class TestAuditoria(unittest.TestCase):
    def test_pagina_demo_acha_problemas(self):
        a = auditar_html(demo()["auditoria"] and __import__(
            "acessibilidade.core", fromlist=["PAGINA_DEMO"]).PAGINA_DEMO)
        regras = {x["regra"] for x in a["achados"]}
        for esperada in ("html-lang", "titulo", "img-alt", "ordem-titulos",
                         "link-vago", "rotulo", "botao-vazio",
                         "contraste-inline", "tabindex", "viewport"):
            self.assertIn(esperada, regras)
        self.assertLess(a["nota"], 60)
        self.assertEqual(a["resumo"]["imagens_sem_alt"], 1)
        self.assertEqual(a["resumo"]["campos_sem_rotulo"], ["email"])

    def test_pagina_acessivel_nota_100(self):
        html = (Path(__file__).parent.parent / "exemplo"
                / "pagina-acessivel.html").read_text(encoding="utf-8")
        a = auditar_html(html)
        self.assertEqual(a["achados"], [])
        self.assertEqual(a["nota"], 100)

    def test_legibilidade(self):
        facil = legibilidade("O gato dorme. O cão corre. A casa é azul.")
        self.assertGreater(facil["indice"], 75)
        self.assertEqual(legibilidade("")["indice"], None)


class TestDemoGraficoServidor(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(demo(), demo())
        self.assertEqual(len(demo()["pares"]), 6)

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("4.5:1", grafico_svg())

    def test_cli_demo_e_contraste(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["contraste", "#000", "#fff"]), 0)
        self.assertEqual(main(["contraste", "x", "#fff"]), 2)

    def test_servidor(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(
                    f"http://127.0.0.1:{porta}/api/health") as r:
                self.assertTrue(json.load(r)["ok"])
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                self.assertIn("lupa", r.read().decode("utf-8").lower())
            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/contraste",
                data=json.dumps({"frente": "#000000",
                                 "fundo": "#ffffff"}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(pedido) as r:
                self.assertAlmostEqual(json.load(r)["razao"], 21.0, places=1)
            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/auditar",
                data=json.dumps({"html": "<html><body><h1>Oi</h1>"}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(pedido) as r:
                self.assertLess(json.load(r)["nota"], 100)
        finally:
            servidor.shutdown()


if __name__ == "__main__":
    unittest.main()
