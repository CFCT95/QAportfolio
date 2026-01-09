#!/bin/bash
# Script para ejecutar la prueba de usuarios navegando por módulos
# Ideal para demostraciones en vivo - muestra screenshots organizados por usuario

set +e

# Colores para la salida
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     👥 PRUEBA: USUARIOS Y MÓDULOS                        ║${NC}"
echo -e "${CYAN}║              iM-PROVE - Sistema de QA                   ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar que existe el entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  No se encontró el entorno virtual${NC}"
    echo "   Ejecuta primero: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activar entorno virtual
echo -e "${YELLOW}Activando entorno virtual...${NC}"
source venv/bin/activate

# Configurar variables para QA
export HEADLESS="True"
export ENVIRONMENT="qa"
export RELEASE_NAME="DEMO_$(date +%Y%m%d_%H%M%S)"

echo -e "${GREEN}Configuración:${NC}"
echo -e "   • Ambiente: ${CYAN}QA${NC}"
echo -e "   • Modo: ${CYAN}Headless${NC}"
echo -e "   • Prueba: ${CYAN}Usuarios navegando por módulos${NC}"
echo ""

# Limpiar screenshots anteriores (opcional)
read -p "¿Deseas limpiar screenshots anteriores? (s/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Ss]$ ]]; then
    echo -e "${YELLOW}Limpiando screenshots anteriores...${NC}"
    rm -rf reports/screenshots/*
    echo -e "${GREEN}✅ Screenshots anteriores eliminados${NC}"
    echo ""
fi

# Iniciar cronómetro
START_TIME=$(date +%s)

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Ejecutando prueba de usuarios y módulos...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${CYAN}Esta prueba verificará:${NC}"
echo -e "   • Login de 3 usuarios (cristian, rector_torres, coordinador_torres)"
echo -e "   • Navegación por módulos principales"
echo -e "   • Screenshots organizados por carpeta de usuario"
echo ""

# Ejecutar la prueba de usuarios y módulos
pytest tests/test_usuarios_modulos_completo.py \
    -v \
    --timeout=600 \
    --tb=short \
    --html=reports/report_usuarios_modulos.html \
    --self-contained-html \
    -k "usuarios_modulos" \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas pueden haber fallado${NC}"
}

# Calcular tiempo de ejecución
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

# Mostrar información de screenshots por usuario
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}📸 Screenshots generados por usuario:${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

for usuario_dir in reports/screenshots/*/; do
    if [ -d "$usuario_dir" ]; then
        usuario=$(basename "$usuario_dir")
        count=$(ls -1 "$usuario_dir"*.png 2>/dev/null | wc -l | tr -d ' ' || echo "0")
        if [ "$count" -gt 0 ]; then
            echo -e "${GREEN}   👤 ${usuario}:${NC} ${count} screenshots"
            echo -e "${BLUE}      📁 ${usuario_dir}${NC}"
        fi
    fi
done

echo ""

# Mostrar información del reporte
REPORTE_HTML="reports/report_usuarios_modulos.html"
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
    
    # Abrir reporte automáticamente si es posible
    if command -v open >/dev/null 2>&1; then
        read -p "¿Deseas abrir el reporte HTML ahora? (s/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Ss]$ ]]; then
            echo -e "${GREEN}Abriendo reporte HTML...${NC}"
            open "$REPORTE_HTML"
        fi
    fi
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
fi

echo ""
echo -e "${GREEN}✨ Proceso completado${NC}"
echo ""
echo -e "${CYAN}💡 Tip: Los screenshots están organizados por usuario en:${NC}"
echo -e "${BLUE}   reports/screenshots/[usuario]/${NC}"
echo ""

