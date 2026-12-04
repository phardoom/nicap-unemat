"""Valida feeds iCalendar gerados (RFC 5545)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ics import (  # noqa: E402
    fold_ics_line,
    montar_calendario,
    parse_data_evento,
    uid_etapa,
    uid_prazo,
    validar_ics,
)


class TestIcs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        cls.geral = (ROOT / "calendarios" / "prazos.ics").read_bytes()

    def test_arquivo_geral_existe_e_crlf(self):
        texto = self.geral.decode("utf-8")
        self.assertTrue(texto.startswith("BEGIN:VCALENDAR"))
        self.assertIn("\r\n", texto)
        self.assertNotIn("\n", texto.replace("\r\n", ""))
        self.assertTrue(texto.endswith("\r\n"))
        erros = validar_ics(texto)
        self.assertEqual(erros, [], erros)

    def test_uid_estavel_por_item(self):
        texto = self.geral.decode("utf-8").replace("\r\n ", "")
        for op in self.dados["oportunidades"]:
            if op.get("fluxo_continuo") or not op.get("prazo"):
                continue
            self.assertIn("UID:" + uid_prazo(op["id"]), texto)
            for i, etapa in enumerate(op.get("etapas") or [], start=1):
                if parse_data_evento(etapa.get("data")):
                    self.assertIn("UID:" + uid_etapa(op["id"], i), texto)

    def test_fold_rfc5545(self):
        longo = "DESCRIPTION:" + ("á" * 80)
        dobrado = fold_ics_line(longo)
        self.assertIn("\r\n ", dobrado)
        for linha in dobrado.split("\r\n"):
            self.assertLessEqual(len(linha.encode("utf-8")), 75)

    def test_lembrete_sete_dias(self):
        texto = self.geral.decode("utf-8")
        self.assertIn("TRIGGER:-P7D", texto)
        self.assertIn("SUMMARY:Prazo:", texto)

    def test_calendarios_por_campus_e_segmento(self):
        pasta = ROOT / "calendarios"
        self.assertTrue((pasta / "campus-caceres.ics").is_file())
        self.assertTrue((pasta / "segmento-pesquisa-cientifica.ics").is_file())
        for path in pasta.glob("*.ics"):
            erros = validar_ics(path.read_bytes().decode("utf-8"))
            self.assertEqual(erros, [], f"{path.name}: {erros}")

    def test_montar_calendario_vazio(self):
        ics = montar_calendario([], "teste")
        self.assertEqual(validar_ics(ics), [])


if __name__ == "__main__":
    unittest.main()
