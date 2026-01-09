#!/bin/bash
# Script para ejecutar pruebas completas #1 y #2
# Garantiza cobertura completa: 3 usuarios x múltiples calendarios x módulos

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
echo -e "${CYAN}║     🚀 EJECUCIÓN COMPLETA DE PRUEBAS #1 Y #2            ║${NC}"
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

# Limpiar screenshots sueltos
echo -e "${YELLOW}🧹 Limpiando screenshots sueltos...${NC}"
find reports -maxdepth 1 -name "*.png" -type f -delete 2>/dev/null || true
echo -e "${GREEN}✅ Limpieza completada${NC}"
echo ""

# Función para ejecutar una prueba
ejecutar_prueba() {
    local prueba_num=$1
    local ejecucion_name="prueba#${prueba_num}"
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}📅 Ejecutando ${ejecucion_name}...${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    # Limpiar archivos huérfanos y ejecución anterior
    echo -e "${YELLOW}🧹 Limpiando archivos huérfanos y ejecución anterior...${NC}"
    python3 << PYTHON
import sys
import os
sys.path.insert(0, os.getcwd())
from utils.cleanup_orphans import clean_all_orphans_and_execution
clean_all_orphans_and_execution(ejecucion_name="${ejecucion_name}")
PYTHON
    
    # Crear estructura de directorios
    mkdir -p "reports/ejecuciones/${ejecucion_name}/screenshots"
    echo -e "${GREEN}✅ Estructura de directorios creada${NC}"
    
    # Configurar variables
    export ENVIRONMENT="qa"
    export HEADLESS="True"
    export EJECUCION_NAME="${ejecucion_name}"
    export RELEASE_NAME="PRUEBA${prueba_num}_$(date +%Y%m%d_%H%M%S)"
    
    echo -e "${CYAN}Configuración:${NC}"
    echo -e "   • Ejecución: ${ejecucion_name}"
    echo -e "   • Ambiente: QA"
    echo -e "   • Modo: Headless"
    echo -e "   • Release: ${RELEASE_NAME}"
    echo ""
    
    # Iniciar cronómetro
    START_TIME=$(date +%s)
    
    # Ejecutar pruebas (siempre generar reporte, incluso con errores)
    pytest tests/test_multicalendario_modulos.py \
        -v \
        --timeout=1200 \
        --tb=short \
        --html="reports/ejecuciones/${ejecucion_name}/report_multicalendario.html" \
        --self-contained-html \
        -m "multicalendario and qa" \
        2>&1 | tee "/tmp/pytest_${ejecucion_name}.log"
    
    EXIT_CODE=${PIPESTATUS[0]}
    
    # Asegurar que el reporte HTML se genere siempre
    if [ ! -f "reports/ejecuciones/${ejecucion_name}/report_multicalendario.html" ]; then
        echo -e "${YELLOW}⚠️  Reporte HTML no encontrado, intentando generar...${NC}"
        # Intentar generar reporte mínimo
        pytest tests/test_multicalendario_modulos.py \
            --collect-only \
            --html="reports/ejecuciones/${ejecucion_name}/report_multicalendario.html" \
            --self-contained-html \
            -m "multicalendario and qa" 2>/dev/null || true
    fi
    
    # Verificar que el reporte existe
    if [ -f "reports/ejecuciones/${ejecucion_name}/report_multicalendario.html" ]; then
        echo -e "${GREEN}✅ Reporte HTML generado correctamente${NC}"
    else
        echo -e "${RED}❌ Advertencia: No se pudo generar el reporte HTML${NC}"
    fi
    
    # Calcular tiempo
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    MINUTES=$((DURATION / 60))
    SECONDS=$((DURATION % 60))
    
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo -e "${GREEN}✅ ${ejecucion_name} completada exitosamente${NC}"
    else
        echo -e "${YELLOW}⚠️  ${ejecucion_name} completada con algunos errores (código: ${EXIT_CODE})${NC}"
    fi
    
    echo -e "${CYAN}Tiempo de ejecución: ${MINUTES}m ${SECONDS}s${NC}"
    
    # Contar screenshots generados
    SCREENSHOT_COUNT=$(find "reports/ejecuciones/${ejecucion_name}/screenshots" -name "*.png" -type f 2>/dev/null | wc -l | tr -d ' ')
    echo -e "${CYAN}Screenshots generados: ${SCREENSHOT_COUNT}${NC}"
    
    # Contar usuarios procesados
    USER_COUNT=$(find "reports/ejecuciones/${ejecucion_name}/screenshots" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
    echo -e "${CYAN}Usuarios procesados: ${USER_COUNT}${NC}"
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    return $EXIT_CODE
}

# Ejecutar Prueba #1
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  PRUEBA #1${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
ejecutar_prueba 1
PRUEBA1_EXIT=$?

# Esperar un momento entre pruebas
sleep 5

# Ejecutar Prueba #2
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  PRUEBA #2${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
ejecutar_prueba 2
PRUEBA2_EXIT=$?

# Resumen final
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                    RESUMEN FINAL                         ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Validar estructura
echo -e "${YELLOW}📊 Validando estructura de evidencias...${NC}"
echo ""

for prueba in "prueba#1" "prueba#2"; do
    if [ -d "reports/ejecuciones/${prueba}" ]; then
        echo -e "${CYAN}${prueba}:${NC}"
        
        # Contar usuarios
        USER_COUNT=$(find "reports/ejecuciones/${prueba}/screenshots" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
        echo -e "   • Usuarios: ${USER_COUNT}"
        
        # Contar calendarios por usuario
        for user_dir in "reports/ejecuciones/${prueba}/screenshots"/*/; do
            if [ -d "$user_dir" ]; then
                user_name=$(basename "$user_dir")
                calendar_count=$(find "$user_dir" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
                screenshot_count=$(find "$user_dir" -name "*.png" -type f 2>/dev/null | wc -l | tr -d ' ')
                echo -e "   • ${user_name}: ${calendar_count} calendarios, ${screenshot_count} screenshots"
            fi
        done
        
        echo ""
    else
        echo -e "${RED}❌ ${prueba} no encontrada${NC}"
        echo ""
    fi
done

# Verificar cobertura mínima
echo -e "${YELLOW}✅ Verificación de cobertura:${NC}"
TOTAL_USERS=$(find "reports/ejecuciones/prueba#1/screenshots" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')
if [ "$TOTAL_USERS" -ge 3 ]; then
    echo -e "${GREEN}   ✅ Usuarios: ${TOTAL_USERS}/3 ✓${NC}"
else
    echo -e "${RED}   ❌ Usuarios: ${TOTAL_USERS}/3 ✗${NC}"
fi

echo ""
echo -e "${GREEN}✅ Ejecución completa finalizada${NC}"
echo ""
echo -e "${CYAN}📄 Reportes generados:${NC}"
echo -e "   • reports/ejecuciones/prueba#1/report_multicalendario.html"
echo -e "   • reports/ejecuciones/prueba#2/report_multicalendario.html"
echo ""
echo -e "${CYAN}Para abrir los reportes:${NC}"
echo -e "   ./scripts/abrir_reporte.sh prueba#1"
echo -e "   ./scripts/abrir_reporte.sh prueba#2"
echo ""

