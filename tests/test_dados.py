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
        self.assertEqual(len(self.dados["oportunidades"]), 21)
        self.assertEqual(len(self.dados["descartadas"]), 15)
        self.assertEqual(c["oportunidades"], 21)
        self.assertEqual(c["descartadas"], 15)
        self.assertEqual(len(self.dados["metadados"]["segmentos"]), 16)
        self.assertEqual(len(self.dados["metadados"]["campus"]), 13)
        self.assertEqual(len(self.dados["metadados"]["grupos_fonte"]), 7)
        self.assertEqual(len(self.dados["metadados"]["portais_monitorados"]), 14)
        a_confirmar = sum(
            1 for op in self.dados["oportunidades"] if op["status_verificacao"] == "a_confirmar"
        )
        self.assertEqual(a_confirmar, c["oportunidades_a_confirmar"])
        self.assertEqual(c["oportunidades_verificadas"] + c["oportunidades_a_confirmar"], 21)

    def test_campos_obrigatorios(self):
        for op in self.dados["oportunidades"]:
            self.assertTrue(op["id"])
            self.assertTrue(op["titulo"])
            self.assertTrue(op["link_oficial"].startswith("http"))
            self.assertIn(op["status_verificacao"], ("verificado", "a_confirmar"))
        for op in self.dados["descartadas"]:
            self.assertTrue(op["motivo_descarte"])

    def test_config_sem_segredo(self):
        texto = (ROOT / "js" / "config.js").read_text(encoding="utf-8")
        self.assertIn("NICAP_BUTTONDOWN_USERNAME", texto)
        self.assertIn("t.me/NicapUnemat_bot", texto)
        self.assertNotIn("sk-", texto)
        self.assertNotIn("api_key", texto.lower())


if __name__ == "__main__":
    unittest.main()
