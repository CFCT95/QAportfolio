#!/bin/bash
# Script RÁPIDO para demostración (2-4 minutos)
# Ejecuta solo las pruebas esenciales: smoke + critical
# Uso: ./ejecutar_quick.sh [ambiente]

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

# Ambiente (por defecto PRO)
ENVIRONMENT="${1:-pro}"

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     ⚡ PRUEBAS RÁPIDAS - DEMOSTRACIÓN                    ║${NC}"
echo -e "${CYAN}║              iM-PROVE - Sistema de QA                   ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar entorno
if [ ! -f "pytest.ini" ]; then
    echo -e "${RED}❌ Error: No se encontró pytest.ini${NC}"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Error: No se encontró el entorno virtual${NC}"
    echo "   Ejecuta primero: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activar entorno virtual
echo -e "${YELLOW}📦 Activando entorno virtual...${NC}"
source venv/bin/activate

# Exportar ambiente
export ENVIRONMENT="$ENVIRONMENT"
export RELEASE_NAME="Quick_Demo_$(date +%Y%m%d)"

# Crear directorio de evidencias
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ENVIRONMENT_UPPER=$(echo "$ENVIRONMENT" | tr '[:lower:]' '[:upper:]')
QUICK_DIR="QUICK_${ENVIRONMENT_UPPER}_${TIMESTAMP}"
mkdir -p "${QUICK_DIR}/screenshots"

echo -e "${GREEN}📁 Directorio: ${QUICK_DIR}${NC}"
echo ""

# Mostrar qué se va a probar
echo -e "${BLUE}📋 PRUEBAS RÁPIDAS (Solo esenciales):${NC}"
echo -e "   ✅ Accesibilidad de Platform"
echo -e "   ✅ Accesibilidad de Backoffice"
echo -e "   ✅ Login en Platform (1 usuario)"
echo -e "   ✅ Login en Backoffice (1 usuario)"
echo ""
echo -e "${YELLOW}⏱️  Tiempo estimado: 2-4 minutos${NC}"
echo ""

# Ejecutar solo pruebas smoke + critical
echo -e "${BLUE}🚀 Iniciando pruebas rápidas...${NC}"
echo ""
START_TIME=$(date +%s)

# Seleccionar marcador según el ambiente
if [ "$ENVIRONMENT" == "qa" ]; then
    MARKER="smoke and critical and qa"
    PREFIX="QUICK_QA"
else
    MARKER="smoke and critical and production"
    PREFIX="QUICK_PRO"
fi

pytest tests/ -v -m "${MARKER}" \
    --timeout=120 \
    --html="${QUICK_DIR}/${PREFIX}_Reporte.html" \
    --self-contained-html \
    --tb=short \
    -k "not (test_todos_los_reportes or test_todas_las_secciones)" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas fallaron${NC}"
}

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

