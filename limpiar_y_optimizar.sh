#!/bin/bash
# Script de limpieza y optimización del proyecto de automatización
# Elimina datos antiguos, archivos innecesarios y optimiza el proyecto

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🧹 LIMPIEZA Y OPTIMIZACIÓN DEL PROYECTO             ║${NC}"
echo -e "${CYAN}║              iM-PROVE - Sistema de QA                   ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

TOTAL_CLEANED=0

# Función para contar y eliminar
clean_and_count() {
    local pattern="$1"
    local type="$2"  # "dir" o "file"
    local count=0
    
    if [ "$type" == "dir" ]; then
        count=$(find . -maxdepth 1 -type d -name "$pattern" 2>/dev/null | wc -l | tr -d ' ')
        if [ "$count" -gt 0 ]; then
            find . -maxdepth 1 -type d -name "$pattern" -exec rm -rf {} + 2>/dev/null || true
        fi
    else
        count=$(find . -maxdepth 1 -type f -name "$pattern" 2>/dev/null | wc -l | tr -d ' ')
        if [ "$count" -gt 0 ]; then
            find . -maxdepth 1 -type f -name "$pattern" -delete 2>/dev/null || true
        fi
    fi
    
    echo "$count"
}

# 1. Eliminar carpetas de reportes antiguos
echo -e "${YELLOW}📁 Limpiando carpetas de reportes antiguos...${NC}"
QUICK_COUNT=$(clean_and_count "QUICK_*" "dir")
IMPR_COUNT=$(clean_and_count "IMPR_*" "dir")

if [ "$QUICK_COUNT" -gt 0 ] || [ "$IMPR_COUNT" -gt 0 ]; then
    TOTAL_CLEANED=$((TOTAL_CLEANED + QUICK_COUNT + IMPR_COUNT))
    echo -e "   ${GREEN}✅ Eliminadas ${QUICK_COUNT} carpetas QUICK_* y ${IMPR_COUNT} carpetas IMPR_*${NC}"
else
    echo -e "   ${GREEN}✅ No hay carpetas de reportes antiguos${NC}"
fi

