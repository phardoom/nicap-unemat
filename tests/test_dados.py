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
        n_ops = len(self.dados["oportunidades"])
        n_desc = len(self.dados["descartadas"])
        n_portais = len(self.dados["metadados"]["portais_monitorados"])
        nomes_fonte = {g["nome"] for g in self.dados["metadados"]["grupos_fonte"]}
        self.assertEqual(c["oportunidades"], n_ops)
        self.assertEqual(c["descartadas"], n_desc)
        self.assertEqual(c["portais_monitorados"], n_portais)
        self.assertEqual(c["grupos_fonte"], len(nomes_fonte))
        self.assertEqual(len(self.dados["metadados"]["segmentos"]), 16)
        self.assertEqual(len(self.dados["metadados"]["campus"]), 13)
        self.assertIn("Poder Judiciário e Ministério Público", nomes_fonte)
        self.assertGreaterEqual(n_ops, 35)
        self.assertGreaterEqual(n_desc, 49)
        self.assertGreaterEqual(n_portais, 177)
        a_confirmar = sum(
            1 for op in self.dados["oportunidades"] if op["status_verificacao"] == "a_confirmar"
        )
        continuo = sum(1 for op in self.dados["oportunidades"] if op.get("fluxo_continuo"))
        self.assertEqual(a_confirmar, c["oportunidades_a_confirmar"])
        self.assertEqual(continuo, c["oportunidades_fluxo_continuo"])
        self.assertGreaterEqual(continuo, 6)
        self.assertEqual(c["oportunidades_verificadas"] + c["oportunidades_a_confirmar"], n_ops)
        ids = {op["id"] for op in self.dados["oportunidades"]}
        self.assertIn("cnpq-27-2026-ct-hidro-vulnerabilidades", ids)
        self.assertIn("cnpq-22-2026-sinapir", ids)
        self.assertIn("erasmus-plus-2027-jean-monnet-ensino-superior", ids)
        self.assertIn("capes-24-2026-pci-minter-dinter", ids)
        self.assertNotIn("transferegov-56580-ms-pdi-saude-emenda", ids)
        self.assertIn("tjmt-barra-do-garcas-prestacoes-pecuniarias-01-2026", ids)
        self.assertIn("lncc-sinapad-chamada-uso-2026", ids)
        self.assertIn("aws-cloud-credit-research", ids)
        self.assertIn("nvidia-academic-grant-program", ids)
        self.assertNotIn("cnpq-34-2026-arc", ids)
        self.assertNotIn("transferegov-56526-minc-emenda-comissao", ids)
        self.assertNotIn("transferegov-56876", ids)
        self.assertNotIn("almt-emendas-ploa-2027", ids)
        self.assertNotIn("finep-cooperamais-tecnologia-ict", ids)
        self.assertNotIn("cnpq-capes-30-2026-mai-dai", ids)
        self.assertIn("serrapilheira-chamada-10-2026-ciencia", ids)
        self.assertNotIn("mma-salas-verdes-chamada-01-2026", ids)
        self.assertIn("capes-augm-edital-17-2026-chamada-02", ids)
        self.assertNotIn("transferegov-56925-minc-territorios-cultura-2026", ids)
        self.assertNotIn("transferegov-55942-mec-fnde-ies-nao-federais", ids)
        self.assertIn("leakey-foundation-research-grants-2027-spring", ids)
        self.assertIn("eurohpc-eulac4uc-2027-casos-de-uso-conjuntos", ids)
        self.assertIn("cnpq-35-2026-desinformacao-digital", ids)
        self.assertIn("capes-28-2026-brasillinois", ids)
        self.assertIn("capes-29-2026-catedra-chico-mendes", ids)
        self.assertNotIn("transferegov-57014-memp-infraestrutura-empreendedorismo", ids)
        self.assertIn("embrapii-cc-02-2026-ia-produtividade-industrial", ids)
        self.assertIn("embrapii-cc-01-2026-minerais-criticos", ids)
        self.assertNotIn("fundacao-sicredi-projetos-incentivados-2026-pronon-pronas", ids)
        self.assertIn("tjmt-rosario-oeste-prestacoes-pecuniarias-08-2026", ids)
        self.assertIn("iwt-challenge-fund-evidence-round-12", ids)
        self.assertNotIn("seciteci-credenciamento-001-2026-instituicoes-ept", ids)
        self.assertIn("capes-31-2026-move-africa-projetos", ids)
        self.assertIn("cnpq-iciste-40-2026-brasil-russia", ids)
        self.assertIn("tjmt-juvam-cuiaba-prestacoes-pecuniarias-01-2026", ids)
        self.assertNotIn("energisa-mt-cpp-001-2026", ids)
        self.assertNotIn("desafios-da-amazonia-propostas-finais", ids)
        self.assertNotIn("funarte-marc-ferrez-fotografia-xviii-2026", ids)
        self.assertNotIn("secel-gestao-compartilhada-osc-08-19-21-47-2026", ids)
        descartadas = {op["id"] for op in self.dados["descartadas"]}
        self.assertIn("cnpq-34-2026-arc", descartadas)
        self.assertIn("transferegov-56526-minc-emenda-comissao", descartadas)
        self.assertIn("almt-emendas-ploa-2027", descartadas)
        self.assertIn("finep-cooperamais-tecnologia-ict", descartadas)
        self.assertIn("cnpq-capes-30-2026-mai-dai", descartadas)
        self.assertIn("desafios-da-amazonia-propostas-finais", descartadas)
        self.assertIn("funarte-marc-ferrez-fotografia-xviii-2026", descartadas)
        self.assertIn("secel-gestao-compartilhada-osc-08-19-21-47-2026", descartadas)
        self.assertIn("secel-pulsar-cultura-circula-mt-09-15-16-2026", descartadas)
        self.assertIn("capes-programas-internacionais-e-pais-encerrados-2026-12-14", descartadas)
        self.assertIn("bndes-senai-novos-rumos-na-responsa-2026", descartadas)
        self.assertIn("energisa-mt-cpp-001-2026", descartadas)
        self.assertIn("fundo-ecos-56-2026-tremembe-ce", descartadas)
        self.assertIn("secel-acao-hip-hop-37-2026", descartadas)
        self.assertIn("secel-forum-bibliotecas-publicas-45-2026", descartadas)
        self.assertIn("secel-bolsa-cultural-mt-criativo-intercambio-05-2026", descartadas)
        self.assertIn("fundo-brasil-geral-2027-bases-democracia", descartadas)
        self.assertIn("fundo-brasil-territorios-de-direitos-2027", descartadas)
        self.assertIn("transferegov-57014-memp-infraestrutura-empreendedorismo", descartadas)
        self.assertIn("capes-30-2026-professores-cern", descartadas)
        self.assertNotIn("capes-30-2026-professores-cern", ids)
        self.assertIn("finep-subvencao-cooperativas-reciclagem-2026", descartadas)
        self.assertNotIn("finep-subvencao-cooperativas-reciclagem-2026", ids)
        self.assertIn("seciteci-credenciamento-001-2026-instituicoes-ept", descartadas)
        self.assertIn("secel-arranjos-regionais-longa-metragem-39-2026", descartadas)
        self.assertIn("secel-arranjos-regionais-obra-seriada-51-2026", descartadas)
        self.assertIn("ukri-ckaf-spring-2027", descartadas)
        self.assertIn("fundacao-sicredi-projetos-incentivados-2026-pronon-pronas", descartadas)
        self.assertIn("ciencia-pioneira-sementes-pioneiras-2", descartadas)
        self.assertIn("capes-32-2026-novacao", descartadas)
        self.assertNotIn("capes-32-2026-novacao", ids)
        self.assertIn("mma-salas-verdes-chamada-01-2026", descartadas)
        self.assertIn("transferegov-56580-ms-pdi-saude-emenda", descartadas)
        self.assertIn("transferegov-56925-minc-territorios-cultura-2026", descartadas)
        self.assertIn("transferegov-55942-mec-fnde-ies-nao-federais", descartadas)

    def test_portais_tematicos_por_bloco(self):
        blocos = {b["bloco"] for b in self.dados["metadados"]["blocos_tematicos"]}
        self.assertTrue({"t7u", "t8u", "t9u", "t10u", "t11u", "t12u", "t37u"} <= blocos)
        grupos = self.dados["metadados"]["grupos_tematicos"]
        self.assertTrue(grupos)
        for portal in self.dados["metadados"]["portais_monitorados"]:
            self.assertTrue(portal["nome"])
            self.assertTrue(portal["url"].startswith("http"))
            self.assertIn(portal["acesso"], ("carregou", "parcial", "nao_carregou"))
            self.assertTrue(portal["prioridade"])
            self.assertTrue(portal["idioma"])
            self.assertTrue(portal["bloco"])
            self.assertTrue(portal["grupo_tematico"])
            self.assertIn(portal["grupo_tematico"], grupos)
            self.assertIn(portal["lote"], range(1, 7))

    def test_rodizio_em_seis_lotes(self):
        meta = self.dados["metadados"]
        rod = meta["rodizio"]
        self.assertEqual(rod["rodadas"], ["06:00", "09:00", "12:00", "15:00", "18:00", "21:00"])
        portais = meta["portais_monitorados"]
        por_lote = {str(l): sum(1 for p in portais if p["lote"] == l) for l in range(1, 7)}
        self.assertEqual(rod["fontes_por_lote"], por_lote)
        self.assertLessEqual(max(por_lote.values()) - min(por_lote.values()), 1)
        for p in portais:
            if p["prioridade"] == "Muito alta":
                self.assertNotIn(p["lote"], (1, 5))
        nao = [p["lote"] for p in portais if p["acesso"] == "nao_carregou"]
        self.assertLessEqual(max(nao.count(l) for l in range(1, 7)), 2)

    def test_novas_fontes_t37u(self):
        meta = self.dados["metadados"]
        novos = {
            "Agregadores e observatórios de oportunidades",
            "Poder Judiciário, Ministério Público e fundos especiais",
            "Cultura, esporte, turismo e patrimônio",
            "Governo, desenvolvimento regional e políticas públicas",
            "Tecnologia, créditos computacionais e infraestrutura",
        }
        self.assertTrue(novos <= set(meta["grupos_tematicos"]))
        t37 = [p for p in meta["portais_monitorados"] if p["bloco"] == "t37u"]
        self.assertGreaterEqual(len(t37), 62)
        for p in t37:
            self.assertNotIn("utm_", p["url"])
        nomes = {g["nome"] for g in meta["grupos_fonte"]}
        self.assertIn("Poder Judiciário e Ministério Público", nomes)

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
                    if lista is self.dados["oportunidades"]:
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

    def test_ui_agrupa_portais_por_grupo_tematico(self):
        fontes = (ROOT / "js" / "fontes.js").read_text(encoding="utf-8")
        html = (ROOT / "fontes.html").read_text(encoding="utf-8")
        self.assertIn("grupos_tematicos", fontes)
        self.assertIn("grupo_tematico", fontes)
        self.assertIn("lote", fontes)
        self.assertIn("portal(is) neste grupo", fontes)
        self.assertNotIn("portal(is) neste bloco", fontes)
        self.assertIn("agrupados por grupo temático", fontes)
        self.assertIn("Poder Judiciário e Ministério Público", html)
        self.assertIn("Grupo temático", html)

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
        self.assertIn("editais/2026", por_nome["Ministério das Mulheres — editais"]["url"])
        self.assertEqual(
            por_nome["AUF — Agence universitaire de la Francophonie"]["url"],
            "https://www.auf.org/appels-a-propositions/",
        )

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
            "sobre.html",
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
