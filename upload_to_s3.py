#!/usr/bin/env python3
"""
Script para subir reportes y screenshots a S3 bucket
Uso: python3 upload_to_s3.py <directorio> <release_name> <environment>
"""
import sys
import os
from pathlib import Path

# Agregar el directorio raíz al path para importar utils
sys.path.insert(0, str(Path(__file__).parent))

try:
    from utils.s3_uploader import S3Uploader
except ImportError:
    print("❌ Error: boto3 no está instalado. Ejecuta: pip install boto3")
    sys.exit(1)


def main():
    if len(sys.argv) < 4:
        print("Uso: python3 upload_to_s3.py <directorio> <release_name> <environment>")
        sys.exit(1)
    
    reports_dir = sys.argv[1]
    release_name = sys.argv[2]
    environment = sys.argv[3]
    
    if not os.path.isdir(reports_dir):
        print(f"❌ Error: Directorio no encontrado: {reports_dir}")
        sys.exit(1)
    
    # Verificar si S3 está configurado
    bucket_name = os.getenv("S3_BUCKET_NAME")
    if not bucket_name:
        print("⚠️  S3_BUCKET_NAME no está configurado. Saltando subida a S3.")
        print("   Para habilitar, configura S3_BUCKET_NAME en .env o variables de entorno")
        sys.exit(0)
    
    try:
        # Inicializar uploader
        uploader = S3Uploader()
        
        # Subir archivos
        result = uploader.upload_reports_and_screenshots(
            reports_dir=reports_dir,
            release_name=release_name,
            environment=environment,
            make_public=False
        )
        
        # Guardar URLs en un archivo
        urls_file = os.path.join(reports_dir, "s3_urls.txt")
        with open(urls_file, "w") as f:
            f.write(f"S3 Bucket: {result['bucket']}\n")
            f.write(f"S3 Prefix: {result['s3_prefix']}\n")
            if 'base_url' in result:
                f.write(f"Base URL: {result['base_url']}\n")
            f.write(f"\nArchivos subidos: {result['uploaded']}\n")
            f.write(f"Archivos fallidos: {result['failed']}\n")
            if result['urls']:
                f.write(f"\nURLs de archivos:\n")
                for url in result['urls']:
                    f.write(f"{url}\n")
        
        print(f"\n✅ URLs guardadas en: {urls_file}")
        sys.exit(0)
        
    except Exception as e:
        print(f"❌ Error al subir a S3: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

