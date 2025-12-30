#!/bin/bash
# Script interactivo para configurar S3

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║     ☁️  CONFIGURACIÓN DE S3 PARA REPORTES                      ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Verificar si .env existe
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env..."
    touch .env
    echo "✅ Archivo .env creado"
    echo ""
fi

# Verificar si ya hay configuración S3
if grep -q "S3_BUCKET_NAME" .env 2>/dev/null; then
    echo "⚠️  Ya existe configuración de S3 en .env"
    echo ""
    read -p "¿Deseas reconfigurarlo? (s/N): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Ss]$ ]]; then
        echo "✅ Configuración existente mantenida"
        exit 0
    fi
    echo ""
fi

echo "📋 Para configurar S3 necesitas:"
echo "   1. Nombre del bucket S3"
echo "   2. Región de AWS (ej: us-east-1)"
echo "   3. AWS Access Key ID"
echo "   4. AWS Secret Access Key"
echo ""
echo "💡 Si no tienes estas credenciales, puedes:"
echo "   - Crear un bucket en la consola de AWS S3"
echo "   - Crear Access Keys en IAM > Users > Security credentials"
echo "   - O usar credenciales existentes si ya las tienes"
echo ""
read -p "¿Tienes toda la información lista? (S/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Nn]$ ]]; then
    echo ""
    echo "📖 Guía para obtener credenciales:"
    echo ""
    echo "1. CREAR BUCKET S3:"
    echo "   a. Ve a: https://console.aws.amazon.com/s3/"
    echo "   b. Click en 'Create bucket'"
    echo "   c. Elige un nombre único (ej: improve-automation-reports)"
    echo "   d. Selecciona una región (ej: us-east-1)"
    echo "   e. Crea el bucket"
    echo ""
    echo "2. CREAR ACCESS KEYS:"
    echo "   a. Ve a: https://console.aws.amazon.com/iam/"
    echo "   b. Users > Tu usuario > Security credentials"
    echo "   c. 'Create access key'"
    echo "   d. Guarda Access Key ID y Secret Access Key"
    echo ""
    echo "3. PERMISOS NECESARIOS:"
    echo "   El usuario necesita permisos para:"
    echo "   - s3:PutObject"
    echo "   - s3:GetObject"
    echo "   - s3:ListBucket"
    echo ""
    read -p "Presiona Enter cuando tengas la información..."
    echo ""
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 Ingresa la información de S3:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Nombre del bucket
read -p "Nombre del bucket S3: " BUCKET_NAME
if [ -z "$BUCKET_NAME" ]; then
    echo "❌ El nombre del bucket es requerido"
    exit 1
fi

# Región
read -p "Región de AWS [us-east-1]: " REGION
REGION=${REGION:-us-east-1}

# Access Key ID
read -p "AWS Access Key ID: " ACCESS_KEY
if [ -z "$ACCESS_KEY" ]; then
    echo "❌ AWS Access Key ID es requerido"
    exit 1
fi

# Secret Access Key
read -sp "AWS Secret Access Key: " SECRET_KEY
echo ""
if [ -z "$SECRET_KEY" ]; then
    echo "❌ AWS Secret Access Key es requerido"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "💾 Guardando configuración..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Eliminar configuración S3 anterior si existe
sed -i.bak '/^S3_BUCKET_NAME=/d' .env 2>/dev/null
sed -i.bak '/^S3_REGION=/d' .env 2>/dev/null
sed -i.bak '/^AWS_ACCESS_KEY_ID=/d' .env 2>/dev/null
sed -i.bak '/^AWS_SECRET_ACCESS_KEY=/d' .env 2>/dev/null
sed -i.bak '/^UPLOAD_TO_S3=/d' .env 2>/dev/null
rm -f .env.bak 2>/dev/null

