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
| Fontes, portais temáticos (por bloco) e lacunas | `fontes.html` |
| Newsletter (listmonk) e link do Telegram | `newsletter.html` |

O bot do Telegram está em [t.me/NicapUnemat_bot](https://t.me/NicapUnemat_bot) (@NicapUnemat_bot).

## Rodar localmente

Na raiz do repositório:

```bash
python3 scripts/servir.py --porta 8080
```

Abra [http://127.0.0.1:8080/](http://127.0.0.1:8080/). O JSON é lido pelo navegador; não use `file://` (o `fetch` é bloqueado). O script também devolve `404.html` para caminhos inexistentes (o `python3 -m http.server` não faz isso; no GitHub Pages o `404.html` vale automaticamente).

Testes do digest, do JSON e do bot:

```bash
python3 -m unittest discover -s tests -v
python3 -m bot --dry-run
```

Gerar rascunhos da newsletter:

```bash
python3 scripts/gerar_digest.py --saida drafts/
python3 scripts/gerar_digest.py --tag campus-caceres
```

Cole o Markdown correspondente numa **campanha do listmonk** e envie à lista certa (`Geral – todas as oportunidades`, um segmento ou um câmpus). Os identificadores (`segmento-pesquisa-cientifica`, `campus-caceres`) batem com as 30 listas em [`data/listmonk-lists.json`](data/listmonk-lists.json). Não use a API autenticada do listmonk a partir deste repositório.

## Atualizar os dados

1. Edite ou substitua `data/oportunidades.json` (mantenha `metadados`, `oportunidades` e `descartadas`).
2. Confira `metadados.data_referencia` e as `contagens`.
3. Não invente editais nem valores: só o que estiver no JSON aparece no site.
4. Rode os testes e, se quiser, `python3 scripts/gerar_digest.py`.
5. Faça commit na `main` (ou via pull request). O workflow publica o site.

## Newsletter (listmonk)

O formulário em `newsletter.html` faz `POST` público para `https://nicap.srv1910845.hstgr.cloud/api/public/subscription` com `{"email","name","list_uuids"}`. A lista **Geral** entra sempre; segmentos e câmpus são opcionais. O CORS já libera `https://phardoom.github.io`. Não há token no site.

O opt-in é duplo: a mensagem de sucesso pede para confirmar pelo e-mail. O SMTP do listmonk ainda pode não estar configurado — nesse caso o endpoint grava o inscrito e responde 500; o site mostra um aviso e aponta o formulário alternativo [`/subscription/form`](https://nicap.srv1910845.hstgr.cloud/subscription/form). Em `127.0.0.1` o CORS do listmonk não libera o POST (só `https://phardoom.github.io`); use o site publicado ou o formulário do listmonk para testar de verdade.

UUIDs das 30 listas (1 geral, 16 segmentos, 13 câmpus): [`data/listmonk-lists.json`](data/listmonk-lists.json). São identificadores públicos da inscrição, não credenciais. Não coloque senha SMTP, token de API nem chave de admin neste repositório.

Para enviar o digest: gere os Markdown com `python3 scripts/gerar_digest.py`, crie uma campanha no listmonk, cole o recorte e dispare para a lista correspondente.

## Ativar o GitHub Pages

O workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) usa `actions/configure-pages`, `actions/upload-pages-artifact` e `actions/deploy-pages`, disparado na branch `main`.

Se a publicação não começar sozinha, ou se o primeiro run falhar em *Setup Pages* com `Get Pages site failed`:

1. Abra **Settings → Pages**.
2. Em **Build and deployment → Source**, escolha **GitHub Actions**.
3. Em **Actions**, reexecute o workflow *Deploy static content to Pages* (ou faça um push na `main`).

O `GITHUB_TOKEN` do Actions não consegue criar o site de Pages; essa escolha em Settings precisa ser feita uma vez.

URL esperada: `https://phardoom.github.io/nicap-unemat/`.

## Bot do Telegram (@NicapUnemat_bot)

O bot **não tem servidor próprio**. A cada **10 minutos** (cron `*/10 * * * *`), e também quando `data/oportunidades.json` muda na `main`, o workflow [`.github/workflows/telegram-bot.yml`](.github/workflows/telegram-bot.yml) chama `getUpdates`, responde aos comandos e envia novidades/lembretes. O atraso máximo de um `/start` é portanto cerca de 10 minutos.

Comandos: `/start`, `/segmentos`, `/campus`, `/prazos`, `/radar`, `/parar`, `/ajuda`. Sem preferência, a pessoa recebe tudo; com segmentos e/ou câmpus, só o que combinar. Itens já enviados não são reenviados. Lembretes saem quando o prazo entra nos 7 dias ou no dia do encerramento (fuso `America/Cuiaba`).

O estado dos inscritos (chat IDs, preferências, o que já foi enviado) fica **criptografado** (AES-256-GCM, chave derivada do token) no branch `bot-state` (`state.enc`). Esse branch é público, mas o conteúdo não está em texto puro. Não commite `*.enc` na `main`. Os logs do Actions só imprimem contagens, nunca chat IDs.

### Passos manuais (dono do repositório)

1. No [@BotFather](https://t.me/BotFather), copie o token de `@NicapUnemat_bot`. **Nunca** cole o token no código, no README nem em issue.
2. No GitHub: **Settings → Secrets and variables → Actions → New repository secret**
   - Nome: `TELEGRAM_BOT_TOKEN`
   - Valor: o token do BotFather
3. Permissão para o workflow gravar o branch `bot-state`: **Settings → Actions → General → Workflow permissions → Read and write permissions** (e salvar). Sem isso o ciclo roda, mas o estado não persiste.
4. **Actions → Bot Telegram NICAP → Run workflow** uma vez (`workflow_dispatch`). O cron só passa a valer depois que o Actions já rodou no repositório.
5. No BotFather, opcional: *Edit Bot → Edit Commands*:

```
start - começar a receber o radar
segmentos - escolher segmentos de interesse
campus - escolher câmpus
prazos - prazos mais urgentes
radar - abrir o site público
parar - encerrar a inscrição
ajuda - lista de comandos
```

6. Abra [t.me/NicapUnemat_bot](https://t.me/NicapUnemat_bot), envie `/start` e aguarde o próximo ciclo (até 10 minutos, ou dispare o workflow de novo).

Teste local (o token fica só no ambiente da sua máquina):

```bash
export TELEGRAM_BOT_TOKEN="…"   # não grave isso em arquivo do repositório
python3 -m bot --once --estado /tmp/nicap-telegram-state.enc
```

Se o secret não existir, o workflow imprime um aviso e sai 0 (o site continua no ar). Depois de cadastrar o token, reexecute o workflow.

## Identidade visual

Cores institucionais da UNEMAT (manual de identidade): verde Pantone 349 C (`#1C4C0D`), azul-marinho da bandeira de Mato Grosso e amarelo Pantone 116 C (`#FFCB05`). O site é HTML, CSS e JavaScript puros, sem dependências pesadas.
