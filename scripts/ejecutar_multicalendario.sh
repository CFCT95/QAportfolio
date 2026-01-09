#!/bin/bash
# Script para ejecutar pruebas de navegación multicalendario
# Itera sobre todos los calendarios disponibles y navega por todos los módulos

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
echo -e "${CYAN}║     📅 NAVEGACIÓN MULTICALENDARIO Y MÓDULOS             ║${NC}"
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
export RELEASE_NAME="MULTICALENDARIO_$(date +%Y%m%d_%H%M%S)"
export EJECUCION_NAME="${EJECUCION_NAME:-prueba#2}"

# Limpiar archivos huérfanos y ejecución anterior
echo -e "${YELLOW}🧹 Limpiando archivos huérfanos y ejecución anterior...${NC}"
python3 << 'PYTHON'
import sys
import os
sys.path.insert(0, os.getcwd())
from utils.cleanup_orphans import clean_all_orphans_and_execution
import os
ejecucion_name = os.getenv("EJECUCION_NAME", "prueba#2")
clean_all_orphans_and_execution(ejecucion_name=ejecucion_name)
PYTHON

# Crear estructura de directorios
mkdir -p "reports/ejecuciones/${EJECUCION_NAME}/screenshots"
echo -e "${GREEN}✅ Estructura de directorios creada${NC}"

echo -e "${GREEN}Configuración:${NC}"
echo -e "   • Ambiente: ${CYAN}QA${NC}"
echo -e "   • Modo: ${CYAN}Headless${NC}"
echo -e "   • Release: ${CYAN}${RELEASE_NAME}${NC}"
echo ""

# Iniciar cronómetro
START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📅 Ejecutando navegación multicalendario...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${CYAN}Usuarios a probar:${NC}"
echo -e "   • Profesor: cristian.profesor"
echo -e "   • Rector Torres: cristian.torres.rector"
echo -e "   • Coordinador Torres: cristian.torres.coordinador"
echo ""
echo -e "${CYAN}Módulos a verificar por calendario:${NC}"
echo -e "   • Resultados de Pruebas"
echo -e "   • Progreso en Contenidos"
echo -e "   • Rejilla de Evaluación"
echo ""
echo -e "${CYAN}Estructura de screenshots:${NC}"
echo -e "   reports/screenshots/[usuario]/[calendario]/[modulo].png"
echo ""

# Ejecutar pruebas multicalendario
pytest tests/test_multicalendario_modulos.py \
    -v \
    --timeout=900 \
    --tb=short \
    --html="reports/ejecuciones/${EJECUCION_NAME}/report_multicalendario.html" \
    --self-contained-html \
    -m "multicalendario and qa" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas pueden haber fallado${NC}"
    EXIT_CODE=1
}

# Asegurar que el reporte HTML se genere siempre, incluso si hay errores
if [ ! -f "reports/ejecuciones/${EJECUCION_NAME}/report_multicalendario.html" ]; then
    echo -e "${YELLOW}⚠️  Reporte HTML no encontrado, generando reporte mínimo...${NC}"
    # Generar reporte mínimo si no existe
    pytest tests/test_multicalendario_modulos.py \
        --collect-only \
        --html="reports/ejecuciones/${EJECUCION_NAME}/report_multicalendario.html" \
        --self-contained-html \
        -m "multicalendario and qa" 2>/dev/null || true
fi

# Verificar que el reporte existe
if [ -f "reports/ejecuciones/${EJECUCION_NAME}/report_multicalendario.html" ]; then
    echo -e "${GREEN}✅ Reporte HTML generado: reports/ejecuciones/${EJECUCION_NAME}/report_multicalendario.html${NC}"
else
    echo -e "${RED}❌ Error: No se pudo generar el reporte HTML${NC}"
fi

# Calcular tiempo
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ Navegación Multicalendario Completada${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Tiempo de ejecución: ${MINUTES}m ${SECONDS}s${NC}"
echo ""

# Mostrar screenshots por usuario y calendario
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📸 Screenshots generados por usuario y calendario:${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for usuario_dir in "reports/ejecuciones/${EJECUCION_NAME}/screenshots/"{cristian,rector_torres,coordinador_torres}/; do
    if [ -d "$usuario_dir" ]; then
        usuario=$(basename "$usuario_dir")
        echo -e "${GREEN}   👤 ${usuario}:${NC}"
        
        # Contar calendarios
        for calendario_dir in "$usuario_dir"*/; do
            if [ -d "$calendario_dir" ]; then
                calendario=$(basename "$calendario_dir")
                count=$(ls -1 "$calendario_dir"*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
                if [ "$count" -gt 0 ]; then
                    echo -e "${BLUE}      📅 ${calendario}: ${count} screenshots${NC}"
                    
                    # Mostrar screenshots FAIL_ si existen
                    fail_count=$(ls -1 "$calendario_dir"FAIL_*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
                    if [ "$fail_count" -gt 0 ]; then
                        echo -e "${RED}         ⚠️  Screenshots de error: ${fail_count}${NC}"
                    fi
                fi
            fi
        done
        echo ""
    fi
done

echo ""

# Mostrar reporte
REPORTE_HTML="reports/ejecuciones/prueba#1/report_multicalendario.html"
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

