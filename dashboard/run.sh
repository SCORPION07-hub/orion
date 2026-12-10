#!/usr/bin/env bash
# Central de Controle Visual do ORION — somente leitura.
# Uso: ./dashboard/run.sh  (a partir de qualquer diretório)
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"
exec "$REPO_ROOT/.venv/bin/streamlit" run dashboard/app.py \
  --server.port 8501 --server.address localhost
