"""URLs do Google Agenda: evento por oportunidade e assinatura de feed .ics."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ics import (  # noqa: E402
    SITE_PUBLICO,
    montar_calendario,
    url_google_agenda_evento,
    url_google_calendar,
    url_webcal,
)


def _qs(url: str) -> dict[str, str]:
    parsed = urlparse(url)
    return {k: v[0] for k, v in parse_qs(parsed.query, keep_blank_values=True).items()}


class TestUrlGoogleAgendaEvento(unittest.TestCase):
    def test_dia_inteiro_sem_horario(self):
        op = {
            "id": "edital-teste",
            "titulo": "Chamada teste UNEMAT",
            "orgao": "CAPES",
            "prazo": "2026-12-18",
            "fluxo_continuo": False,
            "valor_por_proposta": {"texto": "R$ 100 mil"},
            "contrapartida": {"status": "não exige", "detalhe": "não exige"},
            "proponente_unemat": "PPG em Educação",
            "link_edital_pdf": "https://www.gov.br/capes/edital.pdf",
            "link_oficial": "https://www.gov.br/capes/",
            "etapas": [],
        }
        url = url_google_agenda_evento(op)
        self.assertIsNotNone(url)
        self.assertTrue(url.startswith("https://calendar.google.com/calendar/render?"))
        q = _qs(url)
        self.assertEqual(q["action"], "TEMPLATE")
        self.assertEqual(q["text"], "Chamada teste UNEMAT")
        self.assertEqual(q["dates"], "20261218/20261219")
        self.assertNotIn("ctz", q)
        self.assertEqual(q["location"], "CAPES")
        self.assertIn("Órgão: CAPES", q["details"])
        self.assertIn("Valor por proposta: R$ 100 mil", q["details"])
        self.assertIn("Contrapartida: não exige", q["details"])
        self.assertIn("Proponente UNEMAT: PPG em Educação", q["details"])
        self.assertIn("https://www.gov.br/capes/edital.pdf", q["details"])
        self.assertIn(f"{SITE_PUBLICO}/radar.html#edital-teste", q["details"])

    def test_horario_explicito_usa_cuiaba(self):
        op = {
            "id": "capes-24-2026-pci-minter-dinter",
            "titulo": "CAPES Edital 24/2026",
            "orgao": "CAPES",
            "prazo": "2026-12-17T18:00:00-03:00",
            "fluxo_continuo": False,
            "valor_por_proposta": "sem recurso",
            "contrapartida": "não informado no edital",
            "proponente_unemat": "PPG promotor",
            "link_edital_pdf": "https://exemplo.unemat.br/edital.pdf",
            "link_oficial": "https://exemplo.unemat.br/",
        }
        url = url_google_agenda_evento(op)
        q = _qs(url)
        self.assertEqual(q["dates"], "20261217T170000/20261217T180000")
        self.assertEqual(q["ctz"], "America/Cuiaba")

    def test_encoding_de_acentos_e_espacos(self):
        op = {
            "id": "op-acentos",
            "titulo": "Pós-graduação & Câmpus Cáceres",
            "orgao": "FAPEMAT",
            "prazo": "2027-03-01",
            "link_oficial": "https://fapemat.mt.gov.br/?q=a b",
            "link_edital_pdf": "https://fapemat.mt.gov.br/edital.pdf",
            "valor_por_proposta": {"texto": "não informado no edital"},
            "contrapartida": {"status": "não informado", "detalhe": "não informado no edital"},
            "proponente_unemat": "Pró-reitoria",
        }
        url = url_google_agenda_evento(op)
        self.assertIsNotNone(url)
        self.assertIn("text=", url)
        self.assertNotIn("Pós-graduação & Câmpus Cáceres", url)
        self.assertIn("%26", url)
        self.assertIn("%C3%A1", url)  # á de Cáceres / Pós
        q = _qs(url)
        self.assertEqual(q["text"], "Pós-graduação & Câmpus Cáceres")
        self.assertTrue(url.startswith("https://calendar.google.com/calendar/render?"))
        parsed = urlparse(url)
        self.assertIn("%20", parsed.query)
        self.assertNotIn("+", parsed.query.split("text=")[1].split("&")[0])

    def test_sem_prazo_nao_gera_url(self):
        op = {
            "id": "rufford",
            "titulo": "Rufford",
            "orgao": "The Rufford Foundation",
            "prazo": None,
            "fluxo_continuo": True,
            "link_oficial": "https://apply.ruffordsmallgrants.org/",
        }
        self.assertIsNone(url_google_agenda_evento(op))

    def test_prazo_vazio_nao_gera_url(self):
        op = {"id": "x", "titulo": "X", "prazo": "", "fluxo_continuo": False}
        self.assertIsNone(url_google_agenda_evento(op))

    def test_etapas_entram_nos_detalhes(self):
        op = {
            "id": "almt-emendas",
            "titulo": "Emendas ALMT",
            "orgao": "ALMT",
            "prazo": "2026-12-07",
            "valor_por_proposta": {"texto": "não informado no edital"},
            "contrapartida": {"status": "não informado", "detalhe": "não informado no edital"},
            "proponente_unemat": "Reitoria / NICAP",
            "link_edital_pdf": "https://al.mt.gov.br/edital",
            "link_oficial": "https://al.mt.gov.br/",
            "etapas": [
                {"nome": "Prazo para emendas", "data": "2026-12-07"},
                {"nome": "Audiência pública", "data": "2026-12-10"},
            ],
        }
        q = _qs(url_google_agenda_evento(op))
        self.assertIn("Etapas:", q["details"])
        self.assertIn("2026-12-07", q["details"])
        self.assertIn("Audiência pública", q["details"])
        self.assertEqual(q["dates"], "20261207/20261208")

    def test_location_cai_no_link_se_nao_houver_orgao(self):
        op = {
            "id": "sem-orgao",
            "titulo": "Sem órgão",
            "orgao": "",
            "prazo": "2027-01-14",
            "link_oficial": "https://exemplo.org/edital",
            "link_edital_pdf": "https://exemplo.org/edital.pdf",
        }
        q = _qs(url_google_agenda_evento(op))
        self.assertEqual(q["location"], "https://exemplo.org/edital")


class TestAssinaturaGoogleAgenda(unittest.TestCase):
    def test_cid_webcal_url_encoded(self):
        url = url_google_calendar("calendarios/campus-caceres.ics")
        self.assertTrue(url.startswith("https://calendar.google.com/calendar/r?cid="))
        cid = unquote(urlparse(url).query.split("cid=", 1)[1])
        self.assertEqual(cid, "webcal://phardoom.github.io/nicap-unemat/calendarios/campus-caceres.ics")
        self.assertEqual(
            url_webcal("calendarios/prazos.ics"),
            "webcal://phardoom.github.io/nicap-unemat/calendarios/prazos.ics",
        )
        geral = url_google_calendar("calendarios/prazos.ics")
        self.assertIn("webcal%3A%2F%2Fphardoom.github.io%2Fnicap-unemat%2Fcalendarios%2Fprazos.ics", geral)

    def test_rotulos_pt_br_nas_paginas(self):
        inicio = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Assinar no Google Agenda", inicio)
        self.assertNotIn(">Google Calendar<", inicio)
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        self.assertIn("Adicionar ao Google Agenda", nicap)
        self.assertIn("prazo a confirmar", nicap)
        self.assertIn("calendar.google.com/calendar/render?", nicap)
        self.assertIn("TEMPLATE", nicap)
        campus = (ROOT / "campus" / "caceres" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Assinar no Google Agenda", campus)
        self.assertIn("Baixar .ics", campus)


class TestIcsAceitoPeloGoogle(unittest.TestCase):
    def test_cabecalho_obrigatorio(self):
        ics = montar_calendario([], "NICAP UNEMAT — prazos")
        self.assertIn("BEGIN:VCALENDAR", ics)
        self.assertIn("VERSION:2.0", ics)
        self.assertIn("PRODID:-//NICAP UNEMAT//Radar de prazos//PT", ics)
        self.assertIn("X-WR-CALNAME:NICAP UNEMAT — prazos", ics)
        self.assertIn("X-WR-TIMEZONE:America/Cuiaba", ics)

    def test_uid_e_dtstamp_no_evento(self):
        op = {
            "id": "capes-20-2026-apcn",
            "titulo": "CAPES 20/2026",
            "orgao": "CAPES",
            "prazo": "2027-02-17T18:00:00-03:00",
            "verificado_em": "2026-12-04",
            "link_oficial": "https://www.gov.br/capes/",
            "etapas": [],
        }
        ics = montar_calendario([op], "teste")
        self.assertIn("UID:capes-20-2026-apcn@nicap.unemat.br", ics)
        self.assertIn("DTSTAMP:", ics)
        self.assertIn("DTSTART;VALUE=DATE:20270217", ics)


class TestRadarReal(unittest.TestCase):
    def test_uma_oportunidade_real_gera_url(self):
        dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        op = next(o for o in dados["oportunidades"] if o["id"] == "capes-24-2026-pci-minter-dinter")
        url = url_google_agenda_evento(op)
        self.assertIsNotNone(url)
        q = _qs(url)
        self.assertEqual(q["action"], "TEMPLATE")
        self.assertEqual(q["dates"], "20261217T170000/20261217T180000")
        self.assertIn(op["titulo"], q["text"])

    def test_fluxo_continuo_real_nao_gera_url(self):
        dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        continuos = [o for o in dados["oportunidades"] if o.get("fluxo_continuo")]
        self.assertGreaterEqual(len(continuos), 1)
        for op in continuos:
            self.assertIsNone(url_google_agenda_evento(op), op["id"])

    def test_judiciario_com_prazo_gera_url(self):
        dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        op = next(
            o
            for o in dados["oportunidades"]
            if "Poder Judiciário e Ministério Público" in o.get("grupos_fonte", [])
            and not o.get("fluxo_continuo")
        )
        url = url_google_agenda_evento(op)
        self.assertIsNotNone(url)
        q = _qs(url)
        self.assertEqual(q["action"], "TEMPLATE")
        self.assertIn(op["titulo"], q["text"])


if __name__ == "__main__":
    unittest.main()
