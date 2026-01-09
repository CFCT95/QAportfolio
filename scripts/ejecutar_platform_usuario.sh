#!/bin/bash
# Script para ejecutar pruebas de Platform para un usuario específico
# Uso: ./scripts/ejecutar_platform_usuario.sh <usuario> [ambiente]
# Ejemplo: ./scripts/ejecutar_platform_usuario.sh cristian qa

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

# Validar argumentos
if [ -z "$1" ]; then
    echo -e "${RED}❌ Error: Debes especificar un usuario${NC}"
    echo "Uso: $0 <usuario> [ambiente]"
    echo "Usuarios disponibles: cristian, gestor, rector, rector_torres, coordinador_torres"
    exit 1
fi

USER_KEY="$1"
ENVIRONMENT="${2:-qa}"

# Validar usuario
VALID_USERS=("cristian" "gestor" "rector" "rector_torres" "coordinador_torres")
if [[ ! " ${VALID_USERS[@]} " =~ " ${USER_KEY} " ]]; then
    echo -e "${RED}❌ Error: Usuario inválido: ${USER_KEY}${NC}"
    echo "Usuarios válidos: ${VALID_USERS[*]}"
    exit 1
fi

# Validar ambiente
if [[ ! "$ENVIRONMENT" =~ ^(qa|pro)$ ]]; then
    echo -e "${RED}❌ Error: Ambiente inválido: ${ENVIRONMENT}${NC}"
    echo "Ambientes válidos: qa, pro"
    exit 1
fi

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🧪 PLATFORM - Usuario: ${USER_KEY}                    ${NC}"
echo -e "${CYAN}║              Ambiente: ${ENVIRONMENT^^}                    ${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Configurar variables de entorno
export ENVIRONMENT="$ENVIRONMENT"
export HEADLESS="True"
export RELEASE_NAME="PLATFORM_${USER_KEY}_${ENVIRONMENT^^}_$(date +%Y%m%d_%H%M%S)"

# Directorio base del proyecto
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Iniciar cronómetro
START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Ejecutando pruebas de Platform para usuario: ${USER_KEY}${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Ejecutar prueba específica del usuario
pytest tests/test_usuarios_modulos_completo.py::TestUsuariosModulosCompleto::test_usuario_navega_modulos \
    -v \
    --timeout=600 \
    --tb=short \
    --html="reports/report_platform_${USER_KEY}_${ENVIRONMENT}.html" \
    --self-contained-html \
    -k "usuarios_modulos and ${USER_KEY}" \
    -m "qa" \
    || {
    echo -e "${YELLOW}⚠️  La prueba puede haber fallado${NC}"
    EXIT_CODE=1
}

# Calcular tiempo
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✨ Prueba completada${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Tiempo de ejecución: ${MINUTES}m ${SECONDS}s${NC}"
echo ""

# Mostrar screenshots
SCREENSHOT_DIR="reports/screenshots/${USER_KEY}"
if [ -d "$SCREENSHOT_DIR" ]; then
    COUNT=$(ls -1 "$SCREENSHOT_DIR"/*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
    echo -e "${GREEN}📸 Screenshots generados: ${COUNT}${NC}"
    echo -e "${BLUE}   📁 ${SCREENSHOT_DIR}${NC}"
fi

# Mostrar reporte
REPORT_FILE="reports/report_platform_${USER_KEY}_${ENVIRONMENT}.html"
if [ -f "$REPORT_FILE" ]; then
    echo ""
    echo -e "${GREEN}📄 Reporte: ${REPORT_FILE}${NC}"
fi

echo ""
exit ${EXIT_CODE:-0}

