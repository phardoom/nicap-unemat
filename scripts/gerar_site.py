"""Gera páginas estáticas por câmpus/segmento e os feeds .ics do radar."""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ics import (  # noqa: E402
    SITE_PUBLICO,
    montar_calendario,
    url_google_calendar,
    url_webcal,
)

DADOS = ROOT / "data" / "oportunidades.json"
DIR_CAMPUS = ROOT / "campus"
DIR_SEGMENTO = ROOT / "segmento"
DIR_ICS = ROOT / "calendarios"


def slugify(texto: str) -> str:
    nfd = unicodedata.normalize("NFD", texto or "")
    sem = "".join(c for c in nfd if unicodedata.category(c) != "Mn")
    slug = re.sub(r"[^a-z0-9]+", "-", sem.lower())
    return slug.strip("-")


def html_escape(texto: str) -> str:
    return (
        str(texto or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def html_calendario(rel_ics: str) -> str:
    webcal = url_webcal(rel_ics)
    gcal = url_google_calendar(rel_ics)
    ics_https = f"{SITE_PUBLICO}/{rel_ics}"
    return (
        '<aside class="calendario-cta" aria-label="Assinar calendário de prazos">'
        '<div class="cta-row">'
        f'<a class="btn btn-primary" href="{html_escape(webcal)}">Assinar no calendário</a>'
        f'<a class="btn btn-secondary" href="{html_escape(gcal)}" rel="noopener noreferrer" target="_blank">Assinar no Google Agenda</a>'
        f'<a class="btn btn-ghost" href="{html_escape("../../" + rel_ics)}">Baixar .ics</a>'
        "</div>"
        '<p class="ajuda-calendario">O feed traz um evento de dia inteiro por prazo e por etapa com data, '
        "com lembrete 7 dias antes. No Apple Calendar e no Outlook, use «Assinar no calendário». "
        "No Google, use «Assinar no Google Agenda». O endereço webcal aponta para "
        f"<code>{html_escape(ics_https)}</code>.</p>"
        "</aside>"
    )


def html_calendario_raiz() -> str:
    rel = "calendarios/prazos.ics"
    webcal = url_webcal(rel)
    gcal = url_google_calendar(rel)
    ics_https = f"{SITE_PUBLICO}/{rel}"
    return (
        '<aside class="calendario-cta" id="calendario-cta" aria-label="Assinar calendário de prazos">'
        '<h2 class="section-title">Calendário de prazos</h2>'
        '<div class="cta-row">'
        f'<a class="btn btn-primary" href="{html_escape(webcal)}">Assinar no calendário</a>'
        f'<a class="btn btn-secondary" href="{html_escape(gcal)}" rel="noopener noreferrer" target="_blank">Assinar no Google Agenda</a>'
        f'<a class="btn btn-ghost" href="{html_escape(rel)}">Baixar .ics</a>'
        "</div>"
        '<p class="ajuda-calendario">Assine o feed geral de prazos do radar. Há também um calendário por câmpus '
        "e por segmento nas páginas correspondentes. Cada prazo vira um evento de dia inteiro, "
        "com lembrete 7 dias antes. No Apple Calendar e no Outlook, use «Assinar no calendário». "
        f"No Google, use «Assinar no Google Agenda». URL: <code>{html_escape(ics_https)}</code>.</p>"
        "</aside>"
    )


FONTE_GOOGLE = (
    "https://fonts.googleapis.com/css2?family=Source+Sans+3:ital,wght@0,400;0,600;0,700;1,400"
    "&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap"
)


def pagina_html(
    *,
    titulo: str,
    descricao: str,
    canonical: str,
    kicker: str,
    h1: str,
    lead: str,
    rel_ics: str,
    tipo: str,
    slug: str,
    nome: str,
) -> str:
    og_title = html_escape(titulo)
    og_desc = html_escape(descricao)
    og_url = html_escape(canonical)
    js_pagina = json.dumps(
        {"tipo": tipo, "slug": slug, "nome": nome, "ics": rel_ics},
        ensure_ascii=False,
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{og_title}</title>
  <meta name="description" content="{og_desc}">
  <link rel="canonical" href="{og_url}">
  <link rel="icon" href="../../assets/brasao-unemat.png" type="image/png">
  <link rel="apple-touch-icon" href="../../assets/brasao-unemat.png">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{og_desc}">
  <meta property="og:url" content="{og_url}">
  <meta property="og:image" content="{SITE_PUBLICO}/assets/brasao-unemat.png">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{FONTE_GOOGLE}" rel="stylesheet">
  <link rel="stylesheet" href="../../css/style.css">
  <script>
    (function () {{
      try {{
        var t = localStorage.getItem("nicap-tema");
        if (t === "escuro" || (!t && window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches)) {{
          document.documentElement.setAttribute("data-tema", "escuro");
        }}
      }} catch (e) {{}}
    }})();
  </script>
</head>
<body>
  <div data-nicap-header></div>
  <main id="conteudo" class="wrap">
    <nav aria-label="Migalha de pão">
      <ol class="migalha">
        <li><a href="../../index.html">Início</a></li>
        <li><a href="../../{tipo if tipo == "campus" else "segmentos"}.html">{"Câmpus" if tipo == "campus" else "Segmentos"}</a></li>
        <li aria-current="page">{html_escape(nome)}</li>
      </ol>
    </nav>
    <header class="page-head">
      <h1>{html_escape(h1)}</h1>
      <p>{html_escape(lead)}</p>
      <p class="contagem-filtro" id="contagem-filtro">Carregando oportunidades…</p>
    </header>
    {html_calendario(rel_ics)}
    <div id="lista-filtro" class="grid grid-2"></div>
    <p class="nota">Os selos «Verificado em» referem-se à última checagem na fonte oficial.</p>
  </main>
  <div data-nicap-footer></div>
  <script src="../../js/config.js"></script>
  <script>
    NICAP_CONFIG.BASE = "../..";
    NICAP_CONFIG.DATA_URL = "../../data/oportunidades.json";
    window.NICAP_PAGINA = {js_pagina};
  </script>
  <script src="../../js/nicap.js"></script>
  <script src="../../js/pagina-filtro.js"></script>
</body>
</html>
"""


def limpar_dir(pasta: Path) -> None:
    if pasta.exists():
        for item in pasta.rglob("*"):
            if item.is_file():
                item.unlink()
    pasta.mkdir(parents=True, exist_ok=True)


def gerar_paginas(dados: dict) -> None:
    limpar_dir(DIR_CAMPUS)
    limpar_dir(DIR_SEGMENTO)
    ops = dados.get("oportunidades") or []
    for campus in dados["metadados"]["campus"]:
        slug = slugify(campus["nome"])
        voc = ", ".join(campus.get("vocacoes") or [])
        lead = (
            f"Câmpus {campus['nome']} da UNEMAT. Vocações registradas no radar: {voc}."
            if voc
            else f"Câmpus {campus['nome']} da UNEMAT."
        )
        n = sum(1 for op in ops if campus["nome"] in (op.get("campus") or []))
        titulo = f"Câmpus {campus['nome']} — NICAP/UNEMAT"
        descricao = f"{lead} {n} oportunidade(s) aderente(s) neste radar."
        pasta = DIR_CAMPUS / slug
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "index.html").write_text(
            pagina_html(
                titulo=titulo,
                descricao=descricao,
                canonical=f"{SITE_PUBLICO}/campus/{slug}/",
                kicker="Câmpus da UNEMAT",
                h1=f"Câmpus {campus['nome']}",
                lead=lead,
                rel_ics=f"calendarios/campus-{slug}.ics",
                tipo="campus",
                slug=slug,
                nome=campus["nome"],
            ),
            encoding="utf-8",
        )
    for seg in dados["metadados"]["segmentos"]:
        slug = slugify(seg["nome"])
        lead = (
            f"Segmento estratégico {seg['numero']} do radar NICAP: {seg['nome']}. "
            "Classificação a partir dos metadados institucionais do radar."
        )
        n = sum(
            1
            for op in ops
            if any(s.get("numero") == seg["numero"] for s in (op.get("segmentos") or []))
        )
        titulo = f"{seg['numero']}. {seg['nome']} — NICAP/UNEMAT"
        descricao = f"{lead} {n} oportunidade(s) neste recorte."
        pasta = DIR_SEGMENTO / slug
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "index.html").write_text(
            pagina_html(
                titulo=titulo,
                descricao=descricao,
                canonical=f"{SITE_PUBLICO}/segmento/{slug}/",
                kicker="Segmento estratégico",
                h1=f"{seg['numero']}. {seg['nome']}",
                lead=lead,
                rel_ics=f"calendarios/segmento-{slug}.ics",
                tipo="segmento",
                slug=slug,
                nome=seg["nome"],
            ),
            encoding="utf-8",
        )


def gerar_calendarios(dados: dict) -> None:
    limpar_dir(DIR_ICS)
    ops = dados.get("oportunidades") or []
    (DIR_ICS / "prazos.ics").write_bytes(
        montar_calendario(ops, "NICAP UNEMAT — prazos").encode("utf-8")
    )
    for campus in dados["metadados"]["campus"]:
        slug = slugify(campus["nome"])
        recorte = [op for op in ops if campus["nome"] in (op.get("campus") or [])]
        (DIR_ICS / f"campus-{slug}.ics").write_bytes(
            montar_calendario(recorte, f"NICAP UNEMAT — câmpus {campus['nome']}").encode("utf-8")
        )
    for seg in dados["metadados"]["segmentos"]:
        slug = slugify(seg["nome"])
        recorte = [
            op
            for op in ops
            if any(s.get("numero") == seg["numero"] for s in (op.get("segmentos") or []))
        ]
        (DIR_ICS / f"segmento-{slug}.ics").write_bytes(
            montar_calendario(recorte, f"NICAP UNEMAT — {seg['nome']}").encode("utf-8")
        )


def main() -> None:
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    gerar_paginas(dados)
    gerar_calendarios(dados)
    n_c = len(list(DIR_CAMPUS.glob("*/index.html")))
    n_s = len(list(DIR_SEGMENTO.glob("*/index.html")))
    n_ics = len(list(DIR_ICS.glob("*.ics")))
    print(f"Gerado: {n_c} páginas de câmpus, {n_s} de segmento, {n_ics} feeds .ics")


if __name__ == "__main__":
    main()
