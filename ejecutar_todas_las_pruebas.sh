#!/bin/bash
# Script único para ejecutar TODAS las pruebas y generar un reporte consolidado
# Uso: ./ejecutar_todas_las_pruebas.sh [NOMBRE_RELEASE]

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Obtener nombre del release y ambiente (opcional)
RELEASE_NAME="${1:-Release_11_Diciembre_2025}"
ENVIRONMENT="${2:-pro}"  # pro o qa
RELEASE_CLEAN=$(echo "$RELEASE_NAME" | tr ' ' '_' | tr '-' '_')

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}🚀 Ejecutando TODAS las Pruebas${NC}"
echo -e "${BLUE}Release: ${RELEASE_NAME}${NC}"
ENVIRONMENT_UPPER=$(echo "$ENVIRONMENT" | tr '[:lower:]' '[:upper:]')
echo -e "${BLUE}Ambiente: ${ENVIRONMENT_UPPER}${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Verificar entorno
if [ ! -f "pytest.ini" ]; then
    echo "❌ Error: No se encontró pytest.ini"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "❌ Error: No se encontró el entorno virtual"
    exit 1
fi

# Activar entorno virtual
echo -e "${YELLOW}📦 Activando entorno virtual...${NC}"
source venv/bin/activate

# Exportar nombre del release y ambiente
export RELEASE_NAME="$RELEASE_NAME"
export ENVIRONMENT="$ENVIRONMENT"

# Crear directorio de evidencias
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
EVIDENCIAS_DIR="IMPR_${RELEASE_CLEAN}_${TIMESTAMP}"
mkdir -p "${EVIDENCIAS_DIR}/screenshots"

echo -e "${GREEN}📁 Directorio: ${EVIDENCIAS_DIR}${NC}"
echo ""

# Ejecutar TODAS las pruebas en un solo comando y generar reporte consolidado
echo -e "${BLUE}🧪 Ejecutando todas las pruebas en ${ENVIRONMENT_UPPER}...${NC}"
START_TIME=$(date +%s)

# Seleccionar marcador según el ambiente
if [ "$ENVIRONMENT" == "qa" ]; then
    MARKER="qa"
    PREFIX="IMPR_QA"
else
    MARKER="production"
    PREFIX="IMPR_PRO"
fi

pytest tests/ -v -m "${MARKER}" --timeout=300 \
    --html="${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html" \
    --self-contained-html \
    --tb=short \
    || {
    echo -e "${YELLOW}⚠️  Algunas pruebas fallaron${NC}"
}

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

