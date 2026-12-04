"""Mensagens curtas do bot, em HTML do Telegram."""

from __future__ import annotations

from typing import Any

from bot.prazos import classificar_prazo


def escape_html(texto: str) -> str:
    return (
        str(texto)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def formatar_oportunidade(op: dict[str, Any], agora, prefixo: str | None = None) -> str:
    prazo = classificar_prazo(op.get("prazo"), agora, bool(op.get("fluxo_continuo")))
    linhas: list[str] = []
    if prefixo:
        linhas.append(escape_html(prefixo))
        linhas.append("")
    linhas.append(f"<b>{escape_html(op.get('titulo') or '')}</b>")
    linhas.append("")
    linhas.append(f"Órgão: {escape_html(op.get('orgao') or '—')}")
    prazo_txt = op.get("prazo_texto") or "não informado"
    linhas.append(f"Prazo: {escape_html(prazo_txt)} ({escape_html(prazo['rotulo'])})")
    linhas.append(f"Valor: {escape_html(op.get('valor_texto') or 'não publicado neste radar')}")
    if op.get("status_verificacao") == "a_confirmar":
        linhas.append("⚠ A confirmar na fonte oficial")
    link = op.get("link_oficial") or ""
    if link:
        linhas.append("")
        linhas.append(escape_html(link))
    return "\n".join(linhas).strip()
