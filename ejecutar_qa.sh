#!/bin/bash
# Script para ejecutar las pruebas de QA Platform
# Ejecuta las 3 pruebas de verificación del ambiente QA

set +e

# Colores para la salida
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     ✅ PRUEBAS QA PLATFORM                               ║${NC}"
echo -e "${CYAN}║              iM-PROVE - Sistema de QA                   ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar que existe el entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  No se encontró el entorno virtual${NC}"
    echo "   Ejecuta primero: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activar entorno virtual
echo -e "${YELLOW}Activando entorno virtual...${NC}"
source venv/bin/activate

# Configurar variables para QA
export HEADLESS="True"
export ENVIRONMENT="qa"
export RELEASE_NAME="QA_$(date +%Y%m%d_%H%M%S)"

echo -e "${GREEN}Configuración:${NC}"
echo -e "   • Ambiente: ${CYAN}QA${NC}"
echo -e "   • Modo: ${CYAN}Headless${NC}"
echo ""

# Iniciar cronómetro
START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Ejecutando pruebas de QA Platform...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Ejecutar las pruebas de verificación QA
pytest tests/test_qa_verificacion.py \
    -v \
    --timeout=300 \
    --tb=short \
    --html=reports/report_qa.html \
    --self-contained-html \
    -k "qa" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas pueden haber fallado${NC}"
}

# Calcular tiempo de ejecución
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ Pruebas completadas${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Tiempo de ejecución: ${MINUTES}m ${SECONDS}s${NC}"
echo ""

# Mostrar información de screenshots
SCREENSHOT_COUNT=$(ls -1 reports/screenshots/qa_*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")

if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
    echo -e "${GREEN}Screenshots generados: ${SCREENSHOT_COUNT}${NC}"
    echo -e "${BLUE}Ubicación: reports/screenshots/${NC}"
    echo ""
fi

# Mostrar información del reporte
REPORTE_HTML="reports/report_qa.html"
if [ -f "$REPORTE_HTML" ]; then
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}📄 Reporte HTML generado${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${GREEN}Reporte: ${REPORTE_HTML}${NC}"
    echo ""
    echo -e "${GREEN}Para abrir el reporte:${NC}"
    echo -e "   ${CYAN}open ${REPORTE_HTML}${NC}"
    echo ""
    
    # Abrir reporte automáticamente si es posible
    if command -v open >/dev/null 2>&1; then
        echo -e "${GREEN}Abriendo reporte HTML...${NC}"
        open "$REPORTE_HTML"
    fi
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
fi

echo -e "${GREEN}✨ Proceso completado${NC}"
echo ""

