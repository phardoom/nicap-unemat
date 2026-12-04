"""Geração de feeds iCalendar (RFC 5545) dos prazos do radar NICAP."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Any
from urllib.parse import quote

SITE_PUBLICO = "https://phardoom.github.io/nicap-unemat"
PRODID = "-//NICAP UNEMAT//Radar de prazos//PT"
CALNAME_GERAL = "NICAP UNEMAT — prazos"


def fold_ics_line(line: str) -> str:
    """Dobra uma linha em no máximo 75 octetos, com CRLF + espaço (RFC 5545 §3.1)."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts: list[str] = []
    limite = 75
    while raw:
        chunk = raw[:limite]
        while chunk:
            try:
                chunk.decode("utf-8")
                break
            except UnicodeDecodeError:
                chunk = chunk[:-1]
        if not chunk:
            chunk = raw[:1]
        parts.append(chunk.decode("utf-8"))
        raw = raw[len(chunk) :]
        limite = 74
    return "\r\n ".join(parts)


def escape_ics_text(texto: str) -> str:
    return (
        str(texto or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def parse_data_evento(valor: Any) -> date | None:
    if not valor:
        return None
    texto = str(valor).strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", texto):
        return date.fromisoformat(texto)
    if re.match(r"^\d{4}-\d{2}-\d{2}T", texto):
        try:
            return datetime.fromisoformat(texto).date()
        except ValueError:
            return date.fromisoformat(texto[:10])
    return None


def dtstamp_iso(valor: Any) -> str:
    texto = str(valor or "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", texto):
        return texto.replace("-", "") + "T120000Z"
    if re.match(r"^\d{4}-\d{2}-\d{2}T", texto):
        try:
            dt = datetime.fromisoformat(texto)
            return dt.astimezone().strftime("%Y%m%dT%H%M%SZ") if dt.tzinfo else dt.strftime("%Y%m%dT%H%M%SZ")
        except ValueError:
            return texto[:10].replace("-", "") + "T120000Z"
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def uid_prazo(op_id: str) -> str:
    return f"{op_id}@nicap.unemat.br"


def uid_etapa(op_id: str, indice: int) -> str:
    return f"{op_id}-etapa-{indice}@nicap.unemat.br"


def _valor_texto(op: dict[str, Any]) -> str:
    vp = op.get("valor_por_proposta")
    if isinstance(vp, dict) and vp.get("texto"):
        return str(vp["texto"])
    if isinstance(vp, str) and vp:
        return vp
    return str(op.get("valor_texto") or "não informado no edital")


def _descricao(op: dict[str, Any], extra: str = "") -> str:
    linhas = [
        f"Órgão: {op.get('orgao') or 'não informado no edital'}",
        f"Valor: {_valor_texto(op)}",
        f"Edital: {op.get('link_edital_pdf') or op.get('link_oficial') or ''}",
    ]
    if extra:
        linhas.append(extra)
    return "\\n".join(escape_ics_text(p) for p in linhas)


def evento_dia_inteiro(
    *,
    uid: str,
    titulo: str,
    dia: date,
    descricao: str,
    url: str,
    dtstamp: str,
) -> str:
    summary = escape_ics_text(f"Prazo: {titulo}")
    linhas = [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{dtstamp}",
        f"DTSTART;VALUE=DATE:{dia.strftime('%Y%m%d')}",
        f"DTEND;VALUE=DATE:{(dia + timedelta(days=1)).strftime('%Y%m%d')}",
        f"SUMMARY:{summary}",
        f"DESCRIPTION:{descricao}",
    ]
    if url:
        linhas.append(f"URL:{url}")
    linhas.extend(
        [
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{escape_ics_text('Lembrete: Prazo: ' + titulo)}",
            "TRIGGER:-P7D",
            "END:VALARM",
            "END:VEVENT",
        ]
    )
    return "\r\n".join(fold_ics_line(linha) for linha in linhas)


def eventos_da_oportunidade(op: dict[str, Any]) -> list[str]:
    if op.get("fluxo_continuo"):
        return []
    titulo = str(op.get("titulo") or op.get("id") or "oportunidade")
    url = str(op.get("link_edital_pdf") or op.get("link_oficial") or "")
    stamp = dtstamp_iso(op.get("verificado_em") or op.get("data_atualizacao"))
    blocos: list[str] = []
    datas_emitidas: set[tuple[str, date]] = set()

    dia_prazo = parse_data_evento(op.get("prazo"))
    if dia_prazo:
        chave = ("prazo", dia_prazo)
        datas_emitidas.add(chave)
        blocos.append(
            evento_dia_inteiro(
                uid=uid_prazo(op["id"]),
                titulo=titulo,
                dia=dia_prazo,
                descricao=_descricao(op),
                url=url,
                dtstamp=stamp,
            )
        )

    for i, etapa in enumerate(op.get("etapas") or [], start=1):
        if not isinstance(etapa, dict):
            continue
        dia = parse_data_evento(etapa.get("data"))
        if not dia:
            continue
        nome = str(etapa.get("nome") or f"Etapa {i}")
        extra = f"Etapa: {nome}"
        blocos.append(
            evento_dia_inteiro(
                uid=uid_etapa(op["id"], i),
                titulo=f"{titulo} — {nome}",
                dia=dia,
                descricao=_descricao(op, extra),
                url=url,
                dtstamp=stamp,
            )
        )
        datas_emitidas.add(("etapa", dia))
    return blocos


def montar_calendario(ops: list[dict[str, Any]], nome: str) -> str:
    cabeca = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{PRODID}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{escape_ics_text(nome)}",
        "X-WR-TIMEZONE:America/Cuiaba",
    ]
    eventos: list[str] = []
    for op in ops:
        eventos.extend(eventos_da_oportunidade(op))
    corpo = "\r\n".join(fold_ics_line(l) for l in cabeca)
    if eventos:
        corpo += "\r\n" + "\r\n".join(eventos)
    corpo += "\r\nEND:VCALENDAR\r\n"
    return corpo


def url_webcal(rel_ics: str, site: str = SITE_PUBLICO) -> str:
    https = f"{site.rstrip('/')}/{rel_ics.lstrip('/')}"
    return https.replace("https:", "webcal:", 1)


def url_google_calendar(rel_ics: str, site: str = SITE_PUBLICO) -> str:
    return "https://calendar.google.com/calendar/r?cid=" + quote(url_webcal(rel_ics, site), safe="")


def validar_ics(texto: str) -> list[str]:
    """Retorna lista de problemas RFC 5545 encontrados."""
    erros: list[str] = []
    if not texto.endswith("\r\n"):
        erros.append("o arquivo deve terminar com CRLF")
    if "\n" in texto.replace("\r\n", ""):
        erros.append("há LF soltos; o calendário deve usar CRLF")
    if not texto.startswith("BEGIN:VCALENDAR"):
        erros.append("não começa com BEGIN:VCALENDAR")
    if "END:VCALENDAR" not in texto:
        erros.append("falta END:VCALENDAR")
    for i, linha in enumerate(texto.split("\r\n"), start=1):
        if len(linha.encode("utf-8")) > 75:
            erros.append(f"linha {i} excede 75 octetos sem dobrar: {linha[:40]!r}")
    uids = re.findall(r"(?m)^UID:(.+)$", texto.replace("\r\n ", ""))
    if len(uids) != len(set(uids)):
        erros.append("UIDs duplicados")
    return erros
