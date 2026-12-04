"""Testes do estado criptografado dos inscritos."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.estado import (  # noqa: E402
    ESTADO_VAZIO,
    carregar_estado,
    chave_de_token,
    descriptografar,
    criptografar,
    estado_inicial,
    salvar_estado,
)


class TestEstado(unittest.TestCase):
    def test_roundtrip(self):
        token = "teste-token-nao-usar-em-producao"
        original = estado_inicial()
        original["inscritos"]["42"] = {
            "segmentos": [2],
            "campus": ["Cáceres"],
            "enviados": ["cnpq-34-2026-arc"],
            "lembretes": {},
        }
        original["offset"] = 99
        blob = criptografar(original, token)
        self.assertIsInstance(blob, (bytes, bytearray))
        self.assertNotIn(b"42", blob)
        self.assertNotIn("Cáceres".encode(), blob)
        self.assertNotIn(b"cnpq-34-2026-arc", blob)
        self.assertNotIn(token.encode(), blob)
        de_volta = descriptografar(blob, token)
        self.assertEqual(de_volta["inscritos"]["42"]["campus"], ["Cáceres"])
        self.assertEqual(de_volta["offset"], 99)

    def test_token_errado_falha(self):
        blob = criptografar(estado_inicial(), "certo")
        with self.assertRaises(Exception):
            descriptografar(blob, "errado")

    def test_arquivo(self):
        token = "abc"
        caminho = ROOT / "tests" / "_tmp_state.enc"
        try:
            payload = estado_inicial()
            payload["offset"] = 7
            salvar_estado(caminho, payload, token)
            lido = carregar_estado(caminho, token)
            self.assertEqual(lido["offset"], 7)
        finally:
            if caminho.exists():
                caminho.unlink()

    def test_chave_estavel(self):
        self.assertEqual(chave_de_token("x"), chave_de_token("x"))
        self.assertNotEqual(chave_de_token("x"), chave_de_token("y"))

    def test_estado_vazio_tem_chaves(self):
        self.assertIn("inscritos", ESTADO_VAZIO)
        self.assertIn("offset", ESTADO_VAZIO)
        self.assertIn("conhecidos", ESTADO_VAZIO)


if __name__ == "__main__":
    unittest.main()
