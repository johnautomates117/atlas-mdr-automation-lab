#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export ATLAS_API_BASE_URL="${ATLAS_API_BASE_URL:-http://localhost:8000}"

streamlit run apps/web/streamlit_app.py --server.port "${ATLAS_WEB_PORT:-8501}"

