#!/usr/bin/env bash
# =============================================================================
# IMPR-1057: Evidencias solo con los dos módulos iniciales (Reporte Académico + Rejillas).
# Conserva auth.json y user-agent.txt. Requiere sesión previa en HEADLESS.
# Uso: ./scripts/ejecutar_IMPR-1057.sh   o   BROWSER=chromium ./scripts/ejecutar_IMPR-1057.sh
# =============================================================================
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"
# Chromium por defecto para que funcione sin instalar Firefox
export BROWSER="${BROWSER:-chromium}"
export ENVIRONMENT="${ENVIRONMENT:-qa}"

# Limpiar PLAYWRIGHT_BROWSERS_PATH si apunta a un caché temporal (p. ej. sandbox de Cursor)
# para que Playwright use la instalación real en ~/.cache/ms-playwright/
if [[ "${PLAYWRIGHT_BROWSERS_PATH:-}" == /var/folders/* || "${PLAYWRIGHT_BROWSERS_PATH:-}" == /tmp/* ]]; then
  unset PLAYWRIGHT_BROWSERS_PATH
fi

# Preservar sesión
TMP_AUTH=""
TMP_UA=""
[ -f "auth.json" ] && TMP_AUTH=$(mktemp) && cp "auth.json" "$TMP_AUTH"
[ -f "user-agent.txt" ] && TMP_UA=$(mktemp) && cp "user-agent.txt" "$TMP_UA"

# Ruta absoluta del reporte para que siempre se genere en el mismo lugar
REPORT_HTML="${ROOT_DIR}/evidencias/reporte_IMPR-1057.html"

# Limpieza
rm -rf evidencias/IMPR-1057/profesor evidencias/IMPR-1057/fallos evidencias/IMPR-1057/screenshots
rm -f evidencias/reporte_IMPR-1057.html evidencias/reporte_final.html evidencias/reporte*.html
mkdir -p evidencias evidencias/IMPR-1057/profesor/sistema
[ -n "$TMP_AUTH" ] && cp "$TMP_AUTH" "auth.json" && rm -f "$TMP_AUTH"
[ -n "$TMP_UA" ] && cp "$TMP_UA" "user-agent.txt" && rm -f "$TMP_UA"

# Python
if [ -f "$ROOT_DIR/.venv/bin/activate" ]; then source "$ROOT_DIR/.venv/bin/activate"
elif [ -f "$ROOT_DIR/venv/bin/activate" ]; then source "$ROOT_DIR/venv/bin/activate"
fi
PYTHON="${VIRTUAL_ENV:+$VIRTUAL_ENV/bin/python}"
PYTHON="${PYTHON:-$ROOT_DIR/.venv/bin/python}"
[ -x "$PYTHON" ] || PYTHON="${ROOT_DIR}/venv/bin/python"
[ -x "$PYTHON" ] || PYTHON="python3"
if [[ "$PYTHON" == */* ]]; then
  PIP="${PYTHON%/python}/pip"
  [ -x "$PIP" ] 2>/dev/null || PIP="pip3"
else
  PIP="pip3"
fi

# Dependencias
if ! "$PYTHON" -c "import pytest" 2>/dev/null; then
  "$PIP" install -q -r requirements.txt
fi
if ! "$PYTHON" -c "import playwright" 2>/dev/null; then
  "$PIP" install -q playwright
  "$PYTHON" -m playwright install chromium 2>/dev/null || true
  "$PYTHON" -m playwright install firefox 2>/dev/null || true
