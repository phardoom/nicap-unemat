# NICAP — Núcleo de Inteligência e Captação de Recursos da UNEMAT

Site público estático do NICAP (Universidade do Estado de Mato Grosso). Publicação prevista em **[https://phardoom.github.io/nicap-unemat/](https://phardoom.github.io/nicap-unemat/)**.

Todo o conteúdo está em português do Brasil. As oportunidades, valores, prazos, segmentos, câmpus, fontes, portais e lacunas vêm **somente** de [`data/oportunidades.json`](data/oportunidades.json). Atualizar o radar, na prática, é trocar esse arquivo.

## Páginas

| Página | Arquivo |
| --- | --- |
| Início (missão, prazos urgentes, data da atualização) | `index.html` |
| Radar filtrável e pesquisável | `radar.html` |
| Segmentos estratégicos | `segmentos.html` |
| Câmpus e vocações | `campus.html` |
| Fontes, portais monitorados e lacunas | `fontes.html` |
| Newsletter (Buttondown) e link do Telegram | `newsletter.html` |

O bot do Telegram está em [t.me/NicapUnemat_bot](https://t.me/NicapUnemat_bot) (ainda **em breve**).

## Rodar localmente

Na raiz do repositório:

```bash
python3 scripts/servir.py --porta 8080
```

Abra [http://127.0.0.1:8080/](http://127.0.0.1:8080/). O JSON é lido pelo navegador; não use `file://` (o `fetch` é bloqueado). O script também devolve `404.html` para caminhos inexistentes (o `python3 -m http.server` não faz isso; no GitHub Pages o `404.html` vale automaticamente).

Testes do digest e do JSON:

```bash
python3 -m unittest discover -s tests -v
```

Gerar rascunhos da newsletter:

```bash
python3 scripts/gerar_digest.py --saida drafts/
python3 scripts/gerar_digest.py --tag campus-caceres
```

Cole o Markdown correspondente no Buttondown. As tags coincidem com as do formulário (`segmento-pesquisa-cientifica`, `campus-caceres`, etc.).

## Atualizar os dados

1. Edite ou substitua `data/oportunidades.json` (mantenha `metadados`, `oportunidades` e `descartadas`).
2. Confira `metadados.data_referencia` e as `contagens`.
3. Não invente editais nem valores: só o que estiver no JSON aparece no site.
4. Rode os testes e, se quiser, `python3 scripts/gerar_digest.py`.
5. Faça commit na `main` (ou via pull request). O workflow publica o site.

## Configurar o Buttondown

O username ainda não existe. Há **um único ponto de configuração**:

```js
// js/config.js
window.NICAP_CONFIG = {
  BUTTONDOWN_USERNAME: "NICAP_BUTTONDOWN_USERNAME",
  ...
};
```

1. Crie a newsletter em [buttondown.com](https://buttondown.com).
2. Troque `NICAP_BUTTONDOWN_USERNAME` pelo username (o trecho depois de `https://buttondown.com/`).
3. O formulário usa o embed oficial `https://buttondown.com/api/emails/embed-subscribe/<USERNAME>`, com `email`, `embed=1` e um ou mais campos `tag`.
4. Enquanto o placeholder permanecer, o envio fica bloqueado no site para não criar cadastros inválidos.

Não coloque tokens, chaves de API nem senhas neste repositório. A inscrição é um POST HTML do próprio Buttondown.

## Ativar o GitHub Pages

O workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) usa `actions/configure-pages`, `actions/upload-pages-artifact` e `actions/deploy-pages`, disparado na branch `main`.

Se a publicação não começar sozinha, ou se o primeiro run falhar em *Setup Pages* com `Get Pages site failed`:

1. Abra **Settings → Pages**.
2. Em **Build and deployment → Source**, escolha **GitHub Actions**.
3. Em **Actions**, reexecute o workflow *Deploy static content to Pages* (ou faça um push na `main`).

O `GITHUB_TOKEN` do Actions não consegue criar o site de Pages; essa escolha em Settings precisa ser feita uma vez.

URL esperada: `https://phardoom.github.io/nicap-unemat/`.

## Identidade visual

Cores institucionais da UNEMAT (manual de identidade): verde Pantone 349 C (`#1C4C0D`), azul-marinho da bandeira de Mato Grosso e amarelo Pantone 116 C (`#FFCB05`). O site é HTML, CSS e JavaScript puros, sem dependências pesadas.
