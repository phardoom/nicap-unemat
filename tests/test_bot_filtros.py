"""Testes de preferências, novidades e lembretes do bot."""

from __future__ import annotations

import datetime as dt
import sys
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.filtros import (  # noqa: E402
    combina_preferencias,
    ids_novos,
    lembretes_pendentes,
    oportunidades_urgentes,
)
from bot.prazos import classificar_prazo  # noqa: E402

FUSO = ZoneInfo("America/Cuiaba")


def _op(id_, segs, campus, prazo, status="verificado"):
    return {
        "id": id_,
        "titulo": id_,
        "segmentos": [{"numero": n, "nome": "x"} for n in segs],
        "campus": campus,
        "prazo": prazo,
        "status_verificacao": status,
    }


OPS = [
    _op("a", [2, 4], ["Cáceres", "Sinop"], "2026-12-04T23:59:00-03:00"),
    _op("b", [9], ["Alta Floresta"], "2026-12-07"),
    _op("c", [3], ["Cáceres"], "2027-04-13"),
    _op("d", [2], ["Sinop"], "2026-12-04T23:59:00-03:00", status="a_confirmar"),
]


class TestPreferencias(unittest.TestCase):
    def test_sem_preferencia_recebe_tudo(self):
        prefs = {"segmentos": [], "campus": []}
        self.assertEqual([op["id"] for op in OPS if combina_preferencias(op, prefs)], ["a", "b", "c", "d"])

    def test_filtra_por_segmento(self):
        prefs = {"segmentos": [2], "campus": []}
        self.assertEqual([op["id"] for op in OPS if combina_preferencias(op, prefs)], ["a", "d"])

    def test_filtra_por_campus(self):
        prefs = {"segmentos": [], "campus": ["Cáceres"]}
        self.assertEqual([op["id"] for op in OPS if combina_preferencias(op, prefs)], ["a", "c"])

    def test_segmento_e_campus_sao_e(self):
        prefs = {"segmentos": [2], "campus": ["Sinop"]}
        self.assertEqual([op["id"] for op in OPS if combina_preferencias(op, prefs)], ["a", "d"])
        prefs = {"segmentos": [2], "campus": ["Alta Floresta"]}
        self.assertEqual([op["id"] for op in OPS if combina_preferencias(op, prefs)], [])


class TestNovidades(unittest.TestCase):
    def test_ids_novos(self):
        self.assertEqual(ids_novos(["a", "b", "c"], known={"a"}), ["b", "c"])
        self.assertEqual(ids_novos(["a"], known={"a", "b"}), [])

    def test_primeira_carga_nao_dispara_novidade(self):
        self.assertEqual(ids_novos(["a", "b"], known=None), [])


class TestLembretes(unittest.TestCase):
    def test_urgentes_hoje_e_7_dias(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        ids = [op["id"] for op in oportunidades_urgentes(OPS, agora)]
        self.assertEqual(ids, ["a", "d", "b"])
        self.assertNotIn("c", ids)

    def test_fluxo_continuo_nao_e_urgente(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        continuo = _op("rufford", [9], ["Cáceres"], None)
        continuo["fluxo_continuo"] = True
        ids = [op["id"] for op in oportunidades_urgentes([*OPS, continuo], agora)]
        self.assertNotIn("rufford", ids)
        classif = classificar_prazo(None, agora, fluxo_continuo=True)
        self.assertEqual(classif["chave"], "continuo")
        self.assertFalse(classif["urgente"])

    def test_nao_reenvia_lembrete_do_mesmo_nivel(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=FUSO)
        prefs = {"segmentos": [], "campus": []}
        ja = {"a": ["hoje"]}
        pendentes = lembretes_pendentes(OPS, prefs, agora, ja)
        ids = [op["id"] for op, _nivel in pendentes]
        self.assertNotIn("a", ids)
        self.assertIn("d", ids)
        self.assertIn("b", ids)


if __name__ == "__main__":
    unittest.main()
