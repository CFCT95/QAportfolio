#!/usr/bin/env bash
# =============================================================================
# IMPR-1057: Limpieza, ejecución de tests (Reporte Académico + Rejillas).
# Conserva auth.json y user-agent.txt. Requiere sesión previa en HEADLESS.
# =============================================================================
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"
export BROWSER="${BROWSER:-firefox}"
export ENVIRONMENT="${ENVIRONMENT:-qa}"

# Preservar sesión
TMP_AUTH=""
TMP_UA=""
[ -f "evidencias/IMPR-1057/auth.json" ] && TMP_AUTH=$(mktemp) && cp "evidencias/IMPR-1057/auth.json" "$TMP_AUTH"
[ -f "evidencias/IMPR-1057/user-agent.txt" ] && TMP_UA=$(mktemp) && cp "evidencias/IMPR-1057/user-agent.txt" "$TMP_UA"

# Ruta absoluta del reporte para que siempre se genere en el mismo lugar
REPORT_HTML="${ROOT_DIR}/evidencias/reporte_IMPR-1057.html"

# Limpieza
rm -rf evidencias/IMPR-1057/profesor evidencias/IMPR-1057/fallos evidencias/IMPR-1057/screenshots
rm -f evidencias/reporte_IMPR-1057.html evidencias/reporte_final.html evidencias/reporte*.html
mkdir -p evidencias evidencias/IMPR-1057/profesor/sistema
[ -n "$TMP_AUTH" ] && cp "$TMP_AUTH" "evidencias/IMPR-1057/auth.json" && rm -f "$TMP_AUTH"
[ -n "$TMP_UA" ] && cp "$TMP_UA" "evidencias/IMPR-1057/user-agent.txt" && rm -f "$TMP_UA"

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

export HEADLESS="${HEADLESS:-true}"
echo ""
echo "IMPR-1057 — Tests (Reporte Académico + Rejillas)"
echo "  Reporte: $REPORT_HTML"
echo "  Evidencias: evidencias/IMPR-1057/profesor/[ciclo]/"
echo "  Modo: HEADLESS=$HEADLESS"
[ -f "evidencias/IMPR-1057/auth.json" ] && echo "  Sesión: auth.json presente" || echo "  Sesión: no hay auth.json (ejecute RUN_ME_FIRST.sh o setup_session.py)"
echo ""

"$PYTHON" -m pytest tests/test_matriz_profesor_completa.py -v -m impr_1057 --tb=short \
  --html="$REPORT_HTML" \
  --self-contained-html

EXIT=$?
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
exit $EXIT
