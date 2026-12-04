"""Um ciclo: processar updates, avisar novidades e prazos, sem reenviar."""

from __future__ import annotations

from typing import Any, Callable

from bot.comandos import processar_update
from bot.filtros import combina_preferencias, ids_novos, lembretes_pendentes
from bot.formatadores import formatar_oportunidade

SITE_PADRAO = "https://phardoom.github.io/nicap-unemat/"


def despachar_radar(
    estado: dict[str, Any],
    dados: dict[str, Any],
    agora,
    site: str = SITE_PADRAO,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    ops = list(dados.get("oportunidades") or [])
    atuais = [op["id"] for op in ops]
    por_id = {op["id"]: op for op in ops}
    conhecidos = estado.get("conhecidos")
    novos = ids_novos(atuais, conhecidos)
    if conhecidos is None:
        estado["conhecidos"] = list(atuais)
    else:
        estado["conhecidos"] = sorted(set(atuais) | set(conhecidos))

    saidas: list[dict[str, Any]] = []
    for chat_key, prefs in list((estado.get("inscritos") or {}).items()):
        chat_id = int(chat_key)
        enviados = list(prefs.get("enviados") or [])
        for oid in novos:
            op = por_id.get(oid)
            if not op or not combina_preferencias(op, prefs):
                continue
            if oid in enviados:
                continue
            saidas.append(
                {
                    "chat_id": chat_id,
                    "texto": formatar_oportunidade(op, agora, prefixo="Nova no radar"),
                    "parse_mode": "HTML",
                }
            )
            enviados.append(oid)
        prefs["enviados"] = enviados

        ja = dict(prefs.get("lembretes") or {})
        for op, nivel in lembretes_pendentes(ops, prefs, agora, ja):
            if op["id"] in novos:
                ja.setdefault(op["id"], []).append(nivel)
                continue
            saidas.append(
                {
                    "chat_id": chat_id,
                    "texto": formatar_oportunidade(op, agora, prefixo="Prazo próximo"),
                    "parse_mode": "HTML",
                }
            )
            ja.setdefault(op["id"], []).append(nivel)
        prefs["lembretes"] = ja
    return estado, saidas


def executar_ciclo(
    estado: dict[str, Any],
    dados: dict[str, Any],
    agora,
    updates: list[dict[str, Any]],
    site: str = SITE_PADRAO,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    saidas: list[dict[str, Any]] = []
    maior_offset = estado.get("offset") or 0
    for update in updates:
        uid = update.get("update_id")
        if uid is not None:
            maior_offset = max(maior_offset, int(uid) + 1)
        estado, novas = processar_update(update, estado, dados, agora, site=site)
        saidas.extend(novas)
    estado["offset"] = maior_offset
    estado, avisos = despachar_radar(estado, dados, agora, site=site)
    saidas.extend(avisos)
    return estado, saidas


def entregar(
    saidas: list[dict[str, Any]],
    enviar: Callable[[dict[str, Any]], None],
    responder_callback: Callable[[str], None] | None = None,
) -> int:
    enviadas = 0
    for item in saidas:
        cb = item.pop("callback_query_id", None)
        if cb and responder_callback:
            responder_callback(cb)
        enviar(item)
        enviadas += 1
    return enviadas