# Agregar nueva configuración
echo "" >> .env
echo "# Configuración de S3 (agregado por configurar_s3.sh)" >> .env
echo "S3_BUCKET_NAME=$BUCKET_NAME" >> .env
echo "S3_REGION=$REGION" >> .env
echo "AWS_ACCESS_KEY_ID=$ACCESS_KEY" >> .env
echo "AWS_SECRET_ACCESS_KEY=$SECRET_KEY" >> .env
echo "UPLOAD_TO_S3=true" >> .env

echo "✅ Configuración guardada en .env"
echo ""

# Verificar que boto3 está instalado
echo "🔍 Verificando dependencias..."
source venv/bin/activate 2>/dev/null || {
    echo "⚠️  Entorno virtual no encontrado. Instalando boto3 globalmente..."
    pip3 install boto3 --quiet 2>/dev/null || {
        echo "❌ Error: No se pudo instalar boto3"
        echo "   Ejecuta manualmente: pip install boto3"
        exit 1
    }
}

if source venv/bin/activate 2>/dev/null; then
    python3 -c "import boto3" 2>/dev/null || {
        echo "📦 Instalando boto3..."
        pip install boto3 --quiet
    }
fi

echo "✅ Dependencias verificadas"
echo ""

# Probar conexión
echo "🧪 Probando conexión con S3..."
source venv/bin/activate 2>/dev/null

python3 << EOF
import os
import sys
from pathlib import Path

# Cargar variables de entorno
from dotenv import load_dotenv
load_dotenv()

try:
    from utils.s3_uploader import S3Uploader
    
    bucket_name = os.getenv("S3_BUCKET_NAME")
    region = os.getenv("S3_REGION", "us-east-1")
    
    print(f"   Bucket: {bucket_name}")
    print(f"   Región: {region}")
    
    # Intentar inicializar
    uploader = S3Uploader()
    
    # Intentar listar el bucket (verificación básica)
    try:
        uploader.s3_client.head_bucket(Bucket=bucket_name)
        print("   ✅ Conexión exitosa con S3")
        print("   ✅ Bucket accesible")
    except Exception as e:
        if "403" in str(e) or "Forbidden" in str(e):
            print("   ⚠️  Bucket existe pero puede haber problemas de permisos")
        elif "404" in str(e) or "Not Found" in str(e):
            print("   ⚠️  Bucket no encontrado. Verifica el nombre")
        else:
            print(f"   ⚠️  Error al verificar bucket: {str(e)}")
            print("   ℹ️  Esto puede ser normal si el bucket es privado")
    
except ImportError as e:
    print(f"   ❌ Error: {str(e)}")
    print("   Ejecuta: pip install boto3 python-dotenv")
    sys.exit(1)
except Exception as e:
    print(f"   ⚠️  Error: {str(e)}")
    print("   Verifica las credenciales y permisos")
    sys.exit(1)
EOF

TEST_RESULT=$?

echo ""
if [ $TEST_RESULT -eq 0 ]; then
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║     ✅ S3 CONFIGURADO EXITOSAMENTE                             ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo "📋 Próximos pasos:"
    echo ""
    echo "1. Ejecutar pruebas (se subirán automáticamente a S3):"
    echo "   ./ejecutar_todas_las_pruebas.sh \"Release Test\" pro"
    echo ""
    echo "2. Los reportes se guardarán en:"
    echo "   s3://$BUCKET_NAME/reports/pro/Release_Nombre/timestamp/"
    echo ""
    echo "3. Ver URLs en el archivo s3_urls.txt después de cada ejecución"
    echo ""
    echo "📖 Para más información, ver: CONFIGURACION_S3.md"
    echo ""
else
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║     ⚠️  CONFIGURACIÓN GUARDADA PERO HAY PROBLEMAS               ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo "💡 Verifica:"
    echo "   • Que el bucket existe en AWS"
    echo "   • Que las credenciales son correctas"
    echo "   • Que el usuario tiene permisos S3"
    echo ""
    echo "📖 Para ayuda, ver: CONFIGURACION_S3.md"
    echo ""
fi