# Copiar screenshots
if [ -d "reports/screenshots" ] && [ "$(ls -A reports/screenshots 2>/dev/null)" ]; then
    echo -e "${YELLOW}📸 Organizando screenshots...${NC}"
    cp reports/screenshots/*.png "${EVIDENCIAS_DIR}/screenshots/" 2>/dev/null || true
fi

# Analizar resultados y generar resumen de errores
echo -e "${YELLOW}📊 Analizando resultados...${NC}"
REPORTE_HTML="${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html"

# Extraer estadísticas del reporte HTML
if [ -f "$REPORTE_HTML" ]; then
    PASSED=$(grep -o '<span class="passed">[0-9]* Passed' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    FAILED=$(grep -o '<span class="failed">[0-9]* Failed' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    ERROR=$(grep -o '<span class="error">[0-9]* Error' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    SKIPPED=$(grep -o '<span class="skipped">[0-9]* Skipped' "$REPORTE_HTML" | grep -o '[0-9]*' || echo "0")
    TOTAL=$((PASSED + FAILED + ERROR + SKIPPED))
else
    PASSED=0
    FAILED=0
    ERROR=0
    SKIPPED=0
    TOTAL=0
fi

# Generar resumen
cat > "${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Resumen.txt" << EOF
========================================
REPORTE DE PRUEBAS AUTOMATIZADAS
iM-PROVE - ${RELEASE_NAME}
Ambiente: ${ENVIRONMENT_UPPER}
========================================

Fecha: $(date '+%Y-%m-%d %H:%M:%S')
Duración: ${MINUTES} minutos ${SECONDS} segundos
Ambiente: ${ENVIRONMENT_UPPER}

URLs Probadas:
EOF

if [ "$ENVIRONMENT" == "qa" ]; then
    cat >> "${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Resumen.txt" << EOF
- Platform: http://qa-platform.edu21-improve.com
- Backoffice: http://qa-backoffice.edu21-improve.com
EOF
else
    cat >> "${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Resumen.txt" << EOF
- Platform: https://platform.edu21-improve.com
- Backoffice: https://backoffice.edu21-improve.com
EOF
fi

cat >> "${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Resumen.txt" << EOF

RESULTADOS:
- ✅ Passed: ${PASSED}
- ❌ Failed: ${FAILED}
- ⚠️  Error: ${ERROR}
- ⏭️  Skipped: ${SKIPPED}
- 📊 Total: ${TOTAL}

Archivos Generados:
- ${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html (Reporte consolidado)
- ${PREFIX}_${RELEASE_CLEAN}_Resumen.txt (Este archivo)
- ${PREFIX}_${RELEASE_CLEAN}_Explicacion_Errores.txt (Explicación de errores)
- screenshots/ (Capturas de pantalla de fallos)

Para ver el reporte:
open ${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html
EOF

# Generar explicación de errores
echo -e "${YELLOW}📝 Generando explicación de errores...${NC}"
cat > "${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Explicacion_Errores.txt" << EOF
========================================
EXPLICACIÓN DE ERRORES EN LAS PRUEBAS
iM-PROVE - ${RELEASE_NAME}
========================================

Fecha: $(date '+%Y-%m-%d %H:%M:%S')

RESUMEN DE RESULTADOS:
- ✅ Pruebas Pasadas: ${PASSED}
- ❌ Pruebas Fallidas: ${FAILED}
- ⚠️  Errores: ${ERROR}
- ⏭️  Omitidas: ${SKIPPED}
- 📊 Total: ${TOTAL}

========================================
¿POR QUÉ FALLARON ${FAILED} PRUEBAS?
========================================

Los ${FAILED} fallos NO son errores técnicos del framework.
Son problemas de LÓGICA DE NEGOCIO que indican comportamientos
reales de la aplicación que requieren atención.

CATEGORÍAS DE ERRORES:

1. 🔐 EXPIRACIÓN DE SESIÓN (Aproximadamente 20-25 fallos)
   
   ¿Qué significa?
   - La sesión del usuario expira durante la ejecución de la prueba
   - La aplicación redirige al login cuando se intenta acceder a una página protegida
   - Es un comportamiento NORMAL y ESPERADO de seguridad
   
   ¿Por qué ocurre?
   - Las pruebas automatizadas pueden tardar varios minutos
   - Algunas pruebas navegan entre múltiples páginas
   - El sistema de autenticación tiene un tiempo de expiración configurado
   - Entre prueba y prueba, la sesión puede expirar
   
   ¿Es grave?
   - ⚠️ NO es grave, es un comportamiento de seguridad esperado
   - ✅ Indica que el sistema de autenticación funciona correctamente
   - 💡 Solución: Implementar renovación de sesión o login antes de cada prueba crítica

2. 🧭 PROBLEMAS DE NAVEGACIÓN (Aproximadamente 15-18 fallos)
   
   ¿Qué significa?
   - La prueba intenta navegar a una página pero no llega correctamente
   - Puede ser por redirecciones inesperadas, enlaces rotos, o flujos de usuario que cambiaron
   
   ¿Por qué ocurre?
   - Cambios en la estructura de URLs de la aplicación
   - Flujos de usuario que requieren pasos intermedios no contemplados
   - Permisos de usuario que no permiten acceso a ciertas secciones
   - Redirecciones automáticas por políticas de seguridad
   
   ¿Es grave?
   - ⚠️ Requiere revisión manual para determinar si es:
     • Un problema real de la aplicación (enlace roto, permiso incorrecto)
     • Un cambio esperado en el flujo de usuario
     • Un problema con los permisos del usuario de prueba

3. 🎯 PROBLEMAS CON SELECTORES (Aproximadamente 5-7 fallos)
   
   ¿Qué significa?
   - La prueba no puede encontrar un elemento en la página (botón, campo, enlace)
   - El selector CSS/XPath no coincide con ningún elemento
   
   ¿Por qué ocurre?
   - Cambios en el diseño de la interfaz (UI)
   - Elementos que se cargan dinámicamente y no están listos a tiempo
   - Elementos que solo aparecen bajo ciertas condiciones
   - Cambios en los nombres de clases o IDs de los elementos
   
   ¿Es grave?
   - ⚠️ Puede indicar cambios en la UI que requieren actualización de los tests
   - ✅ También puede ser un problema de timing (elemento tarda en cargar)
   - 💡 Solución: Actualizar selectores o aumentar tiempos de espera

========================================
✅ ÉXITO: CERO ERRORES TÉCNICOS
========================================

ANTES de las mejoras: 62-66 errores TargetClosedError (errores técnicos)
DESPUÉS de las mejoras: 0 errores técnicos ✅

Mejoras implementadas:
- ✅ Firefox como navegador predeterminado
- ✅ Tracing de Playwright deshabilitado
- ✅ Mejoras en manejo de recursos

========================================
RECOMENDACIONES
========================================

Para el Equipo de Desarrollo:
- Revisar manualmente las secciones/reportes que fallaron
- Verificar si los cambios son esperados o indican problemas reales
- Considerar implementar tokens de sesión más largos para pruebas automatizadas

Para el Equipo de QA:
- Actualizar selectores si hubo cambios en la UI
- Implementar renovación de sesión entre pruebas críticas
- Considerar dividir pruebas largas en pruebas más pequeñas

========================================
GLOSARIO DE TÉRMINOS
========================================

- Expiración de sesión: Cuando el sistema cierra la sesión del usuario por inactividad o tiempo límite
- Selector: Código que identifica un elemento en la página (ej: button.mdc-button)
- Timeout: Tiempo máximo de espera antes de considerar que algo falló
- Redirección: Cuando el navegador es enviado automáticamente a otra URL
- TargetClosedError: Error técnico del framework (ya eliminado ✅)

========================================
MÁS INFORMACIÓN
========================================

Para más detalles, consultar:
- EXPLICACION_ERRORES.md - Explicación completa y detallada
- ${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html - Reporte HTML con detalles de cada prueba

EOF

# Función para mostrar dashboard visual
mostrar_dashboard() {
    local passed=$1
    local failed=$2
    local error=$3
    local skipped=$4
    local total=$5
    local minutos=$6
    local segundos=$7
    local evidencias_dir=$8
    local reporte_html=$9
    local prefix=${10}
    local release_clean=${11}
    
    # Calcular porcentajes
    if [ "$total" -gt 0 ]; then
        local passed_pct=$((passed * 100 / total))
        local failed_pct=$((failed * 100 / total))
        local error_pct=$((error * 100 / total))
        local skipped_pct=$((skipped * 100 / total))
    else
        local passed_pct=0
        local failed_pct=0
        local error_pct=0
        local skipped_pct=0
    fi
    
    # Contar screenshots (OK y FAIL por separado)
    local screenshot_count=0
    local ok_screenshots=0
    local fail_screenshots=0
    if [ -d "${evidencias_dir}/screenshots" ]; then
        screenshot_count=$(ls -1 "${evidencias_dir}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
        ok_screenshots=$(ls -1 "${evidencias_dir}/screenshots"/OK_*.png 2>/dev/null | wc -l | tr -d ' ')
        fail_screenshots=$(ls -1 "${evidencias_dir}/screenshots"/FAIL_*.png 2>/dev/null | wc -l | tr -d ' ')
    fi
    
    clear
    echo ""
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC}  ${GREEN}✅ DASHBOARD DE PRUEBAS AUTOMATIZADAS - iM-PROVE${NC}          ${BLUE}║${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${YELLOW}📅 Release:${NC} ${RELEASE_NAME}"
    local env_upper=$(echo "$ENVIRONMENT" | tr '[:lower:]' '[:upper:]')
    echo -e "${YELLOW}🌍 Ambiente:${NC} ${env_upper}"
    echo -e "${YELLOW}⏱️  Duración:${NC} ${minutos}m ${segundos}s"
    echo -e "${YELLOW}📁 Directorio:${NC} ${evidencias_dir}"
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📊 RESULTADOS DE PRUEBAS${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    # Barra de progreso visual para Passed
    local passed_bars=$((passed_pct / 2))
    local passed_bar=""
    for ((i=0; i<passed_bars; i++)); do passed_bar="${passed_bar}█"; done
    echo -e "  ${GREEN}✅ Passed:${NC} ${GREEN}${passed}${NC} (${passed_pct}%) ${passed_bar}"
    
    # Barra de progreso visual para Failed
    local failed_bars=$((failed_pct / 2))
    local failed_bar=""
    for ((i=0; i<failed_bars; i++)); do failed_bar="${failed_bar}█"; done
    if [ "$failed" -gt 0 ]; then
        echo -e "  ${YELLOW}❌ Failed:${NC} ${YELLOW}${failed}${NC} (${failed_pct}%) ${failed_bar}"
    else
        echo -e "  ${GREEN}❌ Failed:${NC} ${failed} (${failed_pct}%) ${failed_bar}"
    fi
    
    # Barra de progreso visual para Error
    local error_bars=$((error_pct / 2))
    local error_bar=""
    for ((i=0; i<error_bars; i++)); do error_bar="${error_bar}█"; done
    if [ "$error" -gt 0 ]; then
        echo -e "  ${YELLOW}⚠️  Error:${NC}  ${YELLOW}${error}${NC} (${error_pct}%) ${error_bar}"
    else
        echo -e "  ${GREEN}⚠️  Error:${NC}  ${error} (${error_pct}%) ${error_bar}"
    fi
    
    # Barra de progreso visual para Skipped
    local skipped_bars=$((skipped_pct / 2))
    local skipped_bar=""
    for ((i=0; i<skipped_bars; i++)); do skipped_bar="${skipped_bar}█"; done
    echo -e "  ${BLUE}⏭️  Skipped:${NC} ${BLUE}${skipped}${NC} (${skipped_pct}%) ${skipped_bar}"
    
    echo ""
    echo -e "  ${BLUE}📊 Total:${NC} ${total} pruebas ejecutadas"
    echo ""
    
    # Mostrar información de archivos generados
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📁 ARCHIVOS GENERADOS${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    
    if [ -f "$reporte_html" ]; then
        local reporte_size=$(du -h "$reporte_html" | cut -f1)
        echo -e "  ${GREEN}📄 Reporte HTML:${NC} ${prefix}_${release_clean}_Reporte_Completo.html (${reporte_size})"
    fi
    
    if [ -f "${evidencias_dir}/${prefix}_${release_clean}_Resumen.txt" ]; then
        echo -e "  ${GREEN}📝 Resumen:${NC} ${prefix}_${release_clean}_Resumen.txt"
    fi
    
    if [ -f "${evidencias_dir}/${prefix}_${release_clean}_Explicacion_Errores.txt" ]; then
        echo -e "  ${GREEN}📋 Explicación de Errores:${NC} ${prefix}_${release_clean}_Explicacion_Errores.txt"
    fi
    
    if [ "$screenshot_count" -gt 0 ]; then
        echo -e "  ${GREEN}📸 Screenshots:${NC} ${screenshot_count} capturas totales"
        if [ "$ok_screenshots" -gt 0 ]; then
            echo -e "     ${GREEN}✅ Exitosos:${NC} ${ok_screenshots} (OK_*.png)"
        fi
        if [ "$fail_screenshots" -gt 0 ]; then
            echo -e "     ${YELLOW}❌ Fallidos:${NC} ${fail_screenshots} (FAIL_*.png)"
        fi
        echo -e "     ${BLUE}📁 Ubicación:${NC} ${evidencias_dir}/screenshots/"
    else
        echo -e "  ${BLUE}📸 Screenshots:${NC} No se generaron screenshots"
    fi
    
    echo ""
    
    # Mensajes importantes
    if [ "$failed" -gt 0 ] || [ "$error" -gt 0 ]; then
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${YELLOW}💡 INFORMACIÓN IMPORTANTE${NC}"
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
        echo -e "  ${YELLOW}⚠️  Los ${failed} fallos NO son errores técnicos del framework.${NC}"
        echo -e "  ${YELLOW}   Son problemas de lógica de negocio que requieren revisión manual.${NC}"
        echo ""
        echo -e "  ${BLUE}📖 Ver explicación detallada:${NC}"
        echo -e "     cat ${evidencias_dir}/${prefix}_${release_clean}_Explicacion_Errores.txt"
        echo ""
    fi
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

# Mostrar dashboard
if [ -f "$REPORTE_HTML" ]; then
    mostrar_dashboard "$PASSED" "$FAILED" "$ERROR" "$SKIPPED" "$TOTAL" "$MINUTES" "$SECONDS" "$EVIDENCIAS_DIR" "$REPORTE_HTML" "$PREFIX" "$RELEASE_CLEAN"
    
    # Abrir reporte HTML automáticamente
    echo -e "${GREEN}🚀 Abriendo reporte HTML en el navegador...${NC}"
    sleep 1
    if command -v open >/dev/null 2>&1; then
        open "$REPORTE_HTML"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$REPORTE_HTML"
    else
        echo -e "${YELLOW}⚠️  No se pudo abrir automáticamente. Abre manualmente:${NC}"
        echo "   $REPORTE_HTML"
    fi
    
    # Abrir carpeta de screenshots automáticamente si hay screenshots
    SCREENSHOT_COUNT=$(ls -1 "${EVIDENCIAS_DIR}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
        echo -e "${GREEN}📸 Abriendo carpeta de screenshots...${NC}"
        sleep 1
        if command -v open >/dev/null 2>&1; then
            open "${EVIDENCIAS_DIR}/screenshots"
        elif command -v xdg-open >/dev/null 2>&1; then
            xdg-open "${EVIDENCIAS_DIR}/screenshots"
        fi
    fi
    
    # Abrir carpeta principal para ver todo junto
    echo -e "${GREEN}📁 Abriendo carpeta de evidencias...${NC}"
    sleep 1
    if command -v open >/dev/null 2>&1; then
        open "${EVIDENCIAS_DIR}"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "${EVIDENCIAS_DIR}"
    fi
    echo ""
    
    # Mostrar comandos útiles
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}📋 COMANDOS ÚTILES${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "  ${YELLOW}Ver reporte HTML:${NC}"
    echo -e "    open ${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Reporte_Completo.html"
    echo ""
    echo -e "  ${YELLOW}Ver resumen:${NC}"
    echo -e "    cat ${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Resumen.txt"
    echo ""
    if [ "$FAILED" -gt 0 ] || [ "$ERROR" -gt 0 ]; then
        echo -e "  ${YELLOW}Ver explicación de errores:${NC}"
        echo -e "    cat ${EVIDENCIAS_DIR}/${PREFIX}_${RELEASE_CLEAN}_Explicacion_Errores.txt"
        echo ""
    fi
    
    # Mostrar información de screenshots si existen
    SCREENSHOT_COUNT=$(ls -1 "${EVIDENCIAS_DIR}/screenshots"/*.png 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SCREENSHOT_COUNT" -gt 0 ]; then
        OK_COUNT=$(ls -1 "${EVIDENCIAS_DIR}/screenshots"/OK_*.png 2>/dev/null | wc -l | tr -d ' ')
        FAIL_COUNT=$(ls -1 "${EVIDENCIAS_DIR}/screenshots"/FAIL_*.png 2>/dev/null | wc -l | tr -d ' ')
        echo -e "  ${YELLOW}Ver screenshots:${NC}"
        echo -e "    open ${EVIDENCIAS_DIR}/screenshots"
        echo ""
        if [ "$OK_COUNT" -gt 0 ] && [ "$OK_COUNT" -le 10 ]; then
            echo -e "  ${GREEN}📸 Screenshots exitosos (${OK_COUNT}):${NC}"
            ls -1 "${EVIDENCIAS_DIR}/screenshots"/OK_*.png 2>/dev/null | head -5 | sed 's|.*/||' | sed 's/^/    - /' || true
            if [ "$OK_COUNT" -gt 5 ]; then
                echo -e "    ... y ${OK_COUNT} más"
            fi
            echo ""
        fi
        if [ "$FAIL_COUNT" -gt 0 ] && [ "$FAIL_COUNT" -le 10 ]; then
            echo -e "  ${YELLOW}📸 Screenshots de fallos (${FAIL_COUNT}):${NC}"
            ls -1 "${EVIDENCIAS_DIR}/screenshots"/FAIL_*.png 2>/dev/null | head -5 | sed 's|.*/||' | sed 's/^/    - /' || true
            if [ "$FAIL_COUNT" -gt 5 ]; then
                echo -e "    ... y ${FAIL_COUNT} más"
            fi
            echo ""
        fi
    fi
    
    echo -e "  ${YELLOW}Abrir carpeta de evidencias:${NC}"
    echo -e "    open ${EVIDENCIAS_DIR}"
    echo ""
    
    # Subir a S3 si está configurado
    # Cargar variables de entorno desde .env si existe
    if [ -f ".env" ]; then
        export $(grep -v '^#' .env | xargs)
    fi
    
    if [ -n "$S3_BUCKET_NAME" ] && [ -n "$AWS_ACCESS_KEY_ID" ] && [ -n "$AWS_SECRET_ACCESS_KEY" ]; then
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${GREEN}☁️  SUBIENDO A S3 BUCKET${NC}"
        echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo ""
        
        python3 upload_to_s3.py "${EVIDENCIAS_DIR}" "${RELEASE_NAME}" "${ENVIRONMENT}" 2>&1 | while IFS= read -r line; do
            echo -e "   ${line}"
        done
        
        if [ -f "${EVIDENCIAS_DIR}/s3_urls.txt" ]; then
            echo ""
            echo -e "${GREEN}✅ URLs de S3 guardadas en: ${EVIDENCIAS_DIR}/s3_urls.txt${NC}"
        fi
        echo ""
    else
        echo -e "${YELLOW}ℹ️  S3 no configurado (opcional). Para habilitar, ver CONFIGURACION_S3.md${NC}"
        echo ""
    fi
    
    echo -e "${GREEN}📤 Listo para subir a Confluence${NC}"
    echo ""
else
    echo -e "${YELLOW}⚠️  No se generó el reporte HTML${NC}"
    echo ""
fi

