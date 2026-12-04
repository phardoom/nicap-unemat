#!/usr/bin/env bash
# Lê ou grava state.enc no branch bot-state, sem misturar com a main.
set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
MODO="${1:?uso: persistir_estado.sh baixar|gravar CAMINHO}"
ARQ="${2:?caminho do state.enc}"
cd "$RAIZ"

baixar() {
  if git fetch origin bot-state:refs/remotes/origin/bot-state >/dev/null 2>&1; then
    git show origin/bot-state:state.enc > "$ARQ" 2>/dev/null || true
  fi
}

gravar() {
  if [[ ! -f "$ARQ" ]]; then
    echo "sem arquivo de estado para gravar" >&2
    exit 1
  fi
  WT="$(mktemp -d)"
  rmdir "$WT"
  cleanup() { git worktree remove --force "$WT" >/dev/null 2>&1 || rm -rf "$WT"; }
  trap cleanup EXIT

  if git fetch origin bot-state:refs/remotes/origin/bot-state >/dev/null 2>&1; then
    git worktree add --detach "$WT" origin/bot-state >/dev/null
    git -C "$WT" checkout -B bot-state >/dev/null
  else
    git worktree add --detach "$WT" HEAD >/dev/null
    git -C "$WT" checkout --orphan bot-state >/dev/null
    git -C "$WT" rm -r -f --quiet . >/dev/null 2>&1 || true
  fi

  cp "$ARQ" "$WT/state.enc"
  cat > "$WT/README.md" <<'MD'
Estado criptografado (AES-256-GCM) dos inscritos do bot NICAP.
Não contém chat IDs nem preferências em texto puro. Não edite este arquivo.
MD
  git -C "$WT" add state.enc README.md
  if git -C "$WT" diff --cached --quiet; then
    exit 0
  fi
  git -C "$WT" config user.email "github-actions[bot]@users.noreply.github.com"
  git -C "$WT" config user.name "github-actions[bot]"
  git -C "$WT" commit -m "chore: atualiza estado criptografado do bot" >/dev/null
  git -C "$WT" push origin HEAD:bot-state
}

case "$MODO" in
  baixar) baixar ;;
  gravar) gravar ;;
  *) echo "modo inválido" >&2; exit 1 ;;
esac
