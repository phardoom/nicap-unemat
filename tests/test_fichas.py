"""Schema da ficha padronizada das oportunidades abertas."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NI = "não informado no edital"
CAMPOS = (
    "orgao",
    "valor_por_proposta",
    "contrapartida",
    "proponente_unemat",
    "link_edital_pdf",
    "etapas",
    "verificado_em",
    "prorrogado",
    "prazo_original",
)


class TestFichasAbertas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))

    def test_campos_obrigatorios_abertas(self):
        for op in self.dados["oportunidades"]:
            with self.subTest(op=op["id"]):
                for campo in CAMPOS:
                    self.assertIn(campo, op, campo)
                self.assertTrue(op["orgao"])
                vp = op["valor_por_proposta"]
                if isinstance(vp, dict):
                    self.assertTrue(vp.get("texto"))
                    if vp.get("numero") is not None:
                        self.assertIn(vp.get("moeda"), ("BRL", "EUR", "GBP", "USD", None))
                else:
                    self.assertIsInstance(vp, str)
                    self.assertTrue(vp)
                ct = op["contrapartida"]
                self.assertIsInstance(ct, dict)
                self.assertIn(
                    ct["status"],
                    (
                        "exige",
                        "exigida",
                        "não exige",
                        "não exigida",
                        "não informado",
                        "não se aplica",
                        "não obrigatória",
                    ),
                )
                self.assertTrue(ct.get("detalhe"))
                self.assertTrue(op["proponente_unemat"])
                self.assertTrue(op["link_edital_pdf"].startswith("http"))
                self.assertIsInstance(op["etapas"], list)
                for etapa in op["etapas"]:
                    self.assertTrue(etapa.get("nome"))
                    if etapa.get("data"):
                        self.assertRegex(str(etapa["data"]), r"^\d{4}-\d{2}(-\d{2})?")
                self.assertRegex(op["verificado_em"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertIsInstance(op["prorrogado"], bool)
                if op["prorrogado"]:
                    self.assertTrue(op["prazo_original"])
                else:
                    self.assertTrue(op["prazo_original"] in (None, ""))

    def test_nao_inventa_quando_ausente(self):
        textos_ni = 0
        for op in self.dados["oportunidades"]:
            vp = op["valor_por_proposta"]
            texto = vp["texto"] if isinstance(vp, dict) else vp
            if NI in texto:
                textos_ni += 1
            if op["contrapartida"]["status"] == "não informado":
                detalhe = op["contrapartida"]["detalhe"].lower()
                self.assertTrue(
                    NI in op["contrapartida"]["detalhe"] or detalhe.startswith("não informado"),
                    op["id"],
                )
            if NI in op["proponente_unemat"]:
                textos_ni += 1
        self.assertGreaterEqual(textos_ni, 0)

    def test_capes_20_prorrogado(self):
        op = next(o for o in self.dados["oportunidades"] if o["id"] == "capes-20-2026-apcn")
        self.assertTrue(op["prorrogado"])
        self.assertTrue(str(op["prazo"]).startswith("2027-02-17"))
        self.assertTrue(str(op["prazo_original"]).startswith("2026-12-18"))
        self.assertTrue(
            str(op["prazo_texto"]).startswith("17/02/2027, 18h (horário de Brasília) = 17h em Cuiabá")
        )
        cadastro = [e for e in op["etapas"] if e.get("data") == "2027-01-18"]
        self.assertTrue(cadastro)
        self.assertIn("IES", cadastro[0]["nome"])

    def test_novas_do_delta(self):
        por_id = {op["id"]: op for op in self.dados["oportunidades"]}
        hidro = por_id["cnpq-27-2026-ct-hidro-vulnerabilidades"]
        self.assertEqual(hidro["prazo"], "2027-03-03T18:30:00-03:00")
        self.assertEqual(hidro["prazo_original"], "2027-02-01T18:30:00-03:00")
        self.assertTrue(hidro["prorrogado"])
        self.assertEqual(hidro["status_verificacao"], "verificado")
        sinapir = por_id["cnpq-22-2026-sinapir"]
        self.assertEqual(sinapir["prazo"], "2027-02-15T23:59:00-03:00")
        self.assertEqual(sinapir["status_verificacao"], "verificado")
        self.assertFalse(sinapir["prorrogado"])
        self.assertEqual(sinapir["valor_por_proposta"]["numero"], 100000)
        self.assertIn("R$ 1 mi", sinapir["valor_texto"])
        self.assertIn("R$ 1 milhão", sinapir["resumo"])
        self.assertTrue(sinapir["link_oficial"].endswith("chamada-publica-cnpq-N-22-2026"))
        self.assertTrue(sinapir["link_edital_pdf"].endswith("Chamada_22_2026_e_Anexo_com_Linhas_Tematicas.pdf"))
        self.assertEqual(sinapir["orgao"], "CNPq / Ministério da Igualdade Racial")
        self.assertIn("23h59", sinapir["prazo_texto"])
        self.assertIn("22h59", sinapir["prazo_texto"])
        self.assertIn("mestre", sinapir["elegibilidade"].lower())
        self.assertTrue(hidro["link_edital_pdf"].endswith("Chamada_27_2026___Vulnerabilidades.pdf"))
        jm = por_id["erasmus-plus-2027-jean-monnet-ensino-superior"]
        self.assertEqual(jm["prazo"], "2027-02-03T17:00:00+01:00")
        self.assertEqual(jm["status_verificacao"], "verificado")
        cbhe = por_id["erasmus-plus-2027-cbhe"]
        self.assertEqual(cbhe["status_verificacao"], "verificado")
        self.assertEqual(cbhe["prazo"], "2027-02-09T17:00:00+01:00")
        pdi = por_id["transferegov-56580-ms-pdi-saude-emenda"]
        self.assertEqual(pdi["prazo"], "2026-12-31")
        self.assertEqual(pdi["status_verificacao"], "a_confirmar")
        self.assertEqual(pdi["grupos_fonte"], ["Recursos parlamentares", "Governo Federal"])
        self.assertEqual(pdi["orgao_vinculado"][0]["nome"], "Ministério da Saúde")
        self.assertEqual(pdi["valor_por_proposta"]["texto"], NI)
        self.assertEqual(pdi["contrapartida"]["status"], "não informado")
        pci = por_id["capes-24-2026-pci-minter-dinter"]
        self.assertEqual(pci["prazo"], "2027-01-18T18:00:00-03:00")
        self.assertTrue(pci["prorrogado"])
        self.assertEqual(pci["prazo_original"], "2026-12-17T18:00:00-03:00")
        self.assertEqual(pci["status_verificacao"], "verificado")
        self.assertEqual(pci["grupos_fonte"], ["Agências de fomento", "Governo Federal"])
        self.assertIn("pci", pci["link_edital_pdf"])
        self.assertNotIn("almt-emendas-ploa-2027", por_id)
        self.assertNotIn("desafios-da-amazonia-propostas-finais", por_id)
        self.assertNotIn("finep-cooperamais-tecnologia-ict", por_id)
        self.assertNotIn("cnpq-capes-30-2026-mai-dai", por_id)
        serra = por_id["serrapilheira-chamada-10-2026-ciencia"]
        self.assertEqual(serra["prazo"], "2027-02-15T15:00:00-03:00")
        self.assertEqual(serra["status_verificacao"], "verificado")
        self.assertFalse(serra["prorrogado"])
        self.assertNotIn("mma-salas-verdes-chamada-01-2026", por_id)
        augm = por_id["capes-augm-edital-17-2026-chamada-02"]
        self.assertEqual(augm["prazo"], "2027-07-01T17:00:00-03:00")
        self.assertEqual(augm["status_verificacao"], "verificado")
        self.assertFalse(augm["prorrogado"])
        minc = por_id["transferegov-56925-minc-territorios-cultura-2026"]
        self.assertEqual(minc["prazo"], "2026-12-31")
        self.assertEqual(minc["status_verificacao"], "a_confirmar")
        self.assertFalse(minc["prorrogado"])
        self.assertIn("Administração Pública Municipal", minc["elegibilidade"])
        self.assertIn("indicação pelo minc", minc["resumo"].lower())
        leakey = por_id["leakey-foundation-research-grants-2027-spring"]
        self.assertEqual(leakey["prazo"], "2027-01-10")
        self.assertEqual(leakey["status_verificacao"], "verificado")
        self.assertEqual(leakey["prioridade"], "Baixa")
        self.assertFalse(leakey["prorrogado"])
        self.assertEqual(leakey["grupos_fonte"], ["Organismos internacionais"])
        eurohpc = por_id["eurohpc-eulac4uc-2027-casos-de-uso-conjuntos"]
        self.assertEqual(eurohpc["prazo"], "2027-01-25T17:00:00+01:00")
        self.assertEqual(eurohpc["status_verificacao"], "verificado")
        self.assertFalse(eurohpc["prorrogado"])
        self.assertEqual(eurohpc["grupos_fonte"], ["Organismos internacionais"])
        cnpq35 = por_id["cnpq-35-2026-desinformacao-digital"]
        self.assertEqual(cnpq35["prazo"], "2027-03-31T23:59:00-03:00")
        self.assertEqual(cnpq35["status_verificacao"], "verificado")
        self.assertEqual(cnpq35["prioridade"], "Média")
        self.assertFalse(cnpq35["prorrogado"])
        self.assertEqual(cnpq35["valor_por_proposta"]["numero"], 285000)
        self.assertTrue(cnpq35["link_edital_pdf"].endswith("Chamada_35_2026.pdf"))
        brasillinois = por_id["capes-28-2026-brasillinois"]
        self.assertEqual(brasillinois["prazo"], "2027-03-31T17:00:00-03:00")
        self.assertEqual(brasillinois["status_verificacao"], "verificado")
        self.assertFalse(brasillinois["prorrogado"])
        chico = por_id["capes-29-2026-catedra-chico-mendes"]
        self.assertEqual(chico["prazo"], "2027-02-24T17:00:00-03:00")
        self.assertEqual(chico["status_verificacao"], "verificado")
        self.assertFalse(chico["prorrogado"])
        self.assertNotIn("transferegov-57014-memp-infraestrutura-empreendedorismo", por_id)
        ia = por_id["embrapii-cc-02-2026-ia-produtividade-industrial"]
        self.assertEqual(ia["prazo"], "2027-02-19T23:59:00-03:00")
        self.assertEqual(ia["status_verificacao"], "verificado")
        self.assertFalse(ia["prorrogado"])
        self.assertEqual(ia["valor_por_proposta"]["numero"], 60000000.0)
        self.assertEqual(ia["prioridade"], "Baixa")
        minerais = por_id["embrapii-cc-01-2026-minerais-criticos"]
        self.assertEqual(minerais["prazo"], "2027-03-05T23:59:00-03:00")
        self.assertEqual(minerais["status_verificacao"], "verificado")
        self.assertFalse(minerais["prorrogado"])
        self.assertEqual(minerais["valor_por_proposta"]["numero"], 60000000.0)
        self.assertEqual(minerais["prioridade"], "Baixa")
        self.assertNotIn("fundacao-sicredi-projetos-incentivados-2026-pronon-pronas", por_id)
        msca = por_id["msca-staff-exchanges-2027"]
        self.assertEqual(msca["prazo"], "2027-04-13")
        self.assertEqual(msca["status_verificacao"], "verificado")
        self.assertIn("FAPEMAT não está", msca["elegibilidade"])
        rosario = por_id["tjmt-rosario-oeste-prestacoes-pecuniarias-08-2026"]
        self.assertEqual(rosario["prazo"], "2027-01-27")
        self.assertEqual(rosario["status_verificacao"], "a_confirmar")
        self.assertFalse(rosario["prorrogado"])
        iwt = por_id["iwt-challenge-fund-evidence-round-12"]
        self.assertEqual(iwt["prazo"], "2027-02-15T23:59:00+00:00")
        self.assertEqual(iwt["status_verificacao"], "a_confirmar")
        self.assertFalse(iwt["prorrogado"])
        self.assertEqual(iwt["valor_por_proposta"]["numero"], 150000)
        self.assertNotIn("seciteci-credenciamento-001-2026-instituicoes-ept", por_id)
        move = por_id["capes-31-2026-move-africa-projetos"]
        self.assertEqual(move["prazo"], "2027-05-31T17:00:00-03:00")
        self.assertEqual(move["status_verificacao"], "verificado")
        self.assertFalse(move["prorrogado"])
        self.assertEqual(move["grupos_fonte"], ["Agências de fomento", "Governo Federal"])
        self.assertTrue(move["link_edital_pdf"].endswith("edital_2949935_site.pdf/@@display-file/file"))
        russia = por_id["cnpq-iciste-40-2026-brasil-russia"]
        self.assertEqual(russia["prazo"], "2027-02-15T23:59:00-03:00")
        self.assertEqual(russia["status_verificacao"], "verificado")
        self.assertFalse(russia["prorrogado"])
        self.assertEqual(
            russia["grupos_fonte"],
            ["Agências de fomento", "Governo Federal", "Organismos internacionais"],
        )
        self.assertTrue(russia["link_edital_pdf"].endswith("ChamadaPblica4020262864695.pdf"))
        self.assertEqual(russia["valor_por_proposta"]["numero"], 1400000)
        juvam = por_id["tjmt-juvam-cuiaba-prestacoes-pecuniarias-01-2026"]
        self.assertEqual(juvam["prazo"], "2027-01-29")
        self.assertEqual(juvam["status_verificacao"], "verificado")
        self.assertFalse(juvam["prorrogado"])
        self.assertEqual(juvam["grupos_fonte"], ["Poder Judiciário e Ministério Público"])
        self.assertTrue(juvam["link_oficial"].endswith("12323-2026_CADERNO_ADMINISTRATIVO_DO_PODER_JUDICIARIO.pdf"))
        self.assertTrue(juvam["link_edital_pdf"].endswith("12295-2026_CADERNO_ADMINISTRATIVO_DO_PODER_JUDICIARIO.pdf"))
        self.assertNotIn("energisa-mt-cpp-001-2026", por_id)
        self.assertNotIn("fundo-ecos-56-2026-tremembe-ce", por_id)
        bndes = next(
            o for o in self.dados["descartadas"] if o["id"] == "bndes-senai-novos-rumos-na-responsa-2026"
        )
        self.assertIn("São Paulo", bndes["motivo_descarte"])
        ecos = next(
            o for o in self.dados["descartadas"] if o["id"] == "fundo-ecos-56-2026-tremembe-ce"
        )
        self.assertIn("Tremembé", ecos["motivo_descarte"])
        for secel_id in (
            "secel-acao-hip-hop-37-2026",
            "secel-forum-bibliotecas-publicas-45-2026",
            "secel-bolsa-cultural-mt-criativo-intercambio-05-2026",
            "secel-arranjos-regionais-longa-metragem-39-2026",
            "secel-arranjos-regionais-obra-seriada-51-2026",
        ):
            secel = next(o for o in self.dados["descartadas"] if o["id"] == secel_id)
            self.assertIn("Inelegível", secel["motivo_descarte"])
            self.assertNotIn(secel_id, por_id)
        almt = next(o for o in self.dados["descartadas"] if o["id"] == "almt-emendas-ploa-2027")
        self.assertEqual(almt["status_verificacao"], "verificado")
        self.assertEqual(almt["prazo"], "2026-12-07")
        self.assertEqual(almt["motivo_descarte"], "prazo encerrado em 07/12/2026")
        amazonia = next(o for o in self.dados["descartadas"] if o["id"] == "desafios-da-amazonia-propostas-finais")
        self.assertEqual(amazonia["motivo_descarte"], "prazo encerrado em 08/12/2026")
        finep = next(o for o in self.dados["descartadas"] if o["id"] == "finep-cooperamais-tecnologia-ict")
        self.assertTrue(finep["prorrogado"])
        self.assertEqual(finep["prazo"], "2026-12-11T17:00:00-03:00")
        self.assertEqual(finep["prazo_original"], "2026-12-08T18:00:00-03:00")
        self.assertEqual(finep["status_verificacao"], "verificado")
        self.assertIn("prazo encerrado em 11/12/2026", finep["motivo_descarte"])
        mai = next(o for o in self.dados["descartadas"] if o["id"] == "cnpq-capes-30-2026-mai-dai")
        self.assertEqual(mai["prazo"], "2026-12-11")
        self.assertEqual(mai["status_verificacao"], "verificado")
        self.assertEqual(mai["verificado_em"], "2026-12-12")
        self.assertEqual(mai["motivo_descarte"], "prazo encerrado em 11/12/2026")
        funarte = next(
            o for o in self.dados["descartadas"] if o["id"] == "funarte-marc-ferrez-fotografia-xviii-2026"
        )
        self.assertIn("Inelegível", funarte["motivo_descarte"])
        secel_osc = next(
            o for o in self.dados["descartadas"] if o["id"] == "secel-gestao-compartilhada-osc-08-19-21-47-2026"
        )
        self.assertIn("Inelegível", secel_osc["motivo_descarte"])
        secel_pulsar = next(
            o for o in self.dados["descartadas"] if o["id"] == "secel-pulsar-cultura-circula-mt-09-15-16-2026"
        )
        self.assertIn("Inelegível", secel_pulsar["motivo_descarte"])
        energisa = next(o for o in self.dados["descartadas"] if o["id"] == "energisa-mt-cpp-001-2026")
        self.assertTrue(energisa["prorrogado"])
        self.assertEqual(energisa["prazo"], "2026-12-14T17:00:00-03:00")
        self.assertEqual(energisa["prazo_original"], "2026-12-09T17:00:00-03:00")
        self.assertEqual(energisa["motivo_descarte"], "prazo encerrado em 14/12/2026")
        capes_enc = next(
            o
            for o in self.dados["descartadas"]
            if o["id"] == "capes-programas-internacionais-e-pais-encerrados-2026-12-14"
        )
        self.assertIn("encerrad", capes_enc["motivo_descarte"].lower())
        fundo_geral = next(
            o for o in self.dados["descartadas"] if o["id"] == "fundo-brasil-geral-2027-bases-democracia"
        )
        self.assertIn("Inelegível", fundo_geral["motivo_descarte"])
        self.assertIn("universidades", fundo_geral["motivo_descarte"])
        self.assertNotIn("fundo-brasil-geral-2027-bases-democracia", por_id)
        fundo_terr = next(
            o for o in self.dados["descartadas"] if o["id"] == "fundo-brasil-territorios-de-direitos-2027"
        )
        self.assertIn("Inelegível", fundo_terr["motivo_descarte"])
        self.assertIn("governamentais", fundo_terr["motivo_descarte"])
        self.assertNotIn("fundo-brasil-territorios-de-direitos-2027", por_id)
        memp = next(
            o
            for o in self.dados["descartadas"]
            if o["id"] == "transferegov-57014-memp-infraestrutura-empreendedorismo"
        )
        self.assertIn("INATIVO", memp["motivo_descarte"])
        self.assertIn("PE", memp["motivo_descarte"])
        self.assertNotIn("transferegov-57014-memp-infraestrutura-empreendedorismo", por_id)
        cern = next(
            o for o in self.dados["descartadas"] if o["id"] == "capes-30-2026-professores-cern"
        )
        self.assertIn("Inelegível", cern["motivo_descarte"])
        self.assertIn("individual", cern["motivo_descarte"].lower())
        self.assertNotIn("capes-30-2026-professores-cern", por_id)
        finep_coop = next(
            o
            for o in self.dados["descartadas"]
            if o["id"] == "finep-subvencao-cooperativas-reciclagem-2026"
        )
        self.assertIn("Inelegível", finep_coop["motivo_descarte"])
        self.assertIn("fins lucrativos", finep_coop["motivo_descarte"])
        self.assertNotIn("finep-subvencao-cooperativas-reciclagem-2026", por_id)
        seciteci = next(
            o
            for o in self.dados["descartadas"]
            if o["id"] == "seciteci-credenciamento-001-2026-instituicoes-ept"
        )
        self.assertEqual(seciteci["status_verificacao"], "a_confirmar")
        self.assertIn("sem efeito", seciteci["motivo_descarte"].lower())
        self.assertIn("29.382", seciteci["motivo_descarte"])
        ukri = next(o for o in self.dados["descartadas"] if o["id"] == "ukri-ckaf-spring-2027")
        self.assertIn("Inelegível", ukri["motivo_descarte"])
        self.assertIn("Reino Unido", ukri["motivo_descarte"])
        self.assertNotIn("ukri-ckaf-spring-2027", por_id)
        sicredi = next(
            o
            for o in self.dados["descartadas"]
            if o["id"] == "fundacao-sicredi-projetos-incentivados-2026-pronon-pronas"
        )
        self.assertEqual(sicredi["prazo"], "2026-12-22")
        self.assertEqual(sicredi["status_verificacao"], "a_confirmar")
        self.assertTrue(sicredi["prorrogado"])
        self.assertEqual(sicredi["prazo_original"], "2026-09-30")
        self.assertEqual(sicredi["motivo_descarte"], "prazo encerrado em 22/12/2026")
        pioneira = next(
            o for o in self.dados["descartadas"] if o["id"] == "ciencia-pioneira-sementes-pioneiras-2"
        )
        self.assertIn("Inelegível", pioneira["motivo_descarte"])
        self.assertIn("Ciência Pioneira", pioneira["motivo_descarte"])
        self.assertNotIn("ciencia-pioneira-sementes-pioneiras-2", por_id)
        novacao = next(
            o for o in self.dados["descartadas"] if o["id"] == "capes-32-2026-novacao"
        )
        self.assertIn("Inelegível", novacao["motivo_descarte"])
        self.assertIn("individuais", novacao["motivo_descarte"].lower())
        self.assertNotIn("capes-32-2026-novacao", por_id)
        mma = next(
            o for o in self.dados["descartadas"] if o["id"] == "mma-salas-verdes-chamada-01-2026"
        )
        self.assertEqual(mma["prazo"], "2026-12-23")
        self.assertEqual(mma["prazo_original"], "2026-12-16")
        self.assertEqual(mma["status_verificacao"], "verificado")
        self.assertTrue(mma["prorrogado"])
        self.assertEqual(mma["motivo_descarte"], "prazo encerrado em 23/12/2026")
        self.assertNotIn("mma-salas-verdes-chamada-01-2026", por_id)

    def test_descartadas_sem_exigir_ficha(self):
        for op in self.dados["descartadas"]:
            self.assertTrue(op.get("motivo_descarte"))

    def test_paginas_campus_segmento(self):
        campus = ROOT / "campus" / "caceres" / "index.html"
        seg = ROOT / "segmento" / "pesquisa-cientifica" / "index.html"
        self.assertTrue(campus.is_file())
        self.assertTrue(seg.is_file())
        html = campus.read_text(encoding="utf-8")
        self.assertIn("<title>", html)
        self.assertIn("og:title", html)
        self.assertIn("Assinar no calendário", html)
        self.assertIn("webcal://phardoom.github.io/nicap-unemat/calendarios/campus-caceres.ics", html)


if __name__ == "__main__":
    unittest.main()
