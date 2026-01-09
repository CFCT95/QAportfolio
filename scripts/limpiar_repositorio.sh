#!/bin/bash
# Script de limpieza profunda del repositorio
# Elimina archivos basura, caché y archivos temporales

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                                                          ║${NC}"
echo -e "${BLUE}║     🧹 LIMPIEZA PROFUNDA DEL REPOSITORIO                 ║${NC}"
echo -e "${BLUE}║                                                          ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Contador de archivos eliminados
TOTAL_ELIMINADOS=0

# 1. Eliminar __pycache__ y archivos .pyc
echo -e "${YELLOW}1. Eliminando caché de Python...${NC}"
PYCACHE_COUNT=$(find . -type d -name "__pycache__" 2>/dev/null | wc -l | tr -d ' ')
PYC_COUNT=$(find . -name "*.pyc" -o -name "*.pyo" 2>/dev/null | wc -l | tr -d ' ')

if [ "$PYCACHE_COUNT" -gt 0 ] || [ "$PYC_COUNT" -gt 0 ]; then
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    find . -name "*.pyo" -delete 2>/dev/null || true
    TOTAL=$((PYCACHE_COUNT + PYC_COUNT))
    TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + TOTAL))
    echo -e "${GREEN}   ✅ Eliminados: ${PYCACHE_COUNT} carpetas __pycache__ y ${PYC_COUNT} archivos .pyc${NC}"
else
    echo -e "${GREEN}   ✅ No se encontraron archivos de caché de Python${NC}"
fi

# 2. Eliminar archivos del sistema operativo
echo -e "${YELLOW}2. Eliminando archivos del sistema operativo...${NC}"
DS_STORE_COUNT=$(find . -name ".DS_Store" 2>/dev/null | wc -l | tr -d ' ')
THUMBS_COUNT=$(find . -name "Thumbs.db" 2>/dev/null | wc -l | tr -d ' ')

if [ "$DS_STORE_COUNT" -gt 0 ]; then
    find . -name ".DS_Store" -delete 2>/dev/null || true
    TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + DS_STORE_COUNT))
    echo -e "${GREEN}   ✅ Eliminados: ${DS_STORE_COUNT} archivos .DS_Store${NC}"
fi

if [ "$THUMBS_COUNT" -gt 0 ]; then
    find . -name "Thumbs.db" -delete 2>/dev/null || true
    TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + THUMBS_COUNT))
    echo -e "${GREEN}   ✅ Eliminados: ${THUMBS_COUNT} archivos Thumbs.db${NC}"
fi

# 3. Eliminar .pytest_cache
echo -e "${YELLOW}3. Eliminando caché de pytest...${NC}"
if [ -d ".pytest_cache" ]; then
    rm -rf .pytest_cache
    TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + 1))
    echo -e "${GREEN}   ✅ Eliminado: .pytest_cache${NC}"
else
    echo -e "${GREEN}   ✅ No se encontró .pytest_cache${NC}"
fi

# 4. Limpiar screenshots sueltos (mantener solo estructura por usuario)
echo -e "${YELLOW}4. Limpiando screenshots sueltos...${NC}"
SCREENSHOTS_DIR="reports/screenshots"
SCREENSHOTS_SUELTOS=0

# Usuarios oficiales
USUARIOS_OFICIALES=("cristian" "rector_torres" "coordinador_torres" "gestor" "rector")

if [ -d "$SCREENSHOTS_DIR" ]; then
    # Eliminar screenshots PNG sueltos (no en carpetas de usuario)
    for file in "$SCREENSHOTS_DIR"/*.png; do
        if [ -f "$file" ]; then
            filename=$(basename "$file")
            # Verificar que no sea un archivo importante
            if [[ ! "$filename" =~ ^(FAIL_|\.gitkeep) ]]; then
                rm -f "$file"
                SCREENSHOTS_SUELTOS=$((SCREENSHOTS_SUELTOS + 1))
            fi
        fi
    done
    
    # Eliminar carpetas que no sean de usuarios oficiales
    for dir in "$SCREENSHOTS_DIR"/*/; do
        if [ -d "$dir" ]; then
            dirname=$(basename "$dir")
            is_official=false
            for usuario in "${USUARIOS_OFICIALES[@]}"; do
                if [ "$dirname" == "$usuario" ]; then
                    is_official=true
                    break
                fi
            done
            
            if [ "$is_official" == false ]; then
                echo -e "${YELLOW}   ⚠️  Carpeta no oficial detectada: $dirname${NC}"
                read -p "   ¿Eliminar carpeta $dirname? (s/n): " -n 1 -r
                echo
                if [[ $REPLY =~ ^[Ss]$ ]]; then
                    rm -rf "$dir"
                    echo -e "${GREEN}   ✅ Carpeta eliminada: $dirname${NC}"
                fi
            fi
        fi
    done
    
    if [ "$SCREENSHOTS_SUELTOS" -gt 0 ]; then
        TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + SCREENSHOTS_SUELTOS))
        echo -e "${GREEN}   ✅ Eliminados: ${SCREENSHOTS_SUELTOS} screenshots sueltos${NC}"
    else
        echo -e "${GREEN}   ✅ No se encontraron screenshots sueltos${NC}"
    fi
