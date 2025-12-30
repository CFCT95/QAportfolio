"""
Utilidad para subir archivos a AWS S3 bucket
"""
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import List, Optional
from pathlib import Path


class S3Uploader:
    """
    Clase para subir archivos a S3 bucket
    """
    
    def __init__(self, bucket_name: Optional[str] = None, region: str = "us-east-1"):
        """
        Inicializa el cliente S3
        
        Args:
            bucket_name: Nombre del bucket S3 (opcional, puede venir de env)
            region: Región de AWS (por defecto us-east-1)
        """
        self.bucket_name = bucket_name or os.getenv("S3_BUCKET_NAME")
        self.region = region
        
        if not self.bucket_name:
            raise ValueError("S3_BUCKET_NAME debe estar configurado en variables de entorno o como parámetro")
        
        # Inicializar cliente S3
        try:
            self.s3_client = boto3.client(
                's3',
                region_name=self.region,
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
            )
        except NoCredentialsError:
            # Intentar con credenciales por defecto de AWS (IAM role, etc.)
            self.s3_client = boto3.client('s3', region_name=self.region)
    
    def upload_file(self, local_path: str, s3_key: str, make_public: bool = False) -> bool:
        """
        Sube un archivo a S3
        
        Args:
            local_path: Ruta local del archivo
            s3_key: Clave (path) en S3 donde se guardará el archivo
            make_public: Si True, hace el archivo público (por defecto False)
        
        Returns:
            True si se subió correctamente, False en caso contrario
        """
        if not os.path.exists(local_path):
            print(f"⚠️  Archivo no encontrado: {local_path}")
            return False
        
        try:
            # Extraer ACL si se requiere público
            extra_args = {}
            if make_public:
                extra_args['ACL'] = 'public-read'
            
            # Subir archivo
            self.s3_client.upload_file(
                local_path,
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args
            )
            
            # Construir URL del archivo
            if make_public:
                url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
            else:
                url = f"s3://{self.bucket_name}/{s3_key}"
            
            print(f"✅ Archivo subido: {s3_key}")
            print(f"   URL: {url}")
            return True
            
        except ClientError as e:
            print(f"❌ Error al subir {local_path} a S3: {str(e)}")
            return False
        except Exception as e:
            print(f"❌ Error inesperado al subir {local_path}: {str(e)}")
            return False
    
    def upload_directory(self, local_dir: str, s3_prefix: str, make_public: bool = False, 
                        file_extensions: Optional[List[str]] = None) -> dict:
        """
        Sube todos los archivos de un directorio a S3
        
        Args:
            local_dir: Directorio local a subir
            s3_prefix: Prefijo en S3 (ej: "reports/2025/12/")
            make_public: Si True, hace los archivos públicos
            file_extensions: Lista de extensiones a incluir (ej: [".html", ".png"]). Si None, sube todos
        
        Returns:
            Diccionario con estadísticas: {"uploaded": int, "failed": int, "urls": list}
        """
        if not os.path.isdir(local_dir):
            print(f"⚠️  Directorio no encontrado: {local_dir}")
            return {"uploaded": 0, "failed": 0, "urls": []}
        
        uploaded = 0
        failed = 0
        urls = []
        
        # Recorrer archivos
        for root, dirs, files in os.walk(local_dir):
            for file in files:
                # Filtrar por extensión si se especifica
                if file_extensions:
                    file_ext = os.path.splitext(file)[1].lower()
                    if file_ext not in file_extensions:
                        continue
                
                local_path = os.path.join(root, file)
                # Calcular ruta relativa para mantener estructura
                rel_path = os.path.relpath(local_path, local_dir)
                s3_key = f"{s3_prefix.rstrip('/')}/{rel_path}".replace("\\", "/")
                
                if self.upload_file(local_path, s3_key, make_public=make_public):
                    uploaded += 1
                    if make_public:
                        url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
                        urls.append(url)
                else:
                    failed += 1
        
        return {
            "uploaded": uploaded,
            "failed": failed,
            "urls": urls
        }
    
    def upload_reports_and_screenshots(self, reports_dir: str, release_name: str, 
                                      environment: str = "pro", make_public: bool = True) -> dict:
        """
        Sube reportes y screenshots de una ejecución a S3
        
        Args:
            reports_dir: Directorio con reportes y screenshots
            release_name: Nombre del release
            environment: Ambiente (pro, qa, etc.)
            make_public: Si True, hace los archivos públicos
        
        Returns:
            Diccionario con estadísticas y URLs
        """
        # Limpiar nombre del release para usar en S3
        release_clean = release_name.replace(" ", "_").replace("-", "_").replace("/", "_")
        timestamp = os.path.basename(reports_dir).split("_")[-1] if "_" in os.path.basename(reports_dir) else ""
        
        # Construir prefijo S3: reports/{environment}/{release}/{timestamp}/
        s3_prefix = f"reports/{environment}/{release_clean}"
        if timestamp:
            s3_prefix = f"{s3_prefix}/{timestamp}"
        
        print(f"\n📤 Subiendo reportes y screenshots a S3...")
        print(f"   Bucket: {self.bucket_name}")
        print(f"   Prefijo: {s3_prefix}")
        
        # Subir archivos HTML (reportes)
        html_stats = self.upload_directory(
            reports_dir,
            s3_prefix,
            make_public=make_public,
            file_extensions=[".html", ".txt"]
        )
        
        # Subir screenshots
        screenshots_dir = os.path.join(reports_dir, "screenshots")
        screenshot_stats = {"uploaded": 0, "failed": 0, "urls": []}
        
        if os.path.isdir(screenshots_dir):
            screenshot_stats = self.upload_directory(
                screenshots_dir,
                f"{s3_prefix}/screenshots",
                make_public=make_public,
                file_extensions=[".png", ".jpg", ".jpeg"]
            )
        
        # Combinar estadísticas
        total_uploaded = html_stats["uploaded"] + screenshot_stats["uploaded"]
        total_failed = html_stats["failed"] + screenshot_stats["failed"]
        all_urls = html_stats["urls"] + screenshot_stats["urls"]
        
        result = {
            "uploaded": total_uploaded,
            "failed": total_failed,
            "urls": all_urls,
            "s3_prefix": s3_prefix,
            "bucket": self.bucket_name
        }
        
        if make_public and all_urls:
            # URL base para acceder a los reportes
            base_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_prefix}"
            result["base_url"] = base_url
            print(f"\n✅ Archivos subidos exitosamente")
            print(f"   📊 Total: {total_uploaded} archivos")
            print(f"   ❌ Fallidos: {total_failed}")
            print(f"   🔗 URL base: {base_url}")
        else:
            print(f"\n✅ Archivos subidos exitosamente")
            print(f"   📊 Total: {total_uploaded} archivos")
            print(f"   ❌ Fallidos: {total_failed}")
        
        return result

