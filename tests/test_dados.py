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
        self.assertEqual(len(self.dados["descartadas"]), 41)
        self.assertEqual(c["oportunidades"], 30)
        self.assertEqual(c["descartadas"], 41)
        self.assertEqual(len(self.dados["metadados"]["segmentos"]), 16)
        self.assertEqual(len(self.dados["metadados"]["campus"]), 13)
        self.assertEqual(len(self.dados["metadados"]["grupos_fonte"]), 7)
        n_portais = len(self.dados["metadados"]["portais_monitorados"])
        self.assertEqual(n_portais, 115)
        self.assertEqual(c["portais_monitorados"], n_portais)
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
        self.assertIn("capes-24-2026-pci-minter-dinter", ids)
        self.assertIn("transferegov-56580-ms-pdi-saude-emenda", ids)
        self.assertNotIn("cnpq-34-2026-arc", ids)
        self.assertNotIn("transferegov-56526-minc-emenda-comissao", ids)
        self.assertNotIn("transferegov-56876", ids)
        descartadas = {op["id"] for op in self.dados["descartadas"]}
        self.assertIn("cnpq-34-2026-arc", descartadas)
        self.assertIn("transferegov-56526-minc-emenda-comissao", descartadas)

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

    def test_grupos_fonte_obrigatorio(self):
        nomes = {g["nome"] for g in self.dados["metadados"]["grupos_fonte"]}
        for lista in (self.dados["oportunidades"], self.dados["descartadas"]):
            for op in lista:
                with self.subTest(op=op["id"]):
                    self.assertIn("grupos_fonte", op)
                    self.assertIsInstance(op["grupos_fonte"], list)
                    self.assertTrue(op["grupos_fonte"])
                    self.assertEqual(op["grupos_fonte"][0], op["grupo_fonte"])
                    for nome in op["grupos_fonte"]:
                        self.assertIn(nome, nomes)
                    self.assertIn("orgao_vinculado", op)
                    self.assertIsInstance(op["orgao_vinculado"], list)
                    self.assertTrue(op["orgao_vinculado"])
                    for ov in op["orgao_vinculado"]:
                        self.assertTrue(ov.get("nome"))
                        self.assertIn(ov.get("grupo"), nomes)

    def test_governo_federal_maior_que_zero(self):
        n = sum(
            1
            for op in self.dados["oportunidades"]
            if "Governo Federal" in op["grupos_fonte"]
        )
        self.assertGreater(n, 0)
        self.assertEqual(n, 18)

    def test_item_dois_grupos_conta_nos_dois(self):
        op = next(o for o in self.dados["oportunidades"] if o["id"] == "capes-24-2026-pci-minter-dinter")
        self.assertEqual(op["grupo_fonte"], "Agências de fomento")
        self.assertEqual(op["grupos_fonte"], ["Agências de fomento", "Governo Federal"])
        por_grupo = {g["nome"]: 0 for g in self.dados["metadados"]["grupos_fonte"]}
        for item in self.dados["oportunidades"]:
            for nome in item["grupos_fonte"]:
                por_grupo[nome] += 1
        self.assertGreater(por_grupo["Agências de fomento"], 0)
        self.assertGreater(por_grupo["Governo Federal"], 0)
        self.assertIn(op["id"], [
            o["id"] for o in self.dados["oportunidades"] if "Agências de fomento" in o["grupos_fonte"]
        ])
        self.assertIn(op["id"], [
            o["id"] for o in self.dados["oportunidades"] if "Governo Federal" in o["grupos_fonte"]
        ])

    def test_ui_conta_com_grupos_fonte(self):
        fontes = (ROOT / "js" / "fontes.js").read_text(encoding="utf-8")
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        self.assertNotIn("op.grupo_fonte === g.nome", fontes)
        self.assertIn("pertenceAoGrupo", fontes)
        self.assertIn("orgao_vinculado", fontes)
        self.assertIn("gruposFonte", nicap)
        self.assertIn("pertenceAoGrupo", nicap)
        self.assertNotIn("op.grupo_fonte !== filtros.grupo", nicap)

    def test_portais_corrigidos_do_delta(self):
        por_nome = {p["nome"]: p for p in self.dados["metadados"]["portais_monitorados"]}
        self.assertEqual(por_nome["SIGFAPEMAT"]["url"], "https://sigfap.fapemat.mt.gov.br/")
        self.assertEqual(por_nome["SECITECI"]["url"], "https://www.secitec.mt.gov.br/editais")
        self.assertEqual(por_nome["SES"]["url"], "https://saude.mt.gov.br/")
        self.assertIn("chamamentos-publicos/2026", por_nome["Ministério da Saúde — chamamentos públicos"]["url"])
        self.assertIn("sigfap.fapemat.mt.gov.br", por_nome["SIGFAPEMAT"]["url"])
        self.assertTrue(por_nome["MEC"]["url"].startswith("https://www.gov.br/mec"))
        self.assertTrue(por_nome["MCTI"]["url"].startswith("https://www.gov.br/mcti"))
        self.assertIn("Ministério da Cultura", por_nome)
        self.assertIn("SEDUC", por_nome)
        self.assertIn("SEDEC", por_nome)
        self.assertIn("SETASC", por_nome)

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
