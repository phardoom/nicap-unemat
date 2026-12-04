"""Comandos e callbacks do bot, sem I/O de rede."""

from __future__ import annotations

from typing import Any

from bot.filtros import combina_preferencias, oportunidades_urgentes
from bot.formatadores import formatar_oportunidade
from bot.prazos import classificar_prazo

SITE_PADRAO = "https://phardoom.github.io/nicap-unemat/"
AJUDA = (
    "Comandos:\n"
    "/start — começar a receber o radar\n"
    "/segmentos — escolher segmentos de interesse\n"
    "/campus — escolher câmpus\n"
    "/prazos — prazos mais urgentes (conforme suas escolhas)\n"
    "/radar — abrir o site público\n"
    "/parar — encerrar a inscrição\n"
    "/ajuda — esta lista\n\n"
    "Sem segmentos nem câmpus escolhidos, você recebe tudo. "
    "Com escolhas, só o que combinar com elas."
)


def _chat_id(update: dict[str, Any]) -> int | None:
    if "callback_query" in update:
        cb = update["callback_query"]
        if cb.get("message", {}).get("chat", {}).get("id") is not None:
            return cb["message"]["chat"]["id"]
        if cb.get("from", {}).get("id") is not None:
            return cb["from"]["id"]
    msg = update.get("message") or {}
    chat = msg.get("chat") or {}
    if "id" in chat:
        return chat["id"]
    return None


def _garantir(estado: dict[str, Any], chat_id: int) -> dict[str, Any]:
    chave = str(chat_id)
    if chave not in estado["inscritos"]:
        estado["inscritos"][chave] = {
            "segmentos": [],
            "campus": [],
            "enviados": [],
            "lembretes": {},
        }
    return estado["inscritos"][chave]


def _saida(chat_id: int, texto: str, teclado: dict | None = None) -> dict[str, Any]:
    item: dict[str, Any] = {"chat_id": chat_id, "texto": texto, "parse_mode": "HTML"}
    if teclado:
        item["teclado"] = teclado
    return item


def _teclado_segmentos(dados: dict[str, Any], prefs: dict[str, Any]) -> dict[str, Any]:
    escolhidos = set(prefs.get("segmentos") or [])
    linhas = []
    fila: list[dict[str, str]] = []
    for seg in dados["metadados"]["segmentos"]:
        marca = "✓ " if seg["numero"] in escolhidos else ""
        fila.append(
            {"text": f"{marca}{seg['numero']}. {seg['nome']}", "callback_data": f"seg:{seg['numero']}"}
        )
        if len(fila) == 2:
            linhas.append(fila)
            fila = []
    if fila:
        linhas.append(fila)
    linhas.append([{"text": "Receber todos os segmentos", "callback_data": "seg:limpar"}])
    return {"inline_keyboard": linhas}


def _teclado_campus(dados: dict[str, Any], prefs: dict[str, Any]) -> dict[str, Any]:
    escolhidos = set(prefs.get("campus") or [])
    linhas = []
    for i, campus in enumerate(dados["metadados"]["campus"]):
        marca = "✓ " if campus["nome"] in escolhidos else ""
        linhas.append(
            [{"text": f"{marca}{campus['nome']}", "callback_data": f"cam:{i}"}]
        )
    linhas.append([{"text": "Receber todos os câmpus", "callback_data": "cam:limpar"}])
    return {"inline_keyboard": linhas}


def _texto_prefs(prefs: dict[str, Any], dados: dict[str, Any]) -> str:
    segs = prefs.get("segmentos") or []
    campus = prefs.get("campus") or []
    nomes_seg = {s["numero"]: s["nome"] for s in dados["metadados"]["segmentos"]}
    if not segs and not campus:
        return "Agora você recebe todas as oportunidades do radar."
    partes = []
    if segs:
        partes.append("Segmentos: " + ", ".join(nomes_seg.get(n, str(n)) for n in segs))
    else:
        partes.append("Segmentos: todos")
    if campus:
        partes.append("Câmpus: " + ", ".join(campus))
    else:
        partes.append("Câmpus: todos")
    return "\n".join(partes)


