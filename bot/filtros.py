"""Preferências, novidades e lembretes de prazo."""

from __future__ import annotations

from typing import Any, Iterable

from bot.prazos import classificar_prazo, parse_prazo


def combina_preferencias(op: dict[str, Any], prefs: dict[str, Any] | None) -> bool:
    prefs = prefs or {}
    segs = list(prefs.get("segmentos") or [])
    campus = list(prefs.get("campus") or [])
    if segs:
        nums = {s.get("numero") for s in (op.get("segmentos") or [])}
        if not nums.intersection(segs):
            return False
    if campus:
        nomes = set(op.get("campus") or [])
        if not nomes.intersection(campus):
            return False
    return True


def ids_novos(atuais: Iterable[str], known: Iterable[str] | None) -> list[str]:
    if known is None:
        return []
    conhecidos = set(known)
    return [oid for oid in atuais if oid not in conhecidos]


def oportunidades_urgentes(ops: list[dict[str, Any]], agora) -> list[dict[str, Any]]:
    urgentes = [
        op
        for op in ops
        if classificar_prazo(op.get("prazo"), agora, bool(op.get("fluxo_continuo")))["urgente"]
    ]

    def chave(op: dict[str, Any]):
        data = parse_prazo(op.get("prazo"), agora)
        return data is None, data

    return sorted(urgentes, key=chave)


def lembretes_pendentes(
    ops: list[dict[str, Any]],
    prefs: dict[str, Any],
    agora,
    ja_enviados: dict[str, list[str]] | None,
) -> list[tuple[dict[str, Any], str]]:
    ja_enviados = ja_enviados or {}
    pendentes: list[tuple[dict[str, Any], str]] = []
    for op in oportunidades_urgentes(ops, agora):
        if not combina_preferencias(op, prefs):
            continue
        nivel = classificar_prazo(op.get("prazo"), agora, bool(op.get("fluxo_continuo")))["chave"]
        if nivel in (ja_enviados.get(op["id"]) or []):
            continue
        pendentes.append((op, nivel))
    return pendentes
