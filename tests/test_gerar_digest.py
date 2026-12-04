"""Testes do gerador de rascunhos Markdown do digest NICAP."""

from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from gerar_digest import (  # noqa: E402
    classificar_prazo,
    gerar_digests,
    slugify,
    tag_campus,
    tag_segmento,
    _ordenar,
)


class TestSlugify(unittest.TestCase):
    def test_acentos_e_espacos(self):
        self.assertEqual(slugify("Cáceres"), "caceres")
        self.assertEqual(slugify("Tangará da Serra"), "tangara-da-serra")
        self.assertEqual(slugify("Pesquisa científica"), "pesquisa-cientifica")

    def test_tags(self):
        self.assertEqual(tag_segmento("Meio ambiente"), "segmento-meio-ambiente")
        self.assertEqual(tag_campus("Nova Xavantina"), "campus-nova-xavantina")


class TestPrazo(unittest.TestCase):
    def test_encerrado_e_proximo(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=-4)))
        encerrado = classificar_prazo("2026-12-04T00:00:00-03:00", agora)
        self.assertEqual(encerrado["chave"], "encerrado")
        hoje = classificar_prazo("2026-12-04T23:59:00-03:00", agora)
        self.assertEqual(hoje["chave"], "hoje")
        proximo = classificar_prazo("2026-12-07", agora)
        self.assertEqual(proximo["chave"], "proximo")
        self.assertEqual(proximo["dias"], 3)
        utc = dt.datetime(2026, 12, 4, 16, 0, tzinfo=dt.timezone.utc)
        hoje_utc = classificar_prazo("2026-12-04T23:59:00-03:00", utc)
        self.assertEqual(hoje_utc["chave"], "hoje")
        aberto = classificar_prazo("2027-04-13", agora)
        self.assertEqual(aberto["chave"], "aberto")
        sem = classificar_prazo(None, agora)
        self.assertEqual(sem["chave"], "sem_prazo")
        continuo = classificar_prazo(None, agora, fluxo_continuo=True)
        self.assertEqual(continuo["chave"], "continuo")
        self.assertEqual(continuo["rotulo"], "Fluxo contínuo")
        self.assertFalse(continuo["urgente"])
        self.assertFalse(continuo["encerrado"])

    def test_continuo_vai_por_ultimo(self):
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=-4)))
        ops = [
            {"id": "c", "prazo": None, "fluxo_continuo": True},
            {"id": "a", "prazo": "2026-12-08"},
            {"id": "b", "prazo": "2027-03-01"},
        ]
        ids = [op["id"] for op in _ordenar(ops, agora)]
        self.assertEqual(ids, ["a", "b", "c"])


class TestDigestArquivoReal(unittest.TestCase):
    def test_gera_tags_dos_metadados(self):
        json_path = ROOT / "data" / "oportunidades.json"
        dados = json.loads(json_path.read_text(encoding="utf-8"))
        agora = dt.datetime(2026, 12, 4, 12, 0, tzinfo=dt.timezone(dt.timedelta(hours=-4)))
        with tempfile.TemporaryDirectory() as tmp:
            arquivos = gerar_digests(dados, Path(tmp), agora)
            nomes = {p.name for p in arquivos}
            self.assertIn("digest-geral.md", nomes)
            self.assertIn("segmento-pesquisa-cientifica.md", nomes)
            self.assertIn("campus-caceres.md", nomes)
            self.assertEqual(len(dados["metadados"]["segmentos"]), 16)
            self.assertEqual(len(dados["metadados"]["campus"]), 13)
            for seg in dados["metadados"]["segmentos"]:
                self.assertIn(f"{tag_segmento(seg['nome'])}.md", nomes)
            for campus in dados["metadados"]["campus"]:
                self.assertIn(f"{tag_campus(campus['nome'])}.md", nomes)
            geral = next(p for p in arquivos if p.name == "digest-geral.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("CNPq Chamada 34/2026", geral)
            self.assertIn("a confirmar", geral.lower())
            self.assertIn("Fluxo contínuo", geral)
            self.assertIn("Rufford Small Grants", geral)
            self.assertNotIn("R$ 999", geral)
            self.assertNotIn("Buttondown", geral)
            campus = next(p for p in arquivos if p.name == "campus-caceres.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("listmonk", campus.lower())
            self.assertNotIn("Buttondown", campus)


if __name__ == "__main__":
    unittest.main()