# 2. Limpiar screenshots antiguos
echo -e "${YELLOW}📸 Limpiando screenshots antiguos...${NC}"
if [ -d "reports/screenshots" ]; then
    SCREENSHOT_COUNT=$(ls -1 reports/screenshots/*.png 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
        rm -f reports/screenshots/*.png 2>/dev/null || true
        TOTAL_CLEANED=$((TOTAL_CLEANED + SCREENSHOT_COUNT))
        echo -e "   ${GREEN}✅ Eliminados ${SCREENSHOT_COUNT} screenshots antiguos${NC}"
    else
        echo -e "   ${GREEN}✅ No hay screenshots antiguos${NC}"
    fi
else
    mkdir -p reports/screenshots
    echo -e "   ${GREEN}✅ Directorio de screenshots creado${NC}"
fi

# 3. NO eliminar reportes HTML - se conservan para historial
echo -e "${YELLOW}📄 Conservando reportes HTML (no se eliminan)...${NC}"
REPORT_COUNT=$(find reports -name "*.html" -type f 2>/dev/null | wc -l | tr -d ' ' || echo "0")
if [ "$REPORT_COUNT" -gt 0 ]; then
    echo -e "   ${GREEN}✅ Se conservarán ${REPORT_COUNT} reportes HTML existentes${NC}"
else
    echo -e "   ${GREEN}✅ No hay reportes HTML previos${NC}"
fi

# 4. Limpiar archivos de caché de Python
echo -e "${YELLOW}🗑️  Limpiando archivos de caché de Python...${NC}"
PYCACHE_COUNT=$(find . -type d -name "__pycache__" ! -path "./venv/*" 2>/dev/null | wc -l | tr -d ' ')
PYC_COUNT=$(find . -type f -name "*.pyc" ! -path "./venv/*" 2>/dev/null | wc -l | tr -d ' ')
PYO_COUNT=$(find . -type f -name "*.pyo" ! -path "./venv/*" 2>/dev/null | wc -l | tr -d ' ')

if [ "$PYCACHE_COUNT" -gt 0 ] || [ "$PYC_COUNT" -gt 0 ] || [ "$PYO_COUNT" -gt 0 ]; then
    find . -type d -name "__pycache__" ! -path "./venv/*" -exec rm -r {} + 2>/dev/null || true
    find . -type f -name "*.pyc" ! -path "./venv/*" -delete 2>/dev/null || true
    find . -type f -name "*.pyo" ! -path "./venv/*" -delete 2>/dev/null || true
    TOTAL_CACHE=$((PYCACHE_COUNT + PYC_COUNT + PYO_COUNT))
    TOTAL_CLEANED=$((TOTAL_CLEANED + TOTAL_CACHE))
    echo -e "   ${GREEN}✅ Eliminados archivos de caché (${PYCACHE_COUNT} carpetas __pycache__, ${PYC_COUNT} .pyc, ${PYO_COUNT} .pyo)${NC}"
else
    echo -e "   ${GREEN}✅ No hay archivos de caché${NC}"
fi

# 5. Limpiar caché de pytest
echo -e "${YELLOW}🧪 Limpiando caché de pytest...${NC}"
if [ -d ".pytest_cache" ]; then
    rm -rf .pytest_cache
    TOTAL_CLEANED=$((TOTAL_CLEANED + 1))
    echo -e "   ${GREEN}✅ Caché de pytest eliminado${NC}"
else
    echo -e "   ${GREEN}✅ No hay caché de pytest${NC}"
fi

# 6. Corregir problema de importación en helpers.py
echo -e "${YELLOW}🔍 Verificando y corrigiendo problemas en el código...${NC}"
if grep -q "datetime.strptime\|datetime.strftime" utils/helpers.py && ! grep -q "^from datetime import\|^import datetime" utils/helpers.py; then
    echo -e "   ${YELLOW}⚠️  Problema detectado: falta importación de datetime en utils/helpers.py${NC}"
    echo -e "   ${BLUE}📝 Corrigiendo automáticamente...${NC}"
    
    # Crear backup
    cp utils/helpers.py utils/helpers.py.bak 2>/dev/null || true
    
    # Usar Python para agregar la importación de forma segura
    python3 << 'PYTHON_SCRIPT'
import re

with open('utils/helpers.py', 'r') as f:
    lines = f.readlines()

# Verificar si ya existe la importación
has_import = any('from datetime import' in line or 'import datetime' in line for line in lines)

if not has_import:
    # Buscar dónde insertar (después del docstring, antes de las funciones)
    insert_pos = 0
    for i, line in enumerate(lines):
        if '"""' in line and i > 0 and insert_pos == 0:
            # Buscar el final del docstring
            for j in range(i+1, len(lines)):
                if '"""' in lines[j]:
                    insert_pos = j + 1
                    break
            break
    
    if insert_pos == 0:
        insert_pos = 3  # Fallback: después de la línea 3
    
    # Insertar la importación
    lines.insert(insert_pos, 'from datetime import datetime\n')
    
    with open('utils/helpers.py', 'w') as f:
        f.writelines(lines)
    print("✅ Importación agregada")
else:
    print("✅ Importación ya existe")
PYTHON_SCRIPT
    
    rm -f utils/helpers.py.bak 2>/dev/null || true
    echo -e "   ${GREEN}✅ Importación de datetime agregada${NC}"
else
    echo -e "   ${GREEN}✅ No se encontraron problemas de importación${NC}"
fi

# 7. Verificar estructura de directorios
echo -e "${YELLOW}📂 Verificando estructura de directorios...${NC}"
REQUIRED_DIRS=("tests" "pages" "config" "utils" "reports")
MISSING_DIRS=0
for dir in "${REQUIRED_DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo -e "   ${RED}❌ Directorio faltante: $dir${NC}"
        mkdir -p "$dir"
        echo -e "   ${GREEN}✅ Directorio $dir creado${NC}"
        MISSING_DIRS=$((MISSING_DIRS + 1))
    else
        echo -e "   ${GREEN}✅ Directorio $dir existe${NC}"
    fi
done

# 8. Verificar archivos esenciales
echo -e "${YELLOW}📋 Verificando archivos esenciales...${NC}"
REQUIRED_FILES=("pytest.ini" "requirements.txt" "conftest.py")
MISSING_FILES=0
for file in "${REQUIRED_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo -e "   ${RED}❌ Archivo faltante: $file${NC}"
        MISSING_FILES=$((MISSING_FILES + 1))
    else
        echo -e "   ${GREEN}✅ Archivo $file existe${NC}"
    fi
done

# 9. Verificar entorno virtual
echo -e "${YELLOW}🐍 Verificando entorno virtual...${NC}"
if [ ! -d "venv" ]; then
    echo -e "   ${YELLOW}⚠️  Entorno virtual no encontrado${NC}"
    echo -e "   ${BLUE}💡 Para crear el entorno virtual, ejecuta:${NC}"
    echo -e "      ${CYAN}python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt${NC}"
else
    echo -e "   ${GREEN}✅ Entorno virtual encontrado${NC}"
    
    # Verificar si está activado
    if [ -z "$VIRTUAL_ENV" ]; then
        echo -e "   ${YELLOW}⚠️  Entorno virtual no activado${NC}"
        echo -e "   ${BLUE}💡 Para activarlo, ejecuta: ${CYAN}source venv/bin/activate${NC}"
    else
        echo -e "   ${GREEN}✅ Entorno virtual activado${NC}"
    fi
fi

# 10. Resumen final
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ LIMPIEZA Y OPTIMIZACIÓN COMPLETADA${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}📊 Resumen:${NC}"
echo -e "   • ${TOTAL_CLEANED} elementos eliminados/limpiados"
if [ "$MISSING_DIRS" -eq 0 ] && [ "$MISSING_FILES" -eq 0 ]; then
    echo -e "   • ${GREEN}✅ Estructura del proyecto correcta${NC}"
else
    echo -e "   • ${YELLOW}⚠️  Se crearon ${MISSING_DIRS} directorios faltantes${NC}"
fi
echo ""
echo -e "${BLUE}📋 Próximos pasos:${NC}"
echo -e "   1. Activar entorno virtual: ${CYAN}source venv/bin/activate${NC}"
echo -e "   2. Instalar/actualizar dependencias: ${CYAN}pip install -r requirements.txt${NC}"
echo -e "   3. Ejecutar pruebas rápidas: ${CYAN}./ejecutar_quick.sh pro${NC}"
echo ""

