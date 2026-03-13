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
# Asegurar Chromium (verificar con Python antes de instalar para evitar cuelgue por lockfile en sandbox)
echo "      Asegurando navegador Chromium..."
CHROMIUM_EXEC=$("$PYTHON" -c "
from playwright.sync_api import sync_playwright
try:
    with sync_playwright() as p:
        print(p.chromium.executable_path)
except Exception:
    print('')
" 2>/dev/null || echo "")
if [ -n "$CHROMIUM_EXEC" ] && [ -f "$CHROMIUM_EXEC" ]; then
  echo "      Chromium ya instalado: $CHROMIUM_EXEC"
else
  echo "      Instalando Chromium..."
  "$PYTHON" -m playwright install chromium 2>/dev/null || true
fi
echo "      OK ($PYTHON)."
echo ""

# --- 3. Sesión (auth.json) ---
echo "[3/4] Sesión (setup_session.py)..."
AUTH_FILE="evidencias/IMPR-1057/auth.json"
AUTH_MAX_AGE_SECONDS=14400  # 4 horas; después la sesión Django expira server-side
NEED_SETUP=1
if [ -f "$AUTH_FILE" ]; then
  SIZE=$(wc -c < "$AUTH_FILE" 2>/dev/null || echo "0")
  if [ "${SIZE:-0}" -ge 1024 ]; then
    # Verificar antigüedad del archivo (macOS: stat -f %m; Linux: stat -c %Y)
    AUTH_MTIME=$(stat -f %m "$AUTH_FILE" 2>/dev/null || stat -c %Y "$AUTH_FILE" 2>/dev/null || echo 0)
    NOW=$(date +%s)
    AUTH_AGE=$(( NOW - AUTH_MTIME ))
    if [ "$AUTH_AGE" -gt "$AUTH_MAX_AGE_SECONDS" ]; then
      echo "      auth.json antiguo ($(( AUTH_AGE / 3600 ))h). Regenerando para evitar expiración de sesión..."
      rm -f "$AUTH_FILE"
    else
      NEED_SETUP=0
      echo "      auth.json válido (${SIZE} bytes, $(( AUTH_AGE / 60 ))min). Omitiendo setup."
    fi
  fi
fi
if [ "$NEED_SETUP" -eq 1 ]; then
  # En Fargate / CI (HEADLESS=true) sin display no hay GUI. Advertir y continuar.
  # Localmente, setup_session.py intentará auto-login con las credenciales de config/settings.py
  if [ "${HEADLESS:-false}" = "true" ] && [ "${CI:-}" = "1" ]; then
    echo "      Modo CI/Fargate (HEADLESS=true + CI=1): sin GUI disponible."
    echo "      El test intentará auto-login. Asegúrese que PASSWORD_CRISTIAN esté como secreto ECS."
  else
    echo "      Ejecutando setup_session.py (login automático o manual)..."
    if ! "$PYTHON" scripts/setup_session.py; then
      echo ""
      echo "      ERROR: setup_session falló o timeout. Ejecute de nuevo y complete el login."
      exit 1
    fi
  fi
fi
echo ""

# --- 4. Validación y tests ---
echo "[4/4] Validación y tests..."
if [ ! -f "$AUTH_FILE" ]; then
  if [ "${CI:-}" = "1" ] || [ "${HEADLESS:-false}" = "true" ]; then
    echo "      AVISO: No existe auth.json. El test intentará auto-login con credenciales."
  else
    echo "      ERROR: No existe $AUTH_FILE tras setup_session. Ejecute de nuevo."
    exit 1
  fi
else
  SIZE=$(wc -c < "$AUTH_FILE")
  if [ "${SIZE:-0}" -lt 1024 ]; then
    echo "      ERROR: auth.json < 1KB (inválido)."
    exit 1
  fi
  echo "      auth.json OK (${SIZE} bytes). Ejecutando tests (HEADLESS=true)..."
fi
echo ""
export HEADLESS=true
exec ./scripts/ejecutar_IMPR-1057.sh
