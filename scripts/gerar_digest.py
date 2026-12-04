#!/usr/bin/env python3
"""Gera rascunhos Markdown do digest NICAP por lista, a partir do JSON.

Uso:
  python3 scripts/gerar_digest.py
  python3 scripts/gerar_digest.py --json data/oportunidades.json --saida drafts/
  python3 scripts/gerar_digest.py --tag campus-caceres

Cole cada arquivo numa campanha do listmonk e envie à lista correspondente
(Geral, um segmento ou um câmpus). Os identificadores (`segmento-pesquisa-cientifica`,
`campus-caceres`) batem com as 30 listas em `data/listmonk-lists.json`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import unicodedata
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

FUSO_PADRAO = ZoneInfo("America/Cuiaba")
DIAS_PROXIMO = 7


def slugify(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    ascii_txt = "".join(ch for ch in normalizado if not unicodedata.combining(ch))
    limpo = []
    for ch in ascii_txt.lower():
        if ch.isalnum():
            limpo.append(ch)
        else:
            limpo.append("-")
    slug = "".join(limpo)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")


def tag_segmento(nome: str) -> str:
    return f"segmento-{slugify(nome)}"


def tag_campus(nome: str) -> str:
    return f"campus-{slugify(nome)}"


def parse_prazo(prazo: str | None, agora: dt.datetime | None = None) -> dt.datetime | None:
    if not prazo:
        return None
    if len(prazo) == 10 and prazo[4] == "-" and prazo[7] == "-":
        ano, mes, dia = (int(p) for p in prazo.split("-"))
        return dt.datetime(ano, mes, dia, 23, 59, 59, tzinfo=FUSO_PADRAO)
    valor = dt.datetime.fromisoformat(prazo)
    if valor.tzinfo is None:
        valor = valor.replace(tzinfo=FUSO_PADRAO)
    return valor


def classificar_prazo(
    prazo: str | None,
    agora: dt.datetime,
    fluxo_continuo: bool = False,
) -> dict[str, Any]:
    if fluxo_continuo:
        return {
            "chave": "continuo",
            "rotulo": "Fluxo contínuo",
            "urgente": False,
            "encerrado": False,
            "dias": None,
        }
    data = parse_prazo(prazo, agora)
    if data is None:
        return {
            "chave": "sem_prazo",
            "rotulo": "Sem prazo informado",
            "urgente": False,
            "encerrado": False,
            "dias": None,
        }
    if data < agora:
        return {
            "chave": "encerrado",
            "rotulo": "Prazo encerrado",
            "urgente": False,
            "encerrado": True,
            "dias": 0,
        }
    dia_agora = agora.astimezone(FUSO_PADRAO).date()
    dia_prazo = data.astimezone(FUSO_PADRAO).date()
    if dia_agora == dia_prazo:
        return {
            "chave": "hoje",
            "rotulo": "Encerra hoje",
            "urgente": True,
            "encerrado": False,
            "dias": 0,
        }
    dias = (dia_prazo - dia_agora).days
    if dias <= DIAS_PROXIMO:
        unidade = "dia" if dias == 1 else "dias"
        return {
            "chave": "proximo",
            "rotulo": f"Encerra em {dias} {unidade}",
            "urgente": True,
            "encerrado": False,
            "dias": dias,
        }
    return {
        "chave": "aberto",
        "rotulo": f"Aberto · {dias} dias",
        "urgente": False,
        "encerrado": False,
        "dias": dias,
    }


def _ordenar(oportunidades: list[dict[str, Any]], agora: dt.datetime) -> list[dict[str, Any]]:
    def chave(op: dict[str, Any]) -> tuple:
        if op.get("fluxo_continuo"):
            return (2, dt.datetime.max.replace(tzinfo=agora.tzinfo))
        data = parse_prazo(op.get("prazo"), agora)
        if data is None:
            return (1, dt.datetime.max.replace(tzinfo=agora.tzinfo))
        return (0, data)

    return sorted(oportunidades, key=chave)


def _bloco_oportunidade(op: dict[str, Any], agora: dt.datetime) -> str:
    prazo = classificar_prazo(op.get("prazo"), agora, bool(op.get("fluxo_continuo")))
    status = op.get("status_verificacao") or "verificado"
    status_txt = "a confirmar" if status == "a_confirmar" else "verificado"
    segmentos = ", ".join(s["nome"] for s in op.get("segmentos") or [])
    campus = op.get("campus") or []
    if not campus:
        campus_txt = "—"
    elif len(campus) >= 13:
        campus_txt = "Todos os câmpus"
    else:
        campus_txt = ", ".join(campus)
    linhas = [
        f"### {op['titulo']}",
        "",
        f"- **Órgão:** {op.get('orgao', '—')}",
        f"- **Grupo de fonte:** {op.get('grupo_fonte', '—')}",
        f"- **Prazo:** {op.get('prazo_texto') or op.get('prazo') or 'não informado'} ({prazo['rotulo']})",
        f"- **Valor:** {op.get('valor_texto') or 'não publicado neste radar'}",
        f"- **Prioridade NICAP:** {op.get('prioridade', '—')}",
        f"- **Verificação:** {status_txt}",
        f"- **Segmentos:** {segmentos or '—'}",
        f"- **Câmpus:** {campus_txt}",
        f"- **Elegibilidade:** {op.get('elegibilidade', '—')}",
        f"- **Link oficial:** {op.get('link_oficial', '')}",
        "",
        op.get("resumo") or "",
        "",
    ]
    return "\n".join(linhas).rstrip() + "\n"


def _cabecalho(titulo: str, tag: str | None, dados: dict[str, Any], agora: dt.datetime, n: int) -> str:
    meta = dados["metadados"]
    data_ref = meta.get("data_referencia", "")
    linhas = [
        f"# {titulo}",
        "",
        f"*Digest gerado em {agora.strftime('%d/%m/%Y %H:%M')} ({agora.tzinfo}). "
        f"Radar de referência: {data_ref}. Fonte: data/oportunidades.json.*",
        "",
    ]
    if tag:
        linhas.append(
            f"**Lista listmonk:** cole este recorte numa campanha e envie à lista `{tag}`."
        )
        linhas.append("")
    linhas.append(f"{n} oportunidade(s) neste recorte.")
    linhas.append("")
    linhas.append(
        "Itens marcados como **a confirmar** ainda precisam de checagem na fonte oficial. "
        "Prazos abaixo usam a data/hora de geração deste arquivo."
    )
    linhas.append("")
    return "\n".join(linhas)


def gerar_digests(
    dados: dict[str, Any],
    saida: Path,
    agora: dt.datetime,
    apenas_tag: str | None = None,
) -> list[Path]:
    saida.mkdir(parents=True, exist_ok=True)
    oportunidades = list(dados.get("oportunidades") or [])
    escritos: list[Path] = []

    def gravar(nome: str, titulo: str, tag: str | None, recorte: list[dict[str, Any]]) -> None:
        if apenas_tag and nome.removesuffix(".md") != apenas_tag and nome != "digest-geral.md":
            return
        if apenas_tag and apenas_tag != "digest-geral" and nome == "digest-geral.md":
            return
        recorte = _ordenar(recorte, agora)
        corpo = [_cabecalho(titulo, tag, dados, agora, len(recorte))]
        if not recorte:
            corpo.append("_Nenhuma oportunidade neste recorte._\n")
        else:
            corpo.extend(_bloco_oportunidade(op, agora) for op in recorte)
        caminho = saida / nome
        caminho.write_text("\n".join(corpo).strip() + "\n", encoding="utf-8")
        escritos.append(caminho)

    gravar(
        "digest-geral.md",
        "Digest geral — radar NICAP/UNEMAT",
        None,
        oportunidades,
    )
    for seg in dados["metadados"]["segmentos"]:
        tag = tag_segmento(seg["nome"])
        recorte = [
            op
            for op in oportunidades
            if any(s["nome"] == seg["nome"] for s in op.get("segmentos") or [])
        ]
        gravar(f"{tag}.md", f"Digest · {seg['nome']}", tag, recorte)
    for campus in dados["metadados"]["campus"]:
        tag = tag_campus(campus["nome"])
        recorte = [op for op in oportunidades if campus["nome"] in (op.get("campus") or [])]
        gravar(f"{tag}.md", f"Digest · Câmpus {campus['nome']}", tag, recorte)
    return escritos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gera rascunhos Markdown do digest NICAP para colar numa campanha do listmonk."
    )
    parser.add_argument(
        "--json",
        default=str(Path(__file__).resolve().parents[1] / "data" / "oportunidades.json"),
        help="Caminho do JSON de oportunidades.",
    )
    parser.add_argument(
        "--saida",
        default=str(Path(__file__).resolve().parents[1] / "drafts"),
        help="Pasta de saída dos arquivos .md.",
    )
    parser.add_argument(
        "--tag",
        default=None,
        help="Gera só um recorte (ex.: campus-caceres, segmento-saude ou digest-geral).",
    )
    parser.add_argument(
        "--agora",
        default=None,
        help="Data/hora ISO de referência (padrão: agora em America/Cuiaba).",
    )
    args = parser.parse_args(argv)
    caminho = Path(args.json)
    if not caminho.exists():
        print(f"Arquivo não encontrado: {caminho}", file=sys.stderr)
        return 1
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if args.agora:
        agora = dt.datetime.fromisoformat(args.agora)
        if agora.tzinfo is None:
            agora = agora.replace(tzinfo=FUSO_PADRAO)
    else:
        agora = dt.datetime.now(FUSO_PADRAO)
    arquivos = gerar_digests(dados, Path(args.saida), agora, apenas_tag=args.tag)
    for path in arquivos:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
