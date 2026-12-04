"""Garante que o JSON do radar é a fonte de verdade, sem números inventados."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestDadosRadar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))

    def test_contagens(self):
        c = self.dados["metadados"]["contagens"]
        self.assertEqual(len(self.dados["oportunidades"]), 30)
        self.assertEqual(len(self.dados["descartadas"]), 39)
        self.assertEqual(c["oportunidades"], 30)
        self.assertEqual(c["descartadas"], 39)
        self.assertEqual(len(self.dados["metadados"]["segmentos"]), 16)
        self.assertEqual(len(self.dados["metadados"]["campus"]), 13)
        self.assertEqual(len(self.dados["metadados"]["grupos_fonte"]), 7)
        self.assertEqual(len(self.dados["metadados"]["portais_monitorados"]), 102)
        self.assertEqual(c["portais_monitorados"], 102)
        self.assertEqual(c["oportunidades_fluxo_continuo"], 1)
        a_confirmar = sum(
            1 for op in self.dados["oportunidades"] if op["status_verificacao"] == "a_confirmar"
        )
        continuo = sum(1 for op in self.dados["oportunidades"] if op.get("fluxo_continuo"))
        self.assertEqual(a_confirmar, c["oportunidades_a_confirmar"])
        self.assertEqual(continuo, 1)
        self.assertEqual(c["oportunidades_verificadas"] + c["oportunidades_a_confirmar"], 30)
        ids = {op["id"] for op in self.dados["oportunidades"]}
        self.assertIn("cnpq-27-2026-ct-hidro-vulnerabilidades", ids)
        self.assertIn("erasmus-plus-2027-jean-monnet-ensino-superior", ids)
        self.assertIn("cnpq-34-2026-arc", ids)
        self.assertIn("transferegov-56526-minc-emenda-comissao", ids)

    def test_portais_tematicos_por_bloco(self):
        blocos = {b["bloco"] for b in self.dados["metadados"]["blocos_tematicos"]}
        self.assertEqual(blocos, {"t7u", "t8u", "t9u", "t10u", "t11u", "t12u"})
        for portal in self.dados["metadados"]["portais_monitorados"]:
            self.assertTrue(portal["nome"])
            self.assertTrue(portal["url"].startswith("http"))
            self.assertIn(portal["acesso"], ("carregou", "parcial", "nao_carregou"))
            self.assertTrue(portal["prioridade"])
            self.assertTrue(portal["idioma"])
            self.assertTrue(portal["bloco"])
            self.assertTrue(portal["grupo_tematico"])

    def test_campos_obrigatorios(self):
        for op in self.dados["oportunidades"]:
            self.assertTrue(op["id"])
            self.assertTrue(op["titulo"])
            self.assertTrue(op["link_oficial"].startswith("http"))
            self.assertIn(op["status_verificacao"], ("verificado", "a_confirmar"))
            self.assertIn("verificado_em", op)
            self.assertIn("prorrogado", op)
            self.assertIn("proponente_unemat", op)
            self.assertIn("link_edital_pdf", op)
        for op in self.dados["descartadas"]:
            self.assertTrue(op["motivo_descarte"])

    def test_credito_rodape_e_brasao(self):
        credito = "Desenvolvido por Me. Raphael Monteiro Pires - Agente Universitário"
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        self.assertIn(credito, nicap)
        self.assertTrue((ROOT / "assets" / "brasao-unemat.png").is_file())
        paginas = [
            "index.html",
            "radar.html",
            "segmentos.html",
            "campus.html",
            "fontes.html",
            "newsletter.html",
            "404.html",
        ]
        for nome in paginas:
            html = (ROOT / nome).read_text(encoding="utf-8")
            self.assertIn("data-nicap-footer", html, nome)
            self.assertIn("brasao-unemat.png", html, nome)
        inicio = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("hero-marca", inicio)
        self.assertNotIn('<img src="assets/brasao-unemat.png"', inicio)

    def test_config_sem_segredo(self):
        texto = (ROOT / "js" / "config.js").read_text(encoding="utf-8")
        self.assertIn("t.me/NicapUnemat_bot", texto)
        self.assertNotIn("hstgr.cloud", texto)
        self.assertNotIn("LISTMONK_SUBSCRIBE", texto)
        self.assertNotIn("buttondown", texto.lower())
        self.assertNotIn("BUTTONDOWN", texto)
        self.assertNotIn("sk-", texto)
        self.assertNotIn("api_key", texto.lower())
        self.assertNotIn("smtp", texto.lower())
        self.assertNotIn("password", texto.lower())


if __name__ == "__main__":
    unittest.main()
