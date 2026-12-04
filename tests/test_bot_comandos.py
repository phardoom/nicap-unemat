"""Testes dos comandos do bot, sem rede."""

from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.comandos import processar_update  # noqa: E402
from bot.estado import estado_inicial  # noqa: E402

FUSO = ZoneInfo("America/Cuiaba")
SITE = "https://phardoom.github.io/nicap-unemat/"


def _dados():
    return {
        "metadados": {
            "segmentos": [{"numero": 2, "nome": "Pesquisa científica"}],
            "campus": [{"nome": "Cáceres", "vocacoes": []}],
        },
        "oportunidades": [
            {
                "id": "almt",
                "titulo": "Emendas da ALMT",
                "orgao": "ALMT",
                "valor_texto": "Não publicado",
                "prazo": "2026-12-07",
                "prazo_texto": "07/12/2026",
                "status_verificacao": "a_confirmar",
                "link_oficial": "https://example.org/almt",
                "segmentos": [{"numero": 5, "nome": "Infraestrutura"}],
                "campus": ["Cáceres"],
            }
        ],
    }


def _msg(texto, chat_id=99):
    return {"message": {"chat": {"id": chat_id}, "text": texto, "from": {"id": chat_id}}}


class TestComandos(unittest.TestCase):
    def setUp(self):
        self.agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        self.dados = _dados()

    def test_start_inscreve_sem_vazar_no_texto_o_chat_id(self):
        estado = estado_inicial()
        estado, saidas = processar_update(_msg("/start"), estado, self.dados, self.agora, site=SITE)
        self.assertIn("99", estado["inscritos"])
        self.assertTrue(saidas)
        self.assertNotIn("99", saidas[0]["texto"])
        self.assertIn("/segmentos", saidas[0]["texto"])

    def test_parar_remove(self):
        estado = estado_inicial()
        estado, _ = processar_update(_msg("/start"), estado, self.dados, self.agora, site=SITE)
        estado, saidas = processar_update(_msg("/parar"), estado, self.dados, self.agora, site=SITE)
        self.assertNotIn("99", estado["inscritos"])
        self.assertIn("inscrição encerrada", saidas[0]["texto"].lower())

    def test_radar_tem_link_do_site(self):
        estado = estado_inicial()
        estado, _ = processar_update(_msg("/start"), estado, self.dados, self.agora, site=SITE)
        _, saidas = processar_update(_msg("/radar"), estado, self.dados, self.agora, site=SITE)
        self.assertIn(SITE, saidas[0]["texto"])

    def test_prazos_inclui_a_confirmar(self):
        estado = estado_inicial()
        estado, _ = processar_update(_msg("/start"), estado, self.dados, self.agora, site=SITE)
        _, saidas = processar_update(_msg("/prazos"), estado, self.dados, self.agora, site=SITE)
        corpo = "\n".join(s["texto"] for s in saidas)
        self.assertIn("Emendas da ALMT", corpo)
        self.assertIn("a confirmar", corpo.lower())

    def test_callback_segmento(self):
        estado = estado_inicial()
        estado, _ = processar_update(_msg("/start"), estado, self.dados, self.agora, site=SITE)
        update = {
            "callback_query": {
                "id": "cb1",
                "from": {"id": 99},
                "message": {"chat": {"id": 99}},
                "data": "seg:2",
            }
        }
        estado, _ = processar_update(update, estado, self.dados, self.agora, site=SITE)
        self.assertIn(2, estado["inscritos"]["99"]["segmentos"])


if __name__ == "__main__":
    unittest.main()
