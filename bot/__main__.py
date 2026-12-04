#!/usr/bin/env python3
"""Ponto de entrada: python3 -m bot --once

Não imprime chat IDs, preferências nem o token.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from bot.ciclo import entregar, executar_ciclo
from bot.estado import carregar_estado, salvar_estado
from bot.prazos import FUSO_PADRAO
from bot.telegram import TelegramErro, deletar_webhook, enviar_mensagem, get_updates, responder_callback

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT_GIT = RAIZ / "bot" / "persistir_estado.sh"
SITE = "https://phardoom.github.io/nicap-unemat/"


def _persistir(modo: str, caminho: Path) -> None:
    r = subprocess.run(
        ["bash", str(SCRIPT_GIT), modo, str(caminho)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        token = os.environ.get("TELEGRAM_BOT_TOKEN") or ""
        err = (r.stderr or r.stdout or "falha ao persistir estado").replace(token, "***")
        print(err[:800], file=sys.stderr)
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bot Telegram do NICAP")
    parser.add_argument("--json", default=str(RAIZ / "data" / "oportunidades.json"))
    parser.add_argument("--estado", default="/tmp/nicap-telegram-state.enc")
    parser.add_argument("--once", action="store_true", help="Um ciclo (getUpdates + avisos) e sai.")
    parser.add_argument("--dry-run", action="store_true", help="Não chama a API; só processa o JSON.")
    parser.add_argument("--gravar-git", action="store_true", help="Lê/grava state.enc no branch bot-state.")
    args = parser.parse_args(argv)

    token = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    if not token and not args.dry_run:
        print(
            "Secret TELEGRAM_BOT_TOKEN ausente. O bot fica inativo até o secret ser cadastrado. Veja o README.",
            file=sys.stderr,
        )
        return 0

    dados = json.loads(Path(args.json).read_text(encoding="utf-8"))
    caminho = Path(args.estado)
    if args.gravar_git and token:
        _persistir("baixar", caminho)
    estado = carregar_estado(caminho, token or "dry-run-nao-usar")
    agora = dt.datetime.now(FUSO_PADRAO)

    if args.dry_run:
        estado, saidas = executar_ciclo(estado, dados, agora, updates=[])
        print(f"dry-run: {len(saidas)} mensagem(ns), {len(estado.get('inscritos') or {})} inscrito(s).")
        return 0

    try:
        deletar_webhook(token)
        updates = get_updates(token, offset=int(estado.get("offset") or 0))
    except TelegramErro as exc:
        print(str(exc), file=sys.stderr)
        return 1

    estado, saidas = executar_ciclo(estado, dados, agora, updates=updates)

    def _enviar(item: dict) -> None:
        try:
            enviar_mensagem(token, item)
            time.sleep(0.05)
        except TelegramErro as exc:
            if exc.bloqueado:
                estado.get("inscritos", {}).pop(str(item.get("chat_id")), None)
            else:
                print(str(exc), file=sys.stderr)

    def _cb(cid: str) -> None:
        try:
            responder_callback(token, cid)
        except TelegramErro:
            pass

    n = entregar(saidas, _enviar, _cb)
    salvar_estado(caminho, estado, token)
    if args.gravar_git:
        _persistir("gravar", caminho)
    print(f"ciclo: {len(updates)} update(s), {n} mensagem(ns) enviada(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
