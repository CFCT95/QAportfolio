#!/bin/bash
# Script para ejecutar las 3 pruebas de verificación de QA

set +e  # No fallar si hay errores

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     ✅ VERIFICACIÓN DE QA - 3 PRUEBAS                    ║${NC}"
echo -e "${CYAN}║              iM-PROVE - Sistema de QA                   ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Activar entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Error: No se encontró el entorno virtual${NC}"
    exit 1
fi

echo -e "${YELLOW}📦 Activando entorno virtual...${NC}"
source venv/bin/activate

# Configurar variables para QA
export HEADLESS="True"
export ENVIRONMENT="qa"
export RELEASE_NAME="QA_VERIFICACION_$(date +%Y%m%d_%H%M%S)"

echo -e "${GREEN}✅ Configuración:${NC}"
echo -e "   • Ambiente: ${CYAN}QA${NC}"
echo -e "   • HEADLESS: ${GREEN}True${NC}"
echo -e "   • Release: ${CYAN}${RELEASE_NAME}${NC}"
echo ""

START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🚀 EJECUTANDO 3 PRUEBAS DE VERIFICACIÓN QA${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Ejecutar las 3 pruebas de verificación
pytest tests/test_qa_verificacion.py \
    -v \
    --timeout=300 \
    --tb=short \
    --html=reports/report_qa_verificacion.html \
    --self-contained-html \
    -k "qa" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas pueden haber fallado, pero continuando...${NC}"
}

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ VERIFICACIÓN COMPLETADA${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}⏱️  Duración: ${MINUTES}m ${SECONDS}s${NC}"
echo ""

# Mostrar screenshots generados
SCREENSHOT_COUNT=$(ls -1 reports/screenshots/qa_*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")

if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
    echo -e "${GREEN}📸 Screenshots de QA generados: ${SCREENSHOT_COUNT}${NC}"
    echo ""
    
    # Mostrar screenshots por prueba
    for i in 01 02 03; do
        QA_SCREENSHOTS=$(ls -1 reports/screenshots/qa_${i}_*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
        if [ "$QA_SCREENSHOTS" -gt 0 ]; then
            echo -e "${GREEN}   Prueba QA ${i}: ${QA_SCREENSHOTS} screenshots${NC}"
        fi
    done
    echo ""
    echo -e "${BLUE}📁 Ubicación: reports/screenshots/${NC}"
    echo ""
fi

# Mostrar reporte HTML
REPORTE_HTML="reports/report_qa_verificacion.html"
if [ -f "$REPORTE_HTML" ]; then
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}📄 REPORTE HTML GENERADO${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${GREEN}✅ Reporte: ${REPORTE_HTML}${NC}"
    echo ""
    echo -e "${GREEN}💡 Para abrir el reporte:${NC}"
    echo -e "   ${CYAN}open ${REPORTE_HTML}${NC}"
    echo ""
    
    # Abrir reporte automáticamente
    if command -v open >/dev/null 2>&1; then
        echo -e "${GREEN}🚀 Abriendo reporte HTML automáticamente...${NC}"
        open "$REPORTE_HTML"
    fi
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
fi

echo -e "${GREEN}✨ Verificación de QA completada${NC}"
echo ""

