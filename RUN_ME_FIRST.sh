#!/usr/bin/env bash
# =============================================================================
# IMPR-1057 — Orquestación punta a punta (limpieza → sesión → tests)
# Uso: ./RUN_ME_FIRST.sh
# =============================================================================
set -e
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"
# Chromium por defecto para que funcione sin instalar Firefox
export BROWSER="${BROWSER:-chromium}"
export ENVIRONMENT="${ENVIRONMENT:-qa}"

# Limpiar PLAYWRIGHT_BROWSERS_PATH si apunta a caché temporal (sandbox de Cursor o /tmp)
# para que Playwright use la instalación real en ~/.cache/ms-playwright/
if [[ "${PLAYWRIGHT_BROWSERS_PATH:-}" == /var/folders/* || "${PLAYWRIGHT_BROWSERS_PATH:-}" == /tmp/* ]]; then
  unset PLAYWRIGHT_BROWSERS_PATH
fi

# Resolver Python (venv o python3; no usar 'python' que puede no existir)
_resolve_python() {
  if [ -n "${VIRTUAL_ENV:-}" ] && [ -x "${VIRTUAL_ENV}/bin/python" ]; then
    echo "${VIRTUAL_ENV}/bin/python"
    return
  fi
  if [ -x "$ROOT_DIR/.venv/bin/python" ]; then
    echo "$ROOT_DIR/.venv/bin/python"
    return
  fi
  if [ -x "$ROOT_DIR/venv/bin/python" ]; then
    echo "$ROOT_DIR/venv/bin/python"
    return
  fi
  command -v python3 2>/dev/null || echo "python3"
}

echo ""
echo "================================================================================
  IMPR-1057 — ORQUESTACIÓN PUNTA A PUNTA
================================================================================"
echo ""
# --- 1. Limpieza ---
echo "[1/4] Limpieza de artefactos..."
rm -rf evidencias/IMPR-1057/profesor evidencias/IMPR-1057/fallos evidencias/IMPR-1057/screenshots
rm -f evidencias/reporte_IMPR-1057.html evidencias/reporte_final.html evidencias/reporte*.html
mkdir -p evidencias/IMPR-1057/profesor/sistema
if ! touch evidencias/IMPR-1057/.write_test 2>/dev/null; then
  echo "      ERROR: Sin permisos de escritura en evidencias/IMPR-1057/"
  exit 1
fi
rm -f evidencias/IMPR-1057/.write_test
if [ -f "evidencias/IMPR-1057/auth.json" ]; then
  SIZE=$(wc -c < "evidencias/IMPR-1057/auth.json" 2>/dev/null || echo "0")
  if [ "${SIZE:-0}" -lt 1024 ]; then
    rm -f evidencias/IMPR-1057/auth.json
    echo "      auth.json eliminado (< 1KB)."
  else
    echo "      auth.json existente (${SIZE} bytes)."
  fi
fi
echo "      OK."
echo ""

# --- 2. Dependencias ---
echo "[2/4] Dependencias..."
if [ -f "$ROOT_DIR/.venv/bin/activate" ]; then
  source "$ROOT_DIR/.venv/bin/activate"
elif [ -f "$ROOT_DIR/venv/bin/activate" ]; then
  source "$ROOT_DIR/venv/bin/activate"
fi
PYTHON="$(_resolve_python)"
if [[ "$PYTHON" == */* ]]; then
  PIP="${PYTHON%/python}/pip"
  [ -x "$PIP" ] 2>/dev/null || PIP="pip3"
else
  PIP="pip3"
fi
if ! "$PYTHON" -c "import pytest" 2>/dev/null; then
  echo "      Instalando requirements.txt..."
  "$PIP" install -q -r requirements.txt
fi
if ! "$PYTHON" -c "import playwright" 2>/dev/null; then
  echo "      Instalando Playwright..."
  "$PIP" install -q playwright
fi
# Asegurar Chromium (navegador por defecto para IMPR-1057)
echo "      Asegurando navegador Chromium..."
"$PYTHON" -m playwright install chromium 2>/dev/null || true
echo "      OK ($PYTHON)."
echo ""

# --- 3. Sesión (auth.json) ---
echo "[3/4] Sesión (setup_session.py)..."
AUTH_FILE="evidencias/IMPR-1057/auth.json"
NEED_SETUP=1
if [ -f "$AUTH_FILE" ]; then
  SIZE=$(wc -c < "$AUTH_FILE" 2>/dev/null || echo "0")
  if [ "${SIZE:-0}" -ge 1024 ]; then
    NEED_SETUP=0
    echo "      auth.json válido (${SIZE} bytes). Omitiendo setup."
  fi
fi
if [ "$NEED_SETUP" -eq 1 ]; then
  echo "      Abriendo navegador: inicie sesión manualmente."
  if ! "$PYTHON" scripts/setup_session.py; then
    echo ""
    echo "      ERROR: setup_session falló o timeout. Ejecute de nuevo y complete el login."
    exit 1
  fi
fi
echo ""

# --- 4. Validación y tests ---
echo "[4/4] Validación y tests..."
if [ ! -f "$AUTH_FILE" ]; then
  echo "      ERROR: No existe $AUTH_FILE"
  exit 1
fi
SIZE=$(wc -c < "$AUTH_FILE")
if [ "${SIZE:-0}" -lt 1024 ]; then
  echo "      ERROR: auth.json < 1KB (inválido)."
  exit 1
fi
echo "      auth.json OK (${SIZE} bytes). Ejecutando tests (HEADLESS=true)..."
echo ""
export HEADLESS=true
exec ./scripts/ejecutar_IMPR-1057.sh
