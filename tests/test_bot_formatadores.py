"""Testes do formatador de mensagens do bot Telegram."""

from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.formatadores import escape_html, formatar_oportunidade  # noqa: E402

FUSO = ZoneInfo("America/Cuiaba")


def _op(**kwargs):
    base = {
        "id": "cnpq-34-2026-arc",
        "titulo": "CNPq Chamada 34/2026 — Auxílio <teste>",
        "orgao": "CNPq",
        "valor_texto": "R$ 20 mi global; até R$ 200 mil",
        "prazo": "2026-12-04T23:59:00-03:00",
        "prazo_texto": "04/12/2026, 23h59 (horário de Brasília). Encerra hoje.",
        "status_verificacao": "verificado",
        "link_oficial": "https://www.gov.br/cnpq/exemplo",
        "resumo": "Não deve inflar a mensagem.",
    }
    base.update(kwargs)
    return base


class TestFormatador(unittest.TestCase):
    def test_mensagem_curta_com_campos_obrigatorios(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(_op(), agora)
        self.assertIn("CNPq Chamada 34/2026", texto)
        self.assertIn("CNPq", texto)
        self.assertIn("04/12/2026", texto)
        self.assertIn("R$ 20 mi global", texto)
        self.assertIn("https://www.gov.br/cnpq/exemplo", texto)
        self.assertNotIn("Não deve inflar a mensagem.", texto)
        self.assertLess(len(texto), 800)

    def test_sinaliza_a_confirmar(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(_op(status_verificacao="a_confirmar"), agora)
        self.assertIn("a confirmar", texto.lower())

    def test_nao_sinaliza_a_confirmar_quando_verificado(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(_op(status_verificacao="verificado"), agora)
        self.assertNotIn("a confirmar", texto.lower())

    def test_escapa_html(self):
        self.assertEqual(escape_html("A < B & C > D"), "A &lt; B &amp; C &gt; D")
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(_op(), agora)
        self.assertIn("&lt;teste&gt;", texto)
        self.assertNotIn("<teste>", texto)

    def test_fluxo_continuo(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(
            _op(
                prazo=None,
                prazo_texto="Fluxo contínuo: sem prazo, candidaturas o ano todo",
                fluxo_continuo=True,
            ),
            agora,
            prefixo="Nova no radar",
        )
        self.assertIn("Fluxo contínuo", texto)
        self.assertNotIn("Encerra hoje", texto)
        self.assertNotIn("a confirmar", texto.lower())

    def test_prefixo_opcional(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        texto = formatar_oportunidade(_op(), agora, prefixo="Nova no radar")
        self.assertTrue(texto.startswith("Nova no radar"))


if __name__ == "__main__":
    unittest.main()
