"""Contratos visuais do portal institucional NICAP."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestPortalInstitucional(unittest.TestCase):
    def test_navegacao_principal(self):
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        for rotulo in (
            'label: "Início"',
            'label: "Oportunidades"',
            'label: "Prazos/Agenda"',
            'label: "Câmpus"',
            'label: "Segmentos"',
            'label: "Fontes"',
            'label: "Sobre"',
        ):
            self.assertIn(rotulo, nicap)
        self.assertIn("gov-bar", nicap)
        self.assertIn("busca-site", nicap)
        self.assertIn("nav-toggle", nicap)
        self.assertIn("footer-colunas", nicap)
        self.assertTrue((ROOT / "sobre.html").is_file())

    def test_home_sem_carrossel_com_indicadores(self):
        inicio = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("faixa-cards", inicio)
        self.assertIn("Prazos que vencem em breve", inicio)
        self.assertIn('id="vence-em-breve" class="grid', inicio)
        self.assertIn("indicadores", inicio)
        self.assertIn("oportunidades abertas", inicio)
        self.assertIn("prazos nos próximos 7 dias", inicio)
        self.assertIn("fontes monitoradas", inicio)
        self.assertIn("última atualização", inicio)
        self.assertNotIn("hero-marca", inicio)
        self.assertNotIn('family=Inter', inicio)
        self.assertIn("Source+Sans+3", inicio)

    def test_cards_e_botoes(self):
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
        self.assertIn("Faltam", nicap)
        self.assertIn("acoes-agenda", nicap)
        self.assertIn("data-ver-mais", nicap)
        self.assertIn("svgIcone", nicap)
        self.assertIn("Adicionar ao Google Agenda", nicap)
        self.assertIn("Baixar .ics deste prazo", nicap)
        self.assertIn("--toque: 2.75rem", css)
        self.assertIn("min-height: var(--toque)", css)
        self.assertIn(".btn-primary", css)
        self.assertIn(".btn-secondary", css)
        self.assertIn(".btn-ghost", css)
        self.assertIn("Source Sans 3", css)
        self.assertNotIn("faixa-cards", css)
        self.assertNotIn("Inter", css)

    def test_paginas_internas_com_migalha(self):
        for nome in ("radar.html", "fontes.html", "campus.html", "segmentos.html", "sobre.html"):
            html = (ROOT / nome).read_text(encoding="utf-8")
            self.assertIn("Migalha de pão", html, nome)
            self.assertIn("class=\"migalha\"", html, nome)
            self.assertIn("brasao-unemat.png", html, nome)
            self.assertIn("Source+Sans+3", html, nome)

    def test_sem_rotulo_fonte_json(self):
        textos = [
            (ROOT / "index.html").read_text(encoding="utf-8"),
            (ROOT / "js" / "nicap.js").read_text(encoding="utf-8"),
            (ROOT / "scripts" / "gerar_site.py").read_text(encoding="utf-8"),
        ]
        campus = ROOT / "campus" / "caceres" / "index.html"
        if campus.is_file():
            textos.append(campus.read_text(encoding="utf-8"))
        for texto in textos:
            self.assertNotIn("Fonte: data/oportunidades.json", texto)
            self.assertNotIn("Lista filtrada a partir de", texto)

    def test_credito_rodape(self):
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        self.assertIn("Desenvolvido por Me. Raphael Monteiro Pires - Agente Universitário", nicap)
        self.assertIn("t.me/NicapUnemat_bot", nicap)
        self.assertNotIn('label: "Newsletter"', nicap)

    def test_filtros_nao_estouram_sidebar(self):
        css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
        self.assertIn("*,\n*::before,\n*::after { box-sizing: border-box; }", css)
        self.assertIn(".filters input,\n.filters select", css)
        bloco = css.split(".filters input,")[1].split(".resultado-meta")[0]
        self.assertIn("box-sizing: border-box", bloco)
        self.assertIn("width: 100%", bloco)
        self.assertIn("max-width: 100%", bloco)
        self.assertIn("min-width: 0", bloco)
        self.assertIn("grid-template-columns: minmax(0, 16.5rem) minmax(0, 1fr)", css)
        self.assertIn("@media (max-width: 1024px)", css)
        self.assertNotIn("min-height: 22.5rem", css)
        self.assertIn("flex-wrap: wrap", css)

    def test_botao_tema_icone_sol_lua(self):
        nicap = (ROOT / "js" / "nicap.js").read_text(encoding="utf-8")
        css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
        self.assertIn("sun-and-moon", nicap)
        self.assertIn("mascara-lua-tema", nicap)
        self.assertIn("htmlIconeTema", nicap)
        self.assertIn("Ativar tema escuro", nicap)
        self.assertIn("Ativar tema claro", nicap)
        self.assertIn("aria-live", nicap)
        self.assertNotIn('btn.textContent', nicap)
        self.assertNotIn("Tema escuro", nicap)
        self.assertNotIn("Tema claro", nicap)
        self.assertIn(".sun-and-moon", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("cubic-bezier", css)
        self.assertIn("scale(1.75)", css)
        self.assertIn("rotate(-25deg)", css)


if __name__ == "__main__":
    unittest.main()
