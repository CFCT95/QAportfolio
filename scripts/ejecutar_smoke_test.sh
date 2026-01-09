#!/bin/bash
# Script para ejecutar Smoke Test Definitivo
# Prueba exhaustiva de los 3 perfiles clave antes de entrega oficial

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🔥 SMOKE TEST DEFINITIVO - PRE ENTREGA              ║${NC}"
echo -e "${CYAN}║              iM-PROVE - QA Platform                    ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ No se encontró el entorno virtual${NC}"
    exit 1
fi

# Activar entorno virtual
source venv/bin/activate

# Configurar variables
export ENVIRONMENT="qa"
export HEADLESS="True"
export RELEASE_NAME="SMOKE_TEST_$(date +%Y%m%d_%H%M%S)"

echo -e "${GREEN}Configuración:${NC}"
echo -e "   • Ambiente: ${CYAN}QA${NC}"
echo -e "   • Modo: ${CYAN}Headless${NC}"
echo -e "   • Release: ${CYAN}${RELEASE_NAME}${NC}"
echo ""

# Limpiar screenshots anteriores (opcional)
read -p "¿Deseas limpiar screenshots anteriores? (s/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Ss]$ ]]; then
    echo -e "${YELLOW}Limpiando screenshots anteriores...${NC}"
    rm -rf reports/screenshots/cristian/*
    rm -rf reports/screenshots/rector_torres/*
    rm -rf reports/screenshots/coordinador_torres/*
    echo -e "${GREEN}✅ Screenshots anteriores eliminados${NC}"
    echo ""
fi

# Iniciar cronómetro
START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🔥 Ejecutando Smoke Test Definitivo...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${CYAN}Usuarios a probar:${NC}"
echo -e "   • Profesor: cristian.profesor"
echo -e "   • Rector Torres: cristian.torres.rector"
echo -e "   • Coordinador Torres: cristian.torres.coordinador"
echo ""
echo -e "${CYAN}Módulos a verificar:${NC}"
echo -e "   • Resultados de Pruebas"
echo -e "   • Progreso en Contenidos"
echo -e "   • Rejilla de Evaluación"
echo ""

# Ejecutar smoke test
pytest tests/test_smoke_test_definitivo.py \
    -v \
    --timeout=600 \
    --tb=short \
    --html=reports/report_smoke_test_definitivo.html \
    --self-contained-html \
    -m "smoke and qa" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas pueden haber fallado${NC}"
    EXIT_CODE=1
}

# Calcular tiempo
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ Smoke Test Completado${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Tiempo de ejecución: ${MINUTES}m ${SECONDS}s${NC}"
echo ""

# Mostrar screenshots por usuario
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📸 Screenshots generados por usuario:${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for usuario_dir in reports/screenshots/{cristian,rector_torres,coordinador_torres}/; do
    if [ -d "$usuario_dir" ]; then
        usuario=$(basename "$usuario_dir")
        count=$(ls -1 "$usuario_dir"*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
        if [ "$count" -gt 0 ]; then
            echo -e "${GREEN}   👤 ${usuario}:${NC} ${count} screenshots"
            echo -e "${BLUE}      📁 ${usuario_dir}${NC}"
            
            # Mostrar screenshots FAIL_ si existen
            fail_count=$(ls -1 "$usuario_dir"FAIL_*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
            if [ "$fail_count" -gt 0 ]; then
                echo -e "${RED}      ⚠️  Screenshots de error: ${fail_count}${NC}"
            fi
        fi
    fi
done

echo ""

# Mostrar reporte
REPORTE_HTML="reports/report_smoke_test_definitivo.html"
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
    
    if command -v open >/dev/null 2>&1; then
        read -p "¿Deseas abrir el reporte HTML ahora? (s/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Ss]$ ]]; then
            open "$REPORTE_HTML"
        fi
    fi
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
fi

echo ""
echo -e "${GREEN}✨ Proceso completado${NC}"
echo ""

exit ${EXIT_CODE:-0}

