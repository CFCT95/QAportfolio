#!/bin/bash
# Script para abrir el reporte HTML del dashboard

REPORTE_HTML="reports/report.html"

echo "📊 ABRIENDO REPORTE HTML DEL DASHBOARD"
echo "======================================"
echo ""

# Verificar si existe el reporte
if [ ! -f "$REPORTE_HTML" ]; then
    echo "❌ Error: No se encontró el reporte HTML"
    echo ""
    echo "💡 Para generar el reporte, ejecuta:"
    echo "   source venv/bin/activate"
    echo "   pytest tests/test_produccion.py::TestProduccion::test_platform_login -v --html=reports/report.html --self-contained-html -k 'cristian_profesor and production'"
    echo ""
    exit 1
fi

echo "✅ Reporte encontrado: $REPORTE_HTML"
echo ""

# Abrir en el navegador según el sistema operativo
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    echo "🚀 Abriendo en Safari/Chrome..."
    open "$REPORTE_HTML"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    echo "🚀 Abriendo en el navegador predeterminado..."
    xdg-open "$REPORTE_HTML" 2>/dev/null || sensible-browser "$REPORTE_HTML" 2>/dev/null
else
    # Windows u otro
    echo "⚠️  Sistema operativo no reconocido"
    echo "💡 Abre manualmente: $REPORTE_HTML"
    exit 1
fi

echo ""
echo "✅ Reporte abierto en el navegador"
echo ""
echo "📋 El dashboard muestra:"
echo "   • Resumen de pruebas (Passed/Failed/Skipped)"
echo "   • Detalles de cada prueba"
echo "   • Screenshots adjuntos"
echo "   • Errores y logs"
echo ""
echo "💡 Ruta completa del archivo:"
echo "   $(pwd)/$REPORTE_HTML"
echo ""

