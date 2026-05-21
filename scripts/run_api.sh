#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export ATLAS_DB_PATH="${ATLAS_DB_PATH:-./data/atlas.db}"
export ATLAS_PLAYBOOKS_PATH="${ATLAS_PLAYBOOKS_PATH:-./playbooks}"

uvicorn services.api.main:app --reload --host 0.0.0.0 --port "${ATLAS_API_PORT:-8000}"