# Copiar screenshots
if [ -d "reports/screenshots" ] && [ "$(ls -A reports/screenshots 2>/dev/null)" ]; then
    echo -e "${YELLOW}📸 Organizando screenshots...${NC}"
    cp reports/screenshots/*.png "${QUICK_DIR}/screenshots/" 2>/dev/null || true
    rm -rf reports/screenshots/*.png
fi

# Analizar resultados
REPORTE_HTML="${QUICK_DIR}/${PREFIX}_Reporte.html"

# Extraer estadísticas del reporte HTML
if [ -f "$REPORTE_HTML" ]; then
    PASSED=$(grep -o '<span class="passed">[0-9]* Passed' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    FAILED=$(grep -o '<span class="failed">[0-9]* Failed' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    ERROR=$(grep -o '<span class="error">[0-9]* Error' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    SKIPPED=$(grep -o '<span class="skipped">[0-9]* Skipped' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    TOTAL=$((PASSED + FAILED + ERROR + SKIPPED))
else
    PASSED=0
    FAILED=0
    ERROR=0
    SKIPPED=0
    TOTAL=0
fi

# Función para mostrar dashboard visual
mostrar_dashboard_quick() {
    local passed=$1
    local failed=$2
    local error=$3
    local skipped=$4
    local total=$5
    local minutos=$6
    local segundos=$7
    local quick_dir=$8
    local reporte_html=$9
    local prefix=${10}
    
    # Calcular porcentajes
    if [ "$total" -gt 0 ]; then
        local passed_pct=$((passed * 100 / total))
        local failed_pct=$((failed * 100 / total))
    else
        local passed_pct=0
        local failed_pct=0
    fi
    
    # Contar screenshots (OK y FAIL por separado)
    local screenshot_count=0
    local ok_screenshots=0
    local fail_screenshots=0
    if [ -d "${quick_dir}/screenshots" ]; then
        screenshot_count=$(ls -1 "${quick_dir}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
        ok_screenshots=$(ls -1 "${quick_dir}/screenshots"/OK_*.png 2>/dev/null | wc -l | tr -d ' ')
        fail_screenshots=$(ls -1 "${quick_dir}/screenshots"/FAIL_*.png 2>/dev/null | wc -l | tr -d ' ')
    fi
    
    clear
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${NC}  ${GREEN}⚡ PRUEBAS RÁPIDAS COMPLETADAS - iM-PROVE${NC}              ${CYAN}║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    local env_upper=$(echo "$ENVIRONMENT" | tr '[:lower:]' '[:upper:]')
    echo -e "${YELLOW}🌍 Ambiente:${NC} ${env_upper}"
    echo -e "${YELLOW}⏱️  Duración:${NC} ${minutos}m ${segundos}s"
    echo -e "${YELLOW}📁 Directorio:${NC} ${quick_dir}"
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📊 RESULTADOS${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    # Barra de progreso visual
    local passed_bars=$((passed_pct / 2))
    local passed_bar=""
    for ((i=0; i<passed_bars; i++)); do passed_bar="${passed_bar}█"; done
    echo -e "  ${GREEN}✅ Passed:${NC} ${GREEN}${passed}${NC} (${passed_pct}%) ${passed_bar}"
    
    local failed_bars=$((failed_pct / 2))
    local failed_bar=""
    for ((i=0; i<failed_bars; i++)); do failed_bar="${failed_bar}█"; done
    if [ "$failed" -gt 0 ]; then
        echo -e "  ${YELLOW}❌ Failed:${NC} ${YELLOW}${failed}${NC} (${failed_pct}%) ${failed_bar}"
    else
        echo -e "  ${GREEN}❌ Failed:${NC} ${failed} (${failed_pct}%) ${failed_bar}"
    fi
    
    echo ""
    echo -e "  ${BLUE}📊 Total:${NC} ${total} pruebas ejecutadas"
    echo ""
    
    # Información de archivos
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📁 ARCHIVOS GENERADOS${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    if [ -f "$reporte_html" ]; then
        local reporte_size=$(du -h "$reporte_html" | cut -f1)
        echo -e "  ${GREEN}📄 Reporte HTML:${NC} ${prefix}_Reporte.html (${reporte_size})"
    fi
    
    if [ "$screenshot_count" -gt 0 ]; then
        echo -e "  ${GREEN}📸 Screenshots:${NC} ${screenshot_count} capturas totales"
        if [ "$ok_screenshots" -gt 0 ]; then
            echo -e "     ${GREEN}✅ Exitosos:${NC} ${ok_screenshots} (OK_*.png)"
        fi
        if [ "$fail_screenshots" -gt 0 ]; then
            echo -e "     ${YELLOW}❌ Fallidos:${NC} ${fail_screenshots} (FAIL_*.png)"
        fi
        echo -e "     ${BLUE}📁 Ubicación:${NC} ${quick_dir}/screenshots/"
    else
        echo -e "  ${BLUE}📸 Screenshots:${NC} No se generaron"
    fi
    
    echo ""
    
    # Mensaje de éxito
    if [ "$failed" -eq 0 ] && [ "$error" -eq 0 ]; then
        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${GREEN}✅ ¡TODAS LAS PRUEBAS RÁPIDAS PASARON!${NC}"
        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
    fi
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

# Mostrar dashboard
if [ -f "$REPORTE_HTML" ]; then
    mostrar_dashboard_quick "$PASSED" "$FAILED" "$ERROR" "$SKIPPED" "$TOTAL" "$MINUTES" "$SECONDS" "$QUICK_DIR" "$REPORTE_HTML" "$PREFIX"
    
    # Abrir reporte HTML automáticamente
    echo -e "${GREEN}🚀 Abriendo reporte HTML en el navegador...${NC}"
    sleep 1
    if command -v open >/dev/null 2>&1; then
        open "$REPORTE_HTML"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$REPORTE_HTML"
    else
        echo -e "${YELLOW}⚠️  No se pudo abrir automáticamente. Abre manualmente:${NC}"
        echo "   $REPORTE_HTML"
    fi
    
    # Abrir carpeta de screenshots automáticamente si hay screenshots
    SCREENSHOT_COUNT=$(ls -1 "${QUICK_DIR}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
        echo -e "${GREEN}📸 Abriendo carpeta de screenshots...${NC}"
        sleep 1
        if command -v open >/dev/null 2>&1; then
            open "${QUICK_DIR}/screenshots"
        elif command -v xdg-open >/dev/null 2>&1; then
            xdg-open "${QUICK_DIR}/screenshots"
        fi
    fi
    
    # Abrir carpeta principal para ver todo junto
    echo -e "${GREEN}📁 Abriendo carpeta de evidencias...${NC}"
    sleep 1
    if command -v open >/dev/null 2>&1; then
        open "${QUICK_DIR}"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "${QUICK_DIR}"
    fi
    echo ""
    
    # Comandos útiles
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}📋 COMANDOS ÚTILES${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "  ${YELLOW}Ver reporte:${NC}"
    echo -e "    open ${QUICK_DIR}/${PREFIX}_Reporte.html"
    echo ""
    
    # Mostrar información de screenshots si existen
    SCREENSHOT_COUNT=$(ls -1 "${QUICK_DIR}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
        OK_COUNT=$(ls -1 "${QUICK_DIR}/screenshots"/OK_*.png 2>/dev/null | wc -l | tr -d ' ')
        FAIL_COUNT=$(ls -1 "${QUICK_DIR}/screenshots"/FAIL_*.png 2>/dev/null | wc -l | tr -d ' ')
        echo -e "  ${YELLOW}Ver screenshots:${NC}"
        echo -e "    open ${QUICK_DIR}/screenshots"
        echo ""
        if [ "$OK_COUNT" -gt 0 ] && [ "$OK_COUNT" -le 5 ]; then
            echo -e "  ${GREEN}📸 Screenshots exitosos (${OK_COUNT}):${NC}"
            ls -1 "${QUICK_DIR}/screenshots"/OK_*.png 2>/dev/null | sed 's|.*/||' | sed 's/^/    - /' || true
            echo ""
        fi
        if [ "$FAIL_COUNT" -gt 0 ] && [ "$FAIL_COUNT" -le 5 ]; then
            echo -e "  ${YELLOW}📸 Screenshots de fallos (${FAIL_COUNT}):${NC}"
            ls -1 "${QUICK_DIR}/screenshots"/FAIL_*.png 2>/dev/null | sed 's|.*/||' | sed 's/^/    - /' || true
            echo ""
        fi
    fi
    
    echo -e "  ${YELLOW}Abrir carpeta completa:${NC}"
    echo -e "    open ${QUICK_DIR}"
    echo ""
    
    # Subir a S3 si está configurado
    # Cargar variables de entorno desde .env si existe
    if [ -f ".env" ]; then
        export $(grep -v '^#' .env | xargs)
    fi
    
    if [ -n "$S3_BUCKET_NAME" ] && [ -n "$AWS_ACCESS_KEY_ID" ] && [ -n "$AWS_SECRET_ACCESS_KEY" ]; then
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${GREEN}☁️  SUBIENDO A S3 BUCKET${NC}"
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
        
        python3 upload_to_s3.py "${QUICK_DIR}" "Quick_Demo_$(date +%Y%m%d)" "${ENVIRONMENT}" 2>&1 | while IFS= read -r line; do
            echo -e "   ${line}"
        done
        
        if [ -f "${QUICK_DIR}/s3_urls.txt" ]; then
            echo ""
            echo -e "${GREEN}✅ URLs de S3 guardadas en: ${QUICK_DIR}/s3_urls.txt${NC}"
        fi
        echo ""
    else
        echo -e "${YELLOW}ℹ️  S3 no configurado (opcional). Para habilitar, ver CONFIGURACION_S3.md${NC}"
        echo ""
    fi
    
    echo -e "${GREEN}✨ Listo para mostrar${NC}"
    echo ""
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
    echo ""
fi

