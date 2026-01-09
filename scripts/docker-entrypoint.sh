#!/bin/bash
# Script de entrada para el contenedor Docker
# Maneja la ejecución de pruebas según los argumentos proporcionados

set -e

# Colores para logs
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🐳 QA Automation Container - AWS Fargate            ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Función de ayuda
show_help() {
    echo "Uso: docker-entrypoint.sh <comando> [argumentos]"
    echo ""
    echo "Comandos disponibles:"
    echo "  platform <usuario> [ambiente]  - Ejecutar pruebas de Platform para un usuario"
    echo "  backoffice <usuario> [ambiente] - Ejecutar pruebas de Backoffice para un usuario"
    echo "  all [ambiente]                 - Ejecutar todas las pruebas"
    echo "  help                           - Mostrar esta ayuda"
    echo ""
    echo "Ejemplos:"
    echo "  docker-entrypoint.sh platform cristian qa"
    echo "  docker-entrypoint.sh backoffice cristian qa"
    echo "  docker-entrypoint.sh all qa"
    echo ""
}

# Validar variables de entorno críticas
if [ -z "$ENVIRONMENT" ]; then
    export ENVIRONMENT="${2:-qa}"
fi

export HEADLESS="True"
export PYTHONUNBUFFERED=1

# Cambiar al directorio de trabajo
cd /app

# Procesar comando
COMMAND="${1:-help}"

case "$COMMAND" in
    platform)
        if [ -z "$2" ]; then
            echo -e "${RED}❌ Error: Debes especificar un usuario${NC}"
            show_help
            exit 1
        fi
        USER_KEY="$2"
        ENV="${3:-${ENVIRONMENT}}"
        echo -e "${GREEN}🚀 Ejecutando pruebas de Platform para usuario: ${USER_KEY}${NC}"
        echo -e "${CYAN}   Ambiente: ${ENV}${NC}"
        echo ""
        ./scripts/ejecutar_platform_usuario.sh "$USER_KEY" "$ENV"
        ;;
    
    backoffice)
        if [ -z "$2" ]; then
            echo -e "${RED}❌ Error: Debes especificar un usuario${NC}"
            show_help
            exit 1
        fi
        USER_KEY="$2"
        ENV="${3:-${ENVIRONMENT}}"
        echo -e "${GREEN}🚀 Ejecutando pruebas de Backoffice para usuario: ${USER_KEY}${NC}"
        echo -e "${CYAN}   Ambiente: ${ENV}${NC}"
        echo ""
        ./scripts/ejecutar_backoffice_usuario.sh "$USER_KEY" "$ENV"
        ;;
    
    all)
        ENV="${2:-${ENVIRONMENT}}"
        echo -e "${GREEN}🚀 Ejecutando todas las pruebas${NC}"
        echo -e "${CYAN}   Ambiente: ${ENV}${NC}"
        echo ""
        ./scripts/ejecutar_todos_usuarios.sh "$ENV"
        ;;
    
    help|*)
        show_help
        exit 0
        ;;
esac

# Subir reportes a S3 si está configurado
if [ "$UPLOAD_TO_S3" = "true" ] && [ -n "$S3_BUCKET_NAME" ]; then
    echo ""
    echo -e "${CYAN}📤 Subiendo reportes a S3...${NC}"
    python upload_to_s3.py || echo -e "${YELLOW}⚠️  Error al subir a S3 (continuando...)${NC}"
fi

echo ""
echo -e "${GREEN}✅ Proceso completado${NC}"

