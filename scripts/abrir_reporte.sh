#!/bin/bash
# Script para abrir reportes HTML desde la consola
# Uso: ./scripts/abrir_reporte.sh [ejecucion] [navegador]

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

# Función de ayuda
show_help() {
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}  📄 ABRIR REPORTE HTML - iM-PROVE QA Automation${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo "Uso:"
    echo "  $0 [ejecucion] [navegador]"
    echo ""
    echo "Parámetros:"
    echo "  ejecucion    Nombre de la ejecución (ej: prueba#1, prueba#2)"
    echo "                Si no se especifica, abre el último reporte"
    echo ""
    echo "  navegador     Navegador a usar: chrome, safari, firefox"
    echo "                Si no se especifica, usa la aplicación predeterminada"
    echo ""
    echo "Ejemplos:"
    echo "  $0                          # Abre el último reporte"
    echo "  $0 prueba#2                # Abre reporte de prueba#2"
    echo "  $0 prueba#2 chrome         # Abre prueba#2 en Chrome"
    echo "  $0 prueba#1 safari         # Abre prueba#1 en Safari"
    echo ""
    echo "Reportes disponibles:"
    find reports/ejecuciones -name "*.html" -type f 2>/dev/null | while read file; do
        echo "  📄 $file"
    done || echo "  ℹ️  No se encontraron reportes"
    echo ""
}

# Verificar si se pidió ayuda
if [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
    show_help
    exit 0
fi

# Directorio base
BASE_DIR="reports/ejecuciones"
REPORT_FILE="report_multicalendario.html"

# Determinar qué reporte abrir
if [ -z "$1" ]; then
    # Si no se especifica ejecución, buscar el último reporte
    REPORT_PATH=$(find "$BASE_DIR" -name "$REPORT_FILE" -type f 2>/dev/null | sort -r | head -1)
    
    if [ -z "$REPORT_PATH" ]; then
        echo -e "${RED}❌ No se encontró ningún reporte${NC}"
        echo ""
        echo "Reportes disponibles:"
        find "$BASE_DIR" -name "*.html" -type f 2>/dev/null | while read file; do
            echo "  📄 $file"
        done
        exit 1
    fi
    
    echo -e "${GREEN}📄 Abriendo último reporte:${NC} $REPORT_PATH"
else
    # Abrir reporte específico
    EXECUCION="$1"
    REPORT_PATH="$BASE_DIR/$EXECUCION/$REPORT_FILE"
    
    if [ ! -f "$REPORT_PATH" ]; then
        echo -e "${RED}❌ No se encontró el reporte:${NC} $REPORT_PATH"
        echo ""
        echo "Reportes disponibles:"
        find "$BASE_DIR" -name "*.html" -type f 2>/dev/null | while read file; do
            echo "  📄 $file"
        done
        exit 1
    fi
    
    echo -e "${GREEN}📄 Abriendo reporte:${NC} $REPORT_PATH"
fi

# Determinar navegador
BROWSER=""
if [ -n "$2" ]; then
    case "$2" in
        chrome|Chrome|google-chrome|Google\ Chrome)
            BROWSER="Google Chrome"
            ;;
        safari|Safari)
            BROWSER="Safari"
            ;;
        firefox|Firefox)
            BROWSER="Firefox"
            ;;
        *)
            echo -e "${YELLOW}⚠️  Navegador '$2' no reconocido, usando predeterminado${NC}"
            ;;
    esac
fi

# Abrir el reporte
if [ -n "$BROWSER" ]; then
    echo -e "${BLUE}🌐 Abriendo en:${NC} $BROWSER"
    open -a "$BROWSER" "$REPORT_PATH"
else
    echo -e "${BLUE}🌐 Abriendo con aplicación predeterminada${NC}"
    open "$REPORT_PATH"
fi

echo -e "${GREEN}✅ Reporte abierto${NC}"

