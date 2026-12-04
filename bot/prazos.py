"""Reexporta a classificação de prazos do gerador de digest."""

from __future__ import annotations

import importlib.util
from pathlib import Path

_CAMINHO = Path(__file__).resolve().parents[1] / "scripts" / "gerar_digest.py"
_spec = importlib.util.spec_from_file_location("nicap_gerar_digest", _CAMINHO)
_mod = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_mod)

classificar_prazo = _mod.classificar_prazo
parse_prazo = _mod.parse_prazo
FUSO_PADRAO = _mod.FUSO_PADRAO
DIAS_PROXIMO = _mod.DIAS_PROXIMO
