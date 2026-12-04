"""Listas públicas do listmonk e payload da inscrição (sem credenciais)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOVOS_IDS = [
    "daad-study-visits-artistas-arquitetos-2027",
    "erasmus-plus-2027-ka171",
    "fundo-ecos-54-2026-urubu-branco",
    "iki-large-grants-2026",
    "iki-medium-grants-2026",
    "iki-small-grants-call8",
    "rufford-small-grants-continuo",
]


def montar_inscricao(email: str, nome: str, listas: list[dict], uuids_marcadas: list[str]) -> dict:
    """Espelha o formulário: sempre inclui a lista Geral, sem credenciais."""
    geral = next(item["uuid"] for item in listas if item["tipo"] == "geral")
    uuids: list[str] = []
    for uuid in [geral, *uuids_marcadas]:
        if uuid not in uuids:
            uuids.append(uuid)
    payload = {"email": email, "list_uuids": uuids}
    if nome:
        payload["name"] = nome
    return payload


class TestListmonkListas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((ROOT / "data" / "listmonk-lists.json").read_text(encoding="utf-8"))

    def test_trinta_listas_publicas(self):
        listas = self.doc["listas"]
        self.assertEqual(self.doc["endpoint"], "/api/public/subscription")
        self.assertTrue(self.doc["base_url"].startswith("https://"))
        self.assertEqual(len(listas), 30)
        tipos = [item["tipo"] for item in listas]
        self.assertEqual(tipos.count("geral"), 1)
        self.assertEqual(tipos.count("segmento"), 16)
        self.assertEqual(tipos.count("campus"), 13)
        for item in listas:
            self.assertEqual(len(item["uuid"]), 36)
            self.assertTrue(item["name"])

    def test_payload_sempre_inclui_geral(self):
        listas = self.doc["listas"]
        geral = next(item["uuid"] for item in listas if item["tipo"] == "geral")
        saude = next(item["uuid"] for item in listas if "Saúde" in item["name"])
        caceres = next(item["uuid"] for item in listas if item["name"].endswith("Cáceres"))
        payload = montar_inscricao("a@unemat.br", "Ana", listas, [saude, caceres])
        self.assertEqual(payload["email"], "a@unemat.br")
        self.assertEqual(payload["name"], "Ana")
        self.assertEqual(payload["list_uuids"][0], geral)
        self.assertIn(saude, payload["list_uuids"])
        self.assertIn(caceres, payload["list_uuids"])
        so_geral = montar_inscricao("b@unemat.br", "", listas, [])
        self.assertEqual(so_geral["list_uuids"], [geral])
        self.assertNotIn("name", so_geral)

    def test_sem_credenciais_no_repo(self):
        caminhos = [
            ROOT / "js" / "config.js",
            ROOT / "newsletter.html",
            ROOT / "README.md",
            ROOT / "data" / "listmonk-lists.json",
            ROOT / "scripts" / "gerar_digest.py",
        ]
        for caminho in caminhos:
            self.assertTrue(caminho.exists(), caminho)
            texto = caminho.read_text(encoding="utf-8").lower()
            self.assertNotIn("buttondown", texto)
            self.assertNotIn("api_key", texto)
            self.assertNotIn("smtp_password", texto)
            self.assertNotIn("listmonk_api", texto)

    def test_site_nao_chama_listmonk(self):
        arquivos = list((ROOT / "js").glob("*.js"))
        arquivos += list(ROOT.glob("*.html"))
        arquivos += list((ROOT / ".github" / "workflows").glob("*.yml"))
        for caminho in arquivos:
            texto = caminho.read_text(encoding="utf-8")
            self.assertNotIn("hstgr.cloud", texto, caminho.name)
            self.assertNotIn("form-newsletter", texto, caminho.name)
        self.assertFalse((ROOT / "js" / "newsletter.js").exists())
        nav = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        self.assertNotIn('label: "Newsletter"', nav)
        self.assertNotIn('href="newsletter.html">Newsletter', nav)
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("Assinar a newsletter", home)
        self.assertIn("t.me/NicapUnemat_bot", home)
        pagina = (ROOT / "newsletter.html").read_text(encoding="utf-8")
        self.assertNotIn("<form", pagina)
        self.assertIn("t.me/NicapUnemat_bot", pagina)
        self.assertIn("desativada", pagina.lower())
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("desativada", readme.lower())
        self.assertIn("scripts/gerar_digest.py", readme)
        self.assertIn("data/listmonk-lists.json", readme)
        for yml in (ROOT / ".github" / "workflows").glob("*.yml"):
            self.assertNotIn("gerar_digest", yml.read_text(encoding="utf-8"))


class TestRadarV2NoSite(unittest.TestCase):
    def test_sete_novos_estao_no_json(self):
        dados = json.loads((ROOT / "data" / "oportunidades.json").read_text(encoding="utf-8"))
        ids = {op["id"] for op in dados["oportunidades"]}
        self.assertTrue(set(NOVOS_IDS) <= ids)
        rufford = next(op for op in dados["oportunidades"] if op["id"] == "rufford-small-grants-continuo")
        self.assertTrue(rufford["fluxo_continuo"])
        self.assertIsNone(rufford["prazo"])


if __name__ == "__main__":
    unittest.main()
