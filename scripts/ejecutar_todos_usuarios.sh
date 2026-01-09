#!/bin/bash
# Script para ejecutar todas las pruebas de todas las aplicaciones y usuarios
# Uso: ./scripts/ejecutar_todos_usuarios.sh [ambiente]
# Ejemplo: ./scripts/ejecutar_todos_usuarios.sh qa

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

ENVIRONMENT="${1:-qa}"

# Validar ambiente
if [[ ! "$ENVIRONMENT" =~ ^(qa|pro)$ ]]; then
    echo -e "${RED}❌ Error: Ambiente inválido: ${ENVIRONMENT}${NC}"
    echo "Ambientes válidos: qa, pro"
    exit 1
fi

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🚀 EJECUTAR TODAS LAS PRUEBAS                         ║${NC}"
echo -e "${CYAN}║              Ambiente: ${ENVIRONMENT^^}                    ${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Directorio base
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_DIR"

# Usuarios de Platform
PLATFORM_USERS=("cristian" "gestor" "rector" "rector_torres" "coordinador_torres")

# Usuarios de Backoffice
BACKOFFICE_USERS=("cristian")

# Iniciar cronómetro total
TOTAL_START_TIME=$(date +%s)

# Contadores
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📋 PLAN DE EJECUCIÓN${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${CYAN}Platform (${#PLATFORM_USERS[@]} usuarios):${NC}"
for user in "${PLATFORM_USERS[@]}"; do
    echo -e "   • ${user}"
done
echo ""
echo -e "${CYAN}Backoffice (${#BACKOFFICE_USERS[@]} usuario):${NC}"
for user in "${BACKOFFICE_USERS[@]}"; do
    echo -e "   • ${user}"
done
echo ""

# Ejecutar pruebas de Platform
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🧪 EJECUTANDO PRUEBAS DE PLATFORM${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for user in "${PLATFORM_USERS[@]}"; do
    echo -e "${CYAN}▶️  Ejecutando Platform - ${user}...${NC}"
    if "$SCRIPT_DIR/ejecutar_platform_usuario.sh" "$user" "$ENVIRONMENT"; then
        ((PASSED_TESTS++))
        echo -e "${GREEN}✅ Platform - ${user}: PASSED${NC}"
    else
        ((FAILED_TESTS++))
        echo -e "${RED}❌ Platform - ${user}: FAILED${NC}"
    fi
    ((TOTAL_TESTS++))
    echo ""
done

# Ejecutar pruebas de Backoffice
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🧪 EJECUTANDO PRUEBAS DE BACKOFFICE${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for user in "${BACKOFFICE_USERS[@]}"; do
    echo -e "${CYAN}▶️  Ejecutando Backoffice - ${user}...${NC}"
    if "$SCRIPT_DIR/ejecutar_backoffice_usuario.sh" "$user" "$ENVIRONMENT"; then
        ((PASSED_TESTS++))
        echo -e "${GREEN}✅ Backoffice - ${user}: PASSED${NC}"
    else
        ((FAILED_TESTS++))
        echo -e "${RED}❌ Backoffice - ${user}: FAILED${NC}"
    fi
    ((TOTAL_TESTS++))
    echo ""
done

# Calcular tiempo total
TOTAL_END_TIME=$(date +%s)
TOTAL_DURATION=$((TOTAL_END_TIME - TOTAL_START_TIME))
TOTAL_MINUTES=$((TOTAL_DURATION / 60))
TOTAL_SECONDS=$((TOTAL_DURATION % 60))

# Resumen final
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📊 RESUMEN FINAL${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}Total de pruebas: ${TOTAL_TESTS}${NC}"
echo -e "${GREEN}✅ Exitosas: ${PASSED_TESTS}${NC}"
echo -e "${RED}❌ Fallidas: ${FAILED_TESTS}${NC}"
echo -e "${CYAN}⏱️  Tiempo total: ${TOTAL_MINUTES}m ${TOTAL_SECONDS}s${NC}"
echo ""

# Determinar código de salida
if [ $FAILED_TESTS -gt 0 ]; then
    echo -e "${RED}❌ Algunas pruebas fallaron${NC}"
    exit 1
else
    echo -e "${GREEN}✅ Todas las pruebas pasaron${NC}"
    exit 0
fi