fi
# Si usamos Chromium, verificar con Python si el ejecutable existe antes de instalar.
# Esto evita el cuelgue por lockfile en entornos sandbox (Cursor) cuando Chromium ya está instalado.
if [ "${BROWSER:-chromium}" = "chromium" ]; then
  CHROMIUM_EXEC=$("$PYTHON" -c "
from playwright.sync_api import sync_playwright
try:
    with sync_playwright() as p:
        print(p.chromium.executable_path)
except Exception as e:
    print('')
" 2>/dev/null || echo "")
  if [ -n "$CHROMIUM_EXEC" ] && [ -f "$CHROMIUM_EXEC" ]; then
    echo "      Chromium ya instalado: $CHROMIUM_EXEC"
  else
    echo "      Instalando Chromium..."
    "$PYTHON" -m playwright install chromium 2>/dev/null || true
  fi
fi

export HEADLESS="${HEADLESS:-true}"
# false = usar auth.json si existe (bypass); true = login completo en headless
export IMPR_1057_HEADLESS_FRESH_LOGIN="${IMPR_1057_HEADLESS_FRESH_LOGIN:-false}"
echo ""
echo "IMPR-1057 — Evidencias (Reporte Académico + Rejillas, solo 2 módulos)"
echo "  Reporte: $REPORT_HTML"
echo "  Evidencias: evidencias/IMPR-1057/profesor/[ciclo]/"
echo "  Modo: HEADLESS=$HEADLESS"
[ -f "auth.json" ] && echo "  Sesión: auth.json presente" || echo "  Sesión: no hay auth.json (ejecute RUN_ME_FIRST.sh o setup_session.py)"
echo ""

BROWSER_NAME="${BROWSER:-chromium}"
# --browser elige el motor; no usar -k para no deseleccionar el único test parametrizado
EXIT=0
"$PYTHON" -m pytest tests/test_matriz_profesor_completa.py -v -m impr_1057 --tb=short \
  --browser="$BROWSER_NAME" \
  --html="$REPORT_HTML" \
  --self-contained-html \
  || EXIT=$?
echo ""
if [ $EXIT -eq 0 ]; then
  echo "OK — Archivos generados:"
  [ -f "$REPORT_HTML" ] && echo "   $REPORT_HTML"
  find evidencias/IMPR-1057 -type f \( -name "*.png" -o -name "*.json" -o -name "*.txt" \) 2>/dev/null | sed 's/^/   /'
else
  echo "Fallo en tests. Revisar evidencias/IMPR-1057/profesor/sistema/ y reporte_IMPR-1057.html"
fi
# Abrir el reporte HTML al finalizar (si existe) para que siempre salga al terminar la prueba
if [ -f "$REPORT_HTML" ]; then
  if command -v open >/dev/null 2>&1; then
    open "$REPORT_HTML"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$REPORT_HTML"
  else
    echo "  Abrir manualmente: $REPORT_HTML"
  fi
fi

# ─── Notificación Google Chat ─────────────────────────────────────────────────
if [ -n "${GOOGLE_CHAT_WEBHOOK_URL:-}" ]; then
  RUN_TS=$(date -u +"%Y-%m-%d_%Hh%Mm")
  ENV_UPPER=$(echo "$ENVIRONMENT" | tr '[:lower:]' '[:upper:]')
  if [ $EXIT -eq 0 ]; then
    STATUS="✅ IMPR-1057 — PASSED ($ENV_UPPER)"
  else
    STATUS="❌ IMPR-1057 — FAILED ($ENV_UPPER)"
  fi
  
  S3_LINK=""
  if [ -n "${S3_BUCKET_NAME:-}" ]; then
    S3_LINK="\nEvidencias S3: https://s3.console.aws.amazon.com/s3/buckets/${S3_BUCKET_NAME}?prefix=reports/${ENVIRONMENT}/IMPR_1057/${RUN_TS}/"
  fi
  
  PAYLOAD=$(cat <<EOF
{
  "text": "${STATUS}\nMódulos verificados: Reporte Académico + Rejillas\nAmbiente: ${ENV_UPPER}${S3_LINK}"
}
EOF
)
  curl -s -X POST -H "Content-Type: application/json" -d "$PAYLOAD" "$GOOGLE_CHAT_WEBHOOK_URL" > /dev/null
  echo "  Notificación enviada a Google Chat."
fi

exit $EXIT
