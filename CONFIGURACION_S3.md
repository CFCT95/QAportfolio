# ☁️ Configuración de S3 para Almacenamiento de Reportes

## 📋 Descripción

El proyecto puede subir automáticamente reportes y screenshots a un bucket de AWS S3 después de cada ejecución de pruebas. Esto permite:

- ✅ Almacenamiento centralizado de evidencias
- ✅ Acceso desde cualquier lugar
- ✅ Historial de ejecuciones
- ✅ Compartir reportes fácilmente

## 🔧 Configuración

### Paso 1: Instalar boto3

```bash
pip install boto3
```

O instalar todas las dependencias:

```bash
pip install -r requirements.txt
```

### Paso 2: Configurar Variables de Entorno

Agrega las siguientes variables a tu archivo `.env`:

```bash
# Configuración de S3
S3_BUCKET_NAME=tu-bucket-name
S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=tu-access-key-id
AWS_SECRET_ACCESS_KEY=tu-secret-access-key
UPLOAD_TO_S3=true
```

### Paso 3: Crear Bucket S3 (si no existe)

1. Ve a la consola de AWS S3
2. Crea un nuevo bucket con un nombre único
3. Configura las políticas de acceso según tus necesidades
4. Si quieres que los archivos sean públicos, configura el bucket para permitir acceso público

### Paso 4: Configurar Credenciales AWS

**Opción A: Variables de entorno (recomendado para CI/CD)**

```bash
export AWS_ACCESS_KEY_ID=tu-access-key-id
export AWS_SECRET_ACCESS_KEY=tu-secret-access-key
export S3_BUCKET_NAME=tu-bucket-name
```

**Opción B: Archivo .env (recomendado para desarrollo local)**

Agrega las variables al archivo `.env` en la raíz del proyecto.

**Opción C: IAM Role (recomendado para EC2/ECS)**

Si ejecutas en EC2 o ECS, puedes usar un IAM Role en lugar de credenciales explícitas.

## 🚀 Uso

Una vez configurado, los scripts automáticamente subirán los archivos a S3:

```bash
# Ejecutar pruebas (subirá automáticamente a S3 si está configurado)
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025" pro

# O pruebas rápidas
./ejecutar_quick.sh pro
```

### Estructura en S3

Los archivos se organizan así en S3:

```
s3://tu-bucket-name/
└── reports/
    └── pro/                    # o qa
        └── Release_11_Diciembre_2025/
            └── 20251212_115257/
                ├── IMPR_PRO_Release_11_Diciembre_2025_Reporte_Completo.html
                ├── IMPR_PRO_Release_11_Diciembre_2025_Resumen.txt
                ├── IMPR_PRO_Release_11_Diciembre_2025_Explicacion_Errores.txt
                ├── s3_urls.txt
                └── screenshots/
                    ├── OK_*.png
                    └── FAIL_*.png
```

## 📄 Archivo s3_urls.txt

Después de subir, se genera un archivo `s3_urls.txt` en el directorio de evidencias con:

- URL del bucket
- Prefijo S3
- URLs públicas de todos los archivos (si `make_public=True`)
- Estadísticas de subida

## 🔒 Seguridad

### Recomendaciones:

1. **No subir `.env` a Git**: El archivo `.env` contiene credenciales sensibles
2. **Usar IAM Roles**: En producción, usa IAM Roles en lugar de credenciales
3. **Políticas de acceso**: Configura políticas de bucket apropiadas
4. **Encriptación**: Habilita encriptación en el bucket S3

### Ejemplo de Política IAM (mínima):

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "s3:PutObject",
                "s3:PutObjectAcl",
                "s3:GetObject"
            ],
            "Resource": "arn:aws:s3:::tu-bucket-name/reports/*"
        }
    ]
}
```

## ⚙️ Configuración Avanzada

### Hacer archivos privados

Por defecto, los archivos se suben como públicos. Para hacerlos privados, modifica `utils/s3_uploader.py`:

```python
# Cambiar make_public=False
result = uploader.upload_reports_and_screenshots(
    reports_dir=reports_dir,
    release_name=release_name,
    environment=environment,
    make_public=False  # Cambiar a False
)
```

### Cambiar región

```bash
S3_REGION=us-west-2
```

### Deshabilitar subida a S3

Si no quieres subir a S3 (aunque esté configurado), simplemente no configures las variables o establece:

```bash
UPLOAD_TO_S3=false
```

## 🐛 Troubleshooting

### Error: "NoCredentialsError"

**Solución**: Verifica que las credenciales AWS estén configuradas correctamente.

### Error: "AccessDenied"

**Solución**: Verifica que el usuario/rol tenga permisos para escribir en el bucket.

### Error: "BucketNotFound"

**Solución**: Verifica que el nombre del bucket sea correcto y que exista en la región especificada.

### Los archivos no se suben

**Solución**: 
1. Verifica que `S3_BUCKET_NAME` esté configurado
2. Verifica que `boto3` esté instalado: `pip install boto3`
3. Revisa los logs del script para ver errores específicos

## 📚 Referencias

- [Documentación de boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [Documentación de AWS S3](https://docs.aws.amazon.com/s3/)
- [Guía de IAM para S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-iam.html)
