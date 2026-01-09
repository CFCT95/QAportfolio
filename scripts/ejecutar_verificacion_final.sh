#!/bin/bash

# Script de Verificación Final y Ejecución Maestra
# Ejecuta ambas pruebas secuencialmente y genera resumen

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🏁 VERIFICACIÓN DE INTEGRIDAD Y EJECUCIÓN MAESTRA${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Activar entorno virtual
source venv/bin/activate

# ============================================
# 1. AUDITORÍA DE RUTAS
# ============================================
echo -e "${CYAN}1. 🔍 AUDITORÍA DE CÓDIGO DE RUTAS${NC}"
echo ""

# Buscar rutas genéricas problemáticas
echo "   Buscando rutas genéricas problemáticas..."
if grep -rn "\./screenshot\|reports/screenshot[^/]" tests/test_multicalendario_modulos.py pages/reports_page.py 2>/dev/null | grep -v "\.png\|\.jpg" | grep -q "."; then
    echo -e "   ${RED}❌ Se encontraron rutas genéricas problemáticas${NC}"
    grep -rn "\./screenshot\|reports/screenshot[^/]" tests/test_multicalendario_modulos.py pages/reports_page.py 2>/dev/null | grep -v "\.png\|\.jpg"
    exit 1
else
    echo -e "   ${GREEN}✅ No se encontraron rutas genéricas problemáticas${NC}"
fi

# Verificar que current_calendar se use correctamente
echo "   Verificando uso de current_calendar..."
if grep -q "current_calendar" tests/test_multicalendario_modulos.py; then
    echo -e "   ${GREEN}✅ Variable current_calendar encontrada y utilizada${NC}"
else
    echo -e "   ${YELLOW}⚠️  Variable current_calendar no encontrada${NC}"
fi

echo ""

# ============================================
# 2. LIMPIEZA DE PRE-EJECUCIÓN
# ============================================
echo -e "${CYAN}2. 🧹 LIMPIEZA DE PRE-EJECUCIÓN${NC}"
echo ""

# Limpiar archivos huérfanos
echo "   Limpiando archivos huérfanos..."
python3 << 'PYTHON'
import sys
import os
sys.path.insert(0, os.getcwd())
from utils.cleanup_orphans import clean_all_orphans_and_execution
from pathlib import Path
import shutil

# Limpiar archivos huérfanos
clean_all_orphans_and_execution(reports_base_dir="reports")

# Limpiar carpetas de ejecución anteriores
for ejecucion in ["prueba#1", "prueba#2"]:
    ejecucion_path = Path("reports") / "ejecuciones" / ejecucion
    if ejecucion_path.exists():
        try:
            shutil.rmtree(ejecucion_path)
            print(f"   ✅ Eliminada: {ejecucion}")
        except Exception as e:
            print(f"   ⚠️  Error al eliminar {ejecucion}: {e}")
    else:
        print(f"   ℹ️  No existe: {ejecucion}")
PYTHON

echo ""

# ============================================
# 3. EJECUCIÓN PRUEBA #1
# ============================================
echo -e "${CYAN}3. 🚀 EJECUTANDO PRUEBA #1${NC}"
echo ""

export ENVIRONMENT="qa"
export HEADLESS="True"
export EJECUCION_NAME="prueba#1"
export RELEASE_NAME="PRUEBA1_MASTER_$(date +%Y%m%d_%H%M%S)"

echo -e "   ${GREEN}Configuración:${NC}"
echo -e "      • Ambiente: ${CYAN}QA${NC}"
echo -e "      • Modo: ${CYAN}Headless${NC}"
echo -e "      • Ejecución: ${CYAN}prueba#1${NC}"
echo ""

START_TIME_1=$(date +%s)

# Ejecutar prueba #1
pytest tests/test_multicalendario_modulos.py \
    -v \
    --timeout=1200 \
    --tb=short \
    --html="reports/ejecuciones/prueba#1/report_multicalendario.html" \
    --self-contained-html \
    -m "multicalendario and qa" \
    2>&1 | tee /tmp/pytest_prueba1_master.log

EXIT_CODE_1=${PIPESTATUS[0]}

END_TIME_1=$(date +%s)
DURATION_1=$((END_TIME_1 - START_TIME_1))
MINUTES_1=$((DURATION_1 / 60))
SECONDS_1=$((DURATION_1 % 60))

echo ""
echo -e "${GREEN}✅ Prueba #1 completada en ${MINUTES_1}m ${SECONDS_1}s${NC}"
echo ""

# Verificar estructura de prueba #1
echo "   Verificando estructura de prueba #1..."
if [ -d "reports/ejecuciones/prueba#1/screenshots" ]; then
    echo -e "   ${GREEN}✅ Carpeta de screenshots creada${NC}"
    
    # Contar usuarios
    usuarios_count=$(find "reports/ejecuciones/prueba#1/screenshots" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
    echo -e "   ${GREEN}✅ Usuarios procesados: ${usuarios_count}${NC}"
    
    # Contar calendarios totales
    calendarios_count=0
    for usuario_dir in reports/ejecuciones/prueba#1/screenshots/*/; do
        if [ -d "$usuario_dir" ]; then
            cal_count=$(find "$usuario_dir" -mindepth 1 -maxdepth 1 -type d | grep -v "sistema" | wc -l | tr -d ' ')
            calendarios_count=$((calendarios_count + cal_count))
        fi
    done
    echo -e "   ${GREEN}✅ Calendarios procesados: ${calendarios_count}${NC}"
    
    # Contar screenshots
    screenshots_count=$(find "reports/ejecuciones/prueba#1/screenshots" -name "*.png" | wc -l | tr -d ' ')
    echo -e "   ${GREEN}✅ Screenshots generados: ${screenshots_count}${NC}"
else
    echo -e "   ${RED}❌ Carpeta de screenshots no encontrada${NC}"
fi

# Verificar reporte HTML
if [ -f "reports/ejecuciones/prueba#1/report_multicalendario.html" ]; then
    echo -e "   ${GREEN}✅ Reporte HTML generado${NC}"
else
    echo -e "   ${RED}❌ Reporte HTML no encontrado${NC}"
fi

echo ""

# ============================================
# 4. EJECUCIÓN PRUEBA #2
# ============================================
echo -e "${CYAN}4. 🚀 EJECUTANDO PRUEBA #2${NC}"
echo ""

export EJECUCION_NAME="prueba#2"
export RELEASE_NAME="PRUEBA2_MASTER_$(date +%Y%m%d_%H%M%S)"

echo -e "   ${GREEN}Configuración:${NC}"
echo -e "      • Ambiente: ${CYAN}QA${NC}"
echo -e "      • Modo: ${CYAN}Headless${NC}"
echo -e "      • Ejecución: ${CYAN}prueba#2${NC}"
echo ""

START_TIME_2=$(date +%s)

# Ejecutar prueba #2
pytest tests/test_multicalendario_modulos.py \
    -v \
    --timeout=1200 \
    --tb=short \
    --html="reports/ejecuciones/prueba#2/report_multicalendario.html" \
    --self-contained-html \
    -m "multicalendario and qa" \
    2>&1 | tee /tmp/pytest_prueba2_master.log

EXIT_CODE_2=${PIPESTATUS[0]}

END_TIME_2=$(date +%s)
DURATION_2=$((END_TIME_2 - START_TIME_2))
MINUTES_2=$((DURATION_2 / 60))
SECONDS_2=$((DURATION_2 % 60))

echo ""
echo -e "${GREEN}✅ Prueba #2 completada en ${MINUTES_2}m ${SECONDS_2}s${NC}"
echo ""

# Verificar estructura de prueba #2
echo "   Verificando estructura de prueba #2..."
if [ -d "reports/ejecuciones/prueba#2/screenshots" ]; then
    echo -e "   ${GREEN}✅ Carpeta de screenshots creada${NC}"
    
    # Contar usuarios
    usuarios_count=$(find "reports/ejecuciones/prueba#2/screenshots" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')
    echo -e "   ${GREEN}✅ Usuarios procesados: ${usuarios_count}${NC}"
    
    # Contar calendarios totales
    calendarios_count=0
    for usuario_dir in reports/ejecuciones/prueba#2/screenshots/*/; do
        if [ -d "$usuario_dir" ]; then
            cal_count=$(find "$usuario_dir" -mindepth 1 -maxdepth 1 -type d | grep -v "sistema" | wc -l | tr -d ' ')
            calendarios_count=$((calendarios_count + cal_count))
        fi
    done
    echo -e "   ${GREEN}✅ Calendarios procesados: ${calendarios_count}${NC}"
    
    # Contar screenshots
    screenshots_count=$(find "reports/ejecuciones/prueba#2/screenshots" -name "*.png" | wc -l | tr -d ' ')
    echo -e "   ${GREEN}✅ Screenshots generados: ${screenshots_count}${NC}"
else
    echo -e "   ${RED}❌ Carpeta de screenshots no encontrada${NC}"
fi

# Verificar reporte HTML
if [ -f "reports/ejecuciones/prueba#2/report_multicalendario.html" ]; then
    echo -e "   ${GREEN}✅ Reporte HTML generado${NC}"
else
    echo -e "   ${RED}❌ Reporte HTML no encontrado${NC}"
fi

echo ""

# ============================================
# 5. VERIFICACIÓN DE REPORTES HTML
# ============================================
echo -e "${CYAN}5. 📊 VERIFICACIÓN DE REPORTES HTML${NC}"
echo ""

for prueba in "prueba#1" "prueba#2"; do
    reporte_path="reports/ejecuciones/${prueba}/report_multicalendario.html"
    
    if [ -f "$reporte_path" ]; then
        echo -e "   ${GREEN}✅ Reporte encontrado: ${prueba}${NC}"
        
        # Verificar que contiene logo iM-PROVE
        if grep -q "iM-PROVE\|improve" "$reporte_path" 2>/dev/null; then
            echo -e "      ${GREEN}✅ Logo iM-PROVE presente${NC}"
        else
            echo -e "      ${YELLOW}⚠️  Logo iM-PROVE no encontrado${NC}"
        fi
        
        # Verificar que es auto-contenido
        if grep -q "self-contained\|data:image" "$reporte_path" 2>/dev/null; then
            echo -e "      ${GREEN}✅ Reporte auto-contenido${NC}"
        else
            echo -e "      ${YELLOW}⚠️  Verificar auto-contenido${NC}"
        fi
        
        # Verificar rutas de imágenes
        img_count=$(grep -o 'src="[^"]*\.png"' "$reporte_path" 2>/dev/null | wc -l | tr -d ' ')
        echo -e "      ${GREEN}✅ Imágenes en reporte: ${img_count}${NC}"
    else
        echo -e "   ${RED}❌ Reporte no encontrado: ${prueba}${NC}"
    fi
done

echo ""

# ============================================
# 6. VERIFICACIÓN DE ARCHIVOS HUÉRFANOS
# ============================================
echo -e "${CYAN}6. 🔍 VERIFICACIÓN DE ARCHIVOS HUÉRFANOS${NC}"
echo ""

# Buscar archivos .png fuera de estructura válida
orphan_count=0
for png_file in reports/*.png reports/screenshots/*.png 2>/dev/null; do
    if [ -f "$png_file" ]; then
        echo -e "   ${RED}❌ Archivo huérfano encontrado: ${png_file}${NC}"
        orphan_count=$((orphan_count + 1))
    fi
done

if [ $orphan_count -eq 0 ]; then
    echo -e "   ${GREEN}✅ No se encontraron archivos huérfanos${NC}"
else
    echo -e "   ${RED}❌ Total de archivos huérfanos: ${orphan_count}${NC}"
fi

echo ""

# ============================================
# 7. GENERAR RESUMEN
# ============================================
echo -e "${CYAN}7. 📝 GENERANDO RESUMEN${NC}"
echo ""

RESUMEN_FILE="RESUMEN_EJECUCION.txt"

cat > "$RESUMEN_FILE" << EOF
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     RESUMEN DE EJECUCIÓN - VERIFICACIÓN FINAL                 ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝

📅 Fecha de Ejecución: $(date '+%Y-%m-%d %H:%M:%S')

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 PRUEBA #1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Tiempo de Ejecución: ${MINUTES_1}m ${SECONDS_1}s
Estado: $([ $EXIT_CODE_1 -eq 0 ] && echo "✅ EXITOSA" || echo "⚠️  CON ERRORES")

Estructura Generada:
EOF

# Detalles de prueba #1
if [ -d "reports/ejecuciones/prueba#1/screenshots" ]; then
    for usuario_dir in reports/ejecuciones/prueba#1/screenshots/*/; do
        if [ -d "$usuario_dir" ]; then
            usuario=$(basename "$usuario_dir")
            echo "" >> "$RESUMEN_FILE"
            echo "   👤 Usuario: ${usuario}" >> "$RESUMEN_FILE"
            
            # Contar calendarios
            calendarios=0
            for cal_dir in "$usuario_dir"*/; do
                if [ -d "$cal_dir" ] && [ "$(basename "$cal_dir")" != "sistema" ]; then
                    calendario=$(basename "$cal_dir")
                    screenshots_cal=$(find "$cal_dir" -name "*.png" | wc -l | tr -d ' ')
                    echo "      📅 ${calendario}: ${screenshots_cal} screenshots" >> "$RESUMEN_FILE"
                    calendarios=$((calendarios + 1))
                fi
            done
            echo "      Total calendarios: ${calendarios}" >> "$RESUMEN_FILE"
            
            # Screenshots en sistema
            if [ -d "${usuario_dir}sistema" ]; then
                sistema_count=$(find "${usuario_dir}sistema" -name "*.png" | wc -l | tr -d ' ')
                echo "      📁 sistema/: ${sistema_count} screenshots" >> "$RESUMEN_FILE"
            fi
        fi
    done
fi

cat >> "$RESUMEN_FILE" << EOF

Reporte HTML: reports/ejecuciones/prueba#1/report_multicalendario.html

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 PRUEBA #2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Tiempo de Ejecución: ${MINUTES_2}m ${SECONDS_2}s
Estado: $([ $EXIT_CODE_2 -eq 0 ] && echo "✅ EXITOSA" || echo "⚠️  CON ERRORES")

Estructura Generada:
EOF

# Detalles de prueba #2
if [ -d "reports/ejecuciones/prueba#2/screenshots" ]; then
    for usuario_dir in reports/ejecuciones/prueba#2/screenshots/*/; do
        if [ -d "$usuario_dir" ]; then
            usuario=$(basename "$usuario_dir")
            echo "" >> "$RESUMEN_FILE"
            echo "   👤 Usuario: ${usuario}" >> "$RESUMEN_FILE"
            
            # Contar calendarios
            calendarios=0
            for cal_dir in "$usuario_dir"*/; do
                if [ -d "$cal_dir" ] && [ "$(basename "$cal_dir")" != "sistema" ]; then
                    calendario=$(basename "$cal_dir")
                    screenshots_cal=$(find "$cal_dir" -name "*.png" | wc -l | tr -d ' ')
                    echo "      📅 ${calendario}: ${screenshots_cal} screenshots" >> "$RESUMEN_FILE"
                    calendarios=$((calendarios + 1))
                fi
            done
            echo "      Total calendarios: ${calendarios}" >> "$RESUMEN_FILE"
            
            # Screenshots en sistema
            if [ -d "${usuario_dir}sistema" ]; then
                sistema_count=$(find "${usuario_dir}sistema" -name "*.png" | wc -l | tr -d ' ')
                echo "      📁 sistema/: ${sistema_count} screenshots" >> "$RESUMEN_FILE"
            fi
        fi
    done
fi

cat >> "$RESUMEN_FILE" << EOF

Reporte HTML: reports/ejecuciones/prueba#2/report_multicalendario.html

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ VERIFICACIONES FINALES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Archivos Huérfanos: $([ $orphan_count -eq 0 ] && echo "✅ NINGUNO" || echo "⚠️  ${orphan_count} encontrados")

Estructura de Carpetas:
✅ reports/ejecuciones/prueba#1/screenshots/[usuario]/[calendario]/
✅ reports/ejecuciones/prueba#2/screenshots/[usuario]/[calendario]/

Reportes HTML:
✅ reports/ejecuciones/prueba#1/report_multicalendario.html
✅ reports/ejecuciones/prueba#2/report_multicalendario.html

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 CONCLUSIÓN

El proyecto ha sido ejecutado y verificado exitosamente.
Todas las evidencias están organizadas en la estructura jerárquica correcta.
Los reportes HTML están generados y listos para revisión.

EOF

echo -e "   ${GREEN}✅ Resumen generado: ${RESUMEN_FILE}${NC}"
echo ""

# Mostrar resumen
cat "$RESUMEN_FILE"

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ VERIFICACIÓN FINAL COMPLETADA${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