fi

# 5. Limpiar reportes HTML antiguos (mantener solo los más recientes)
echo -e "${YELLOW}5. Limpiando reportes HTML antiguos...${NC}"
REPORTS_DIR="reports"
REPORTES_ELIMINADOS=0

# Mantener solo estos reportes oficiales
REPORTES_OFICIALES=("report_qa.html" "report_smoke_test_definitivo.html" "report_usuarios_modulos.html")

if [ -d "$REPORTS_DIR" ]; then
    for file in "$REPORTS_DIR"/*.html; do
        if [ -f "$file" ]; then
            filename=$(basename "$file")
            is_official=false
            for reporte in "${REPORTES_OFICIALES[@]}"; do
                if [ "$filename" == "$reporte" ]; then
                    is_official=true
                    break
                fi
            done
            
            if [ "$is_official" == false ]; then
                echo -e "${YELLOW}   ⚠️  Reporte antiguo detectado: $filename${NC}"
                read -p "   ¿Eliminar reporte $filename? (s/n): " -n 1 -r
                echo
                if [[ $REPLY =~ ^[Ss]$ ]]; then
                    rm -f "$file"
                    REPORTES_ELIMINADOS=$((REPORTES_ELIMINADOS + 1))
                    echo -e "${GREEN}   ✅ Reporte eliminado: $filename${NC}"
                fi
            fi
        fi
    done
    
    if [ "$REPORTES_ELIMINADOS" -gt 0 ]; then
        TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + REPORTES_ELIMINADOS))
    else
        echo -e "${GREEN}   ✅ No se encontraron reportes antiguos para eliminar${NC}"
    fi
fi

# 6. Eliminar archivos temporales y logs
echo -e "${YELLOW}6. Eliminando archivos temporales y logs...${NC}"
TEMP_FILES=0

# Buscar y eliminar logs
for log_file in *.log; do
    if [ -f "$log_file" ]; then
        rm -f "$log_file"
        TEMP_FILES=$((TEMP_FILES + 1))
    fi
done

# Buscar archivos .tmp
find . -name "*.tmp" -type f -delete 2>/dev/null || true
TMP_COUNT=$(find . -name "*.tmp" 2>/dev/null | wc -l | tr -d ' ')
TEMP_FILES=$((TEMP_FILES + TMP_COUNT))

if [ "$TEMP_FILES" -gt 0 ]; then
    TOTAL_ELIMINADOS=$((TOTAL_ELIMINADOS + TEMP_FILES))
    echo -e "${GREEN}   ✅ Eliminados: ${TEMP_FILES} archivos temporales${NC}"
else
    echo -e "${GREEN}   ✅ No se encontraron archivos temporales${NC}"
fi

# 7. Verificar estructura de screenshots
echo -e "${YELLOW}7. Verificando estructura de screenshots...${NC}"
if [ -d "$SCREENSHOTS_DIR" ]; then
    echo -e "${BLUE}   Estructura actual:${NC}"
    for usuario in "${USUARIOS_OFICIALES[@]}"; do
        usuario_dir="$SCREENSHOTS_DIR/$usuario"
        if [ -d "$usuario_dir" ]; then
            count=$(ls -1 "$usuario_dir"/*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
            echo -e "${GREEN}      ✅ $usuario/: ${count} screenshots${NC}"
        else
            echo -e "${YELLOW}      ⚠️  $usuario/: No existe${NC}"
        fi
    done
fi

# Resumen final
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ Limpieza Completada${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Total de archivos/carpetas eliminados: ${TOTAL_ELIMINADOS}${NC}"
echo ""
echo -e "${BLUE}Estructura final del proyecto:${NC}"
echo -e "   ✅ Caché de Python: Limpio"
echo -e "   ✅ Archivos del sistema: Limpio"
echo -e "   ✅ Screenshots: Organizados por usuario"
echo -e "   ✅ Reportes: Solo reportes oficiales"
echo ""
echo -e "${GREEN}✨ Repositorio listo para migración a Django${NC}"
echo ""

