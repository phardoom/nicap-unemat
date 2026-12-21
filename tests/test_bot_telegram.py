"""Cliente Telegram: retry em URLError e código quando ok=false."""

from __future__ import annotations

import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.telegram import TelegramErro, get_updates  # noqa: E402


def _resp(payload: dict, status: int = 200):
    bruto = json.dumps(payload).encode("utf-8")
    return io.BytesIO(bruto)


class TestTelegramCliente(unittest.TestCase):
    def test_get_updates_retenta_urlerror_e_segue(self):
        ok = {"ok": True, "result": [{"update_id": 1}]}
        falha = urllib.error.URLError("timed out")
        with patch("bot.telegram.urllib.request.urlopen") as urlopen:
            urlopen.side_effect = [falha, _resp(ok)]
            with patch("time.sleep"):
                updates = get_updates("token-teste", offset=0)
        self.assertEqual(urlopen.call_count, 2)
        self.assertEqual(updates[0]["update_id"], 1)

    def test_ok_false_expõe_error_code_sem_token(self):
        corpo = {
            "ok": False,
            "error_code": 409,
            "description": "Conflict: terminated by other getUpdates request",
        }
        with patch("bot.telegram.urllib.request.urlopen", return_value=_resp(corpo)):
            with self.assertRaises(TelegramErro) as ctx:
                get_updates("segredo-do-bot-nao-vazar", offset=0)
        self.assertEqual(ctx.exception.codigo, 409)
        self.assertIn("409", str(ctx.exception))
        self.assertNotIn("segredo-do-bot-nao-vazar", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
