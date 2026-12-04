"""Ciclo de novidades: primeira carga não dispara; item novo sim."""

from __future__ import annotations

import datetime as dt
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.ciclo import despachar_radar, executar_ciclo  # noqa: E402
from bot.estado import estado_inicial  # noqa: E402

FUSO = ZoneInfo("America/Cuiaba")


def _dados(ops):
    return {
        "metadados": {"segmentos": [], "campus": []},
        "oportunidades": ops,
    }


def _op(oid, prazo="2027-04-13"):
    return {
        "id": oid,
        "titulo": oid,
        "orgao": "CNPq",
        "valor_texto": "R$ 1",
        "prazo": prazo,
        "prazo_texto": prazo,
        "status_verificacao": "verificado",
        "link_oficial": "https://example.org/" + oid,
        "segmentos": [],
        "campus": [],
    }


class TestCiclo(unittest.TestCase):
    def test_primeira_carga_silenciosa(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        estado = estado_inicial()
        estado["inscritos"]["1"] = {"segmentos": [], "campus": [], "enviados": [], "lembretes": {}}
        dados = _dados([_op("a"), _op("b")])
        estado, saidas = despachar_radar(estado, dados, agora)
        self.assertEqual(saidas, [])
        self.assertEqual(set(estado["conhecidos"]), {"a", "b"})

    def test_item_novo_e_sem_reenvio(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        estado = estado_inicial()
        estado["conhecidos"] = ["a"]
        estado["inscritos"]["7"] = {"segmentos": [], "campus": [], "enviados": [], "lembretes": {}}
        dados = _dados([_op("a"), _op("novo")])
        estado, saidas = despachar_radar(estado, dados, agora)
        self.assertEqual(len(saidas), 1)
        self.assertIn("novo", saidas[0]["texto"])
        self.assertEqual(saidas[0]["chat_id"], 7)
        self.assertNotIn("chat_id", saidas[0]["texto"])
        estado2, saidas2 = despachar_radar(deepcopy(estado), dados, agora)
        self.assertEqual(saidas2, [])
        self.assertIn("novo", estado2["inscritos"]["7"]["enviados"])

    def test_start_nao_despeja_prazos_no_ciclo(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        estado = estado_inicial()
        op = _op("urgente", prazo="2026-12-07")
        dados = _dados([op])
        update = {
            "update_id": 1,
            "message": {"chat": {"id": 8}, "text": "/start", "from": {"id": 8}},
        }
        estado, saidas = executar_ciclo(estado, dados, agora, updates=[update])
        textos = "\n".join(s["texto"] for s in saidas)
        self.assertIn("/segmentos", textos)
        self.assertNotIn("Nova no radar", textos)
        self.assertNotIn("Prazo próximo", textos)
        self.assertEqual(saidas[0]["chat_id"], 8)

    def test_offset_avanca(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        estado = estado_inicial()
        dados = _dados([])
        update = {
            "update_id": 50,
            "message": {"chat": {"id": 3}, "text": "/start", "from": {"id": 3}},
        }
        estado, saidas = executar_ciclo(estado, dados, agora, updates=[update])
        self.assertEqual(estado["offset"], 51)
        self.assertTrue(saidas)
        self.assertIn("3", estado["inscritos"])


NOVOS_V2 = [
    "daad-study-visits-artistas-arquitetos-2027",
    "erasmus-plus-2027-ka171",
    "fundo-ecos-54-2026-urubu-branco",
    "iki-large-grants-2026",
    "iki-medium-grants-2026",
    "iki-small-grants-call8",
    "rufford-small-grants-continuo",
]


class TestRadarV2Novidades(unittest.TestCase):
    def test_sete_novos_avisados_uma_unica_vez(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        ids = [op["id"] for op in dados["oportunidades"]]
        self.assertTrue(set(NOVOS_V2) <= set(ids))
        estado = estado_inicial()
        estado["conhecidos"] = [oid for oid in ids if oid not in NOVOS_V2]
        estado["inscritos"]["11"] = {
            "segmentos": [],
            "campus": [],
            "enviados": [],
            "lembretes": {},
        }
        estado, saidas = despachar_radar(estado, dados, agora)
        avisos = [s for s in saidas if "Nova no radar" in s["texto"]]
        textos = "\n".join(s["texto"] for s in avisos)
        self.assertEqual(len(avisos), 7)
        self.assertEqual({s["chat_id"] for s in avisos}, {11})
        titulos = {
            op["titulo"]
            for op in dados["oportunidades"]
            if op["id"] in NOVOS_V2
        }
        for titulo in titulos:
            self.assertIn(titulo.replace("<", "&lt;"), textos)
        self.assertIn("Rufford", textos)
        self.assertIn("Fluxo contínuo", textos)
        self.assertNotIn("Prazo próximo", textos)
        estado2, saidas2 = despachar_radar(deepcopy(estado), dados, agora)
        self.assertEqual(saidas2, [])
        enviados = estado2["inscritos"]["11"]["enviados"]
        self.assertEqual(sorted(NOVOS_V2), sorted(e for e in enviados if e in NOVOS_V2))


if __name__ == "__main__":
    unittest.main()
