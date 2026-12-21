"""Cliente mínimo da API do Telegram. Nunca registra o token nem o corpo das respostas."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any


class TelegramErro(RuntimeError):
    def __init__(self, metodo: str, codigo: int | None = None, bloqueado: bool = False):
        super().__init__(f"Telegram {metodo} falhou" + (f" ({codigo})" if codigo else ""))
        self.metodo = metodo
        self.codigo = codigo
        self.bloqueado = bloqueado


def _chamar(
    token: str,
    metodo: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 60,
    tentativas: int = 3,
) -> dict[str, Any]:
    url = f"https://api.telegram.org/bot{token}/{metodo}"
    corpo = json.dumps(payload or {}).encode("utf-8")
    bruto: dict[str, Any] | None = None
    ultimo_urlerror: urllib.error.URLError | None = None
    for i in range(max(1, tentativas)):
        req = urllib.request.Request(
            url,
            data=corpo,
            method="POST",
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                bruto = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            bloqueado = exc.code in (403, 400)
            raise TelegramErro(metodo, exc.code, bloqueado=bloqueado) from None
        except urllib.error.URLError as exc:
            ultimo_urlerror = exc
            if i + 1 >= tentativas:
                raise TelegramErro(metodo) from exc
            time.sleep(2 * (i + 1))
    if bruto is None:
        raise TelegramErro(metodo) from ultimo_urlerror
    if not bruto.get("ok"):
        codigo = bruto.get("error_code")
        raise TelegramErro(metodo, codigo if isinstance(codigo, int) else None)
    return bruto


def deletar_webhook(token: str) -> None:
    _chamar(token, "deleteWebhook", {"drop_pending_updates": False})


def get_updates(token: str, offset: int = 0) -> list[dict[str, Any]]:
    bruto = _chamar(
        token,
        "getUpdates",
        {
            "offset": offset,
            "timeout": 0,
            "limit": 100,
            "allowed_updates": ["message", "callback_query"],
        },
    )
    return list(bruto.get("result") or [])


def enviar_mensagem(token: str, item: dict[str, Any]) -> None:
    payload: dict[str, Any] = {
        "chat_id": item["chat_id"],
        "text": item["texto"],
        "parse_mode": item.get("parse_mode") or "HTML",
        "disable_web_page_preview": False,
    }
    if item.get("teclado"):
        payload["reply_markup"] = item["teclado"]
    _chamar(token, "sendMessage", payload)


def responder_callback(token: str, callback_query_id: str) -> None:
    _chamar(token, "answerCallbackQuery", {"callback_query_id": callback_query_id})