def processar_update(
    update: dict[str, Any],
    estado: dict[str, Any],
    dados: dict[str, Any],
    agora,
    site: str = SITE_PADRAO,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if "callback_query" in update:
        return _processar_callback(update, estado, dados, agora, site)

    msg = update.get("message") or {}
    texto = (msg.get("text") or "").strip()
    chat_id = _chat_id(update)
    if chat_id is None or not texto:
        return estado, []
    comando = texto.split()[0].split("@")[0].lower()
    return _comando(comando, chat_id, estado, dados, agora, site)


def _comando(
    comando: str,
    chat_id: int,
    estado: dict[str, Any],
    dados: dict[str, Any],
    agora,
    site: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if comando in ("/start", "/ajuda"):
        prefs = _garantir(estado, chat_id)
        if comando == "/start":
            for op in oportunidades_urgentes(dados.get("oportunidades") or [], agora):
                nivel = classificar_prazo(op.get("prazo"), agora, bool(op.get("fluxo_continuo")))["chave"]
                prefs.setdefault("lembretes", {}).setdefault(op["id"], [])
                if nivel not in prefs["lembretes"][op["id"]]:
                    prefs["lembretes"][op["id"]].append(nivel)
        texto = (
            "Olá. Eu sou o bot do NICAP (UNEMAT) e envio o radar de financiamento externo.\n\n"
            + AJUDA
        )
        return estado, [_saida(chat_id, texto)]

    if comando == "/parar":
        estado["inscritos"].pop(str(chat_id), None)
        return estado, [_saida(chat_id, "Inscrição encerrada. Para voltar, envie /start.")]

    if comando == "/radar":
        _garantir(estado, chat_id)
        return estado, [
            _saida(
                chat_id,
                f"Radar público do NICAP:\n{site}\nRadar filtrável: {site.rstrip('/')}/radar.html",
            )
        ]

    if comando == "/segmentos":
        prefs = _garantir(estado, chat_id)
        return estado, [
            _saida(
                chat_id,
                "Toque para ligar ou desligar um segmento.\n" + _texto_prefs(prefs, dados),
                _teclado_segmentos(dados, prefs),
            )
        ]

    if comando == "/campus":
        prefs = _garantir(estado, chat_id)
        return estado, [
            _saida(
                chat_id,
                "Toque para ligar ou desligar um câmpus.\n" + _texto_prefs(prefs, dados),
                _teclado_campus(dados, prefs),
            )
        ]

    if comando == "/prazos":
        prefs = _garantir(estado, chat_id)
        urgentes = [
            op
            for op in oportunidades_urgentes(dados.get("oportunidades") or [], agora)
            if combina_preferencias(op, prefs)
        ]
        if not urgentes:
            return estado, [_saida(chat_id, "Nenhum prazo urgente no recorte das suas preferências.")]
        saidas = [
            _saida(chat_id, formatar_oportunidade(op, agora, prefixo="Prazo próximo"))
            for op in urgentes[:8]
        ]
        return estado, saidas

    _garantir(estado, chat_id)
    return estado, [_saida(chat_id, "Não reconheci o comando.\n\n" + AJUDA)]


def _processar_callback(
    update: dict[str, Any],
    estado: dict[str, Any],
    dados: dict[str, Any],
    agora,
    site: str,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    cb = update["callback_query"]
    chat_id = _chat_id(update)
    if chat_id is None:
        return estado, []
    data = cb.get("data") or ""
    prefs = _garantir(estado, chat_id)
    if data.startswith("seg:"):
        resto = data.split(":", 1)[1]
        if resto == "limpar":
            prefs["segmentos"] = []
        else:
            numero = int(resto)
            atual = list(prefs.get("segmentos") or [])
            if numero in atual:
                atual.remove(numero)
            else:
                atual.append(numero)
            prefs["segmentos"] = sorted(atual)
        saidas = [
            _saida(
                chat_id,
                "Segmentos atualizados.\n" + _texto_prefs(prefs, dados),
                _teclado_segmentos(dados, prefs),
            )
        ]
        saidas[0]["callback_query_id"] = cb.get("id")
        return estado, saidas
    if data.startswith("cam:"):
        resto = data.split(":", 1)[1]
        nomes = [c["nome"] for c in dados["metadados"]["campus"]]
        if resto == "limpar":
            prefs["campus"] = []
        else:
            nome = nomes[int(resto)]
            atual = list(prefs.get("campus") or [])
            if nome in atual:
                atual.remove(nome)
            else:
                atual.append(nome)
            prefs["campus"] = atual
        saidas = [
            _saida(
                chat_id,
                "Câmpus atualizados.\n" + _texto_prefs(prefs, dados),
                _teclado_campus(dados, prefs),
            )
        ]
        saidas[0]["callback_query_id"] = cb.get("id")
        return estado, saidas
    return estado, []
