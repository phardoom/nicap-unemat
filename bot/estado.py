"""Estado dos inscritos, criptografado com AES-256-GCM.

A chave deriva do TELEGRAM_BOT_TOKEN. O blob pode ir a um branch público
(`bot-state`) sem expor chat IDs nem preferências em texto puro.
"""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

SAL = b"nicap-unemat-telegram-state-v1"
INFO = b"estado-inscritos"
PREFIXO = b"NIC1"
ESTADO_VAZIO: dict[str, Any] = {
    "offset": 0,
    "inscritos": {},
    "conhecidos": None,
}


def estado_inicial() -> dict[str, Any]:
    return deepcopy(ESTADO_VAZIO)


def chave_de_token(token: str) -> bytes:
    if not token:
        raise ValueError("token vazio")
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=SAL,
        info=INFO,
    ).derive(token.encode("utf-8"))


def criptografar(obj: dict[str, Any], token: str) -> bytes:
    nonce = os.urandom(12)
    texto = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ct = AESGCM(chave_de_token(token)).encrypt(nonce, texto, associated_data=PREFIXO)
    return PREFIXO + nonce + ct


def descriptografar(blob: bytes, token: str) -> dict[str, Any]:
    if not blob.startswith(PREFIXO):
        raise ValueError("estado criptografado em formato desconhecido")
    nonce = blob[len(PREFIXO) : len(PREFIXO) + 12]
    ct = blob[len(PREFIXO) + 12 :]
    texto = AESGCM(chave_de_token(token)).decrypt(nonce, ct, associated_data=PREFIXO)
    dados = json.loads(texto.decode("utf-8"))
    if "inscritos" not in dados:
        dados["inscritos"] = {}
    if "offset" not in dados:
        dados["offset"] = 0
    if "conhecidos" not in dados:
        dados["conhecidos"] = None
    return dados


def salvar_estado(caminho: Path, obj: dict[str, Any], token: str) -> None:
    caminho.write_bytes(criptografar(obj, token))


def carregar_estado(caminho: Path, token: str) -> dict[str, Any]:
    if not caminho.exists() or caminho.stat().st_size == 0:
        return estado_inicial()
    return descriptografar(caminho.read_bytes(), token)
