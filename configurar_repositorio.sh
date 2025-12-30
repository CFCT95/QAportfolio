#!/bin/bash
# Script para configurar el repositorio de Bitbucket automáticamente

echo "🔧 Configurando repositorio de Bitbucket..."
echo ""

# Verificar si ya es un repositorio git
if [ -d .git ]; then
    echo "✅ Git ya está inicializado"
else
    echo "📦 Inicializando Git..."
    git init
    echo "✅ Git inicializado"
fi

# Verificar si el remoto ya existe
if git remote get-url origin > /dev/null 2>&1; then
    echo "✅ Remoto 'origin' ya configurado:"
    git remote get-url origin
    echo ""
    read -p "¿Deseas reconfigurarlo? (s/N): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        git remote remove origin
        git remote add origin https://bitbucket.org/project-tools-santillana/improve-automation.git
        echo "✅ Remoto reconfigurado"
    fi
else
    echo "🔗 Configurando remoto..."
    git remote add origin https://bitbucket.org/project-tools-santillana/improve-automation.git
    echo "✅ Remoto configurado"
fi

echo ""
echo "📋 Estado actual del repositorio:"
git status --short | head -20

echo ""
echo "✅ Configuración completada"
echo ""
echo "📝 Próximos pasos:"
echo "   1. Revisar los archivos que se van a agregar: git status"
echo "   2. Agregar archivos: git add ."
echo "   3. Hacer commit: git commit -m 'Initial commit'"
echo "   4. Hacer push: git push -u origin main"
echo ""
echo "📖 Para más detalles, ver: CONFIGURACION_REPOSITORIO.md"
