# 🚀 Guía de Despliegue - AWS Fargate

## 📋 Resumen Rápido

Esta guía te ayudará a desplegar el sistema de QA Automation en AWS Fargate para ejecución automática después de cada push.

---

## ⚡ Inicio Rápido (5 minutos)

### **1. Configurar AWS**

```bash
# Configurar AWS CLI (si no está configurado)
aws configure

# Ejecutar script de setup
chmod +x aws/setup-fargate.sh
./aws/setup-fargate.sh
```

### **2. Construir y Subir Imagen Docker**

```bash
# Obtener URI del repositorio ECR (del output del script anterior)
ECR_URI="YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/qa-automation"

# Login a ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin $ECR_URI

# Build
docker build -t qa-automation:latest .

# Tag y Push
docker tag qa-automation:latest $ECR_URI:latest
docker push $ECR_URI:latest
```

### **3. Registrar Task Definition**

```bash
# Editar aws/ecs-task-definition.json con tus valores:
# - executionRoleArn
# - taskRoleArn
# - secrets (ARNs de Secrets Manager)

# Registrar
aws ecs register-task-definition \
  --cli-input-json file://aws/ecs-task-definition.json \
  --region us-east-1
```

### **4. Configurar Bitbucket Pipelines**

1. Ir a: **Bitbucket > Repository Settings > Pipelines > Repository variables**
2. Agregar las siguientes variables:
   - `AWS_REGION` = `us-east-1`
   - `AWS_ACCESS_KEY_ID` = `tu_access_key`
   - `AWS_SECRET_ACCESS_KEY` = `tu_secret_key`
   - `ECR_REPOSITORY_URI` = `YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/qa-automation`
   - `ECS_CLUSTER_NAME` = `qa-automation-cluster`
   - `ECS_SUBNET_IDS` = `subnet-xxx,subnet-yyy`
   - `ECS_SECURITY_GROUP_IDS` = `sg-xxx`
   - `S3_BUCKET_NAME` = `qa-automation-reports`

3. El archivo `bitbucket-pipelines.yml` ya está configurado en el repositorio

### **5. Configurar Secrets Manager**

```bash
# Crear archivo secrets.json con las credenciales
cat > secrets.json << EOF
{
  "QA_USER_CRISTIAN_PLATFORM": "cristian.profesor",
  "QA_PASS_CRISTIAN_PLATFORM": "Improve01",
  "QA_USER_GESTOR_PLATFORM": "gestor.qa",
  "QA_PASS_GESTOR_PLATFORM": "PASSWORD_GESTOR",
  ...
}
EOF

# Crear secret
aws secretsmanager create-secret \
  --name qa-automation/users \
  --secret-string file://secrets.json \
  --region us-east-1

# Limpiar archivo local (por seguridad)
rm secrets.json
```

### **6. Probar Ejecución Manual**

```bash
# Ejecutar task manualmente para probar
aws ecs run-task \
  --cluster qa-automation-cluster \
  --task-definition qa-automation-fargate \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --overrides '{"containerOverrides":[{"name":"qa-automation-container","command":["platform","cristian","qa"]}]}' \
  --region us-east-1
```

### **7. Hacer Push y Verificar**

```bash
# Hacer commit y push
git add .
git commit -m "Configure AWS Fargate deployment"
git push origin main

# Verificar en Bitbucket Pipelines que se ejecute correctamente
```

---

## 📁 Estructura de Archivos Creados

```
improve-automation/
├── scripts/
│   ├── ejecutar_platform_usuario.sh      # Platform - usuario específico
│   ├── ejecutar_backoffice_usuario.sh    # Backoffice - usuario específico
│   ├── ejecutar_todos_usuarios.sh         # Todas las pruebas
│   └── docker-entrypoint.sh               # Entrypoint del contenedor
├── aws/
│   ├── ecs-task-definition.json          # Task Definition para ECS
│   └── setup-fargate.sh                   # Script de setup inicial
├── Dockerfile                              # Imagen Docker optimizada
├── .dockerignore                            # Archivos a ignorar en build
├── bitbucket-pipelines.yml                 # Pipeline de CI/CD
├── ARQUITECTURA_AWS_FARGATE.md             # Documentación técnica completa
└── GUIA_DESPLIEGUE_FARGATE.md              # Esta guía
```

---

## 🔧 Comandos Útiles

### **Ver Logs de una Ejecución:**
```bash
# Obtener Task ARN de la ejecución
TASK_ARN="arn:aws:ecs:us-east-1:ACCOUNT:task/CLUSTER/TASK_ID"

# Ver logs
aws logs get-log-events \
  --log-group-name /ecs/qa-automation \
  --log-stream-name ecs/qa-automation-container/TASK_ID \
  --region us-east-1
```

### **Listar Reportes en S3:**
```bash
aws s3 ls s3://qa-automation-reports/reports/qa/platform/ --recursive
```

### **Ejecutar Prueba Específica Manualmente:**
```bash
# Platform - usuario específico
aws ecs run-task \
  --cluster qa-automation-cluster \
  --task-definition qa-automation-fargate \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[...],securityGroups=[...],assignPublicIp=ENABLED}" \
  --overrides '{"containerOverrides":[{"name":"qa-automation-container","command":["platform","cristian","qa"]}]}' \
  --region us-east-1
```

---

## 🐛 Troubleshooting

### **Error: "CannotPullContainerError"**
- Verificar que la imagen existe en ECR
- Verificar permisos del execution role para ECR

### **Error: "Task failed to start"**
- Verificar que los subnets tienen acceso a internet
- Verificar security groups permiten tráfico saliente
- Verificar que el task role tiene permisos necesarios

### **Error: "Secrets Manager access denied"**
- Verificar que el execution role tiene permisos para leer secrets
- Verificar que el ARN del secret es correcto

### **Las pruebas fallan en Fargate pero funcionan localmente**
- Verificar variables de entorno
- Verificar que las URLs de QA son accesibles desde Fargate
- Revisar logs en CloudWatch

---

## 📊 Monitoreo

### **Ver Estado de Tasks:**
```bash
aws ecs list-tasks \
  --cluster qa-automation-cluster \
  --region us-east-1
```

### **Ver Métricas en CloudWatch:**
- Ir a AWS Console > CloudWatch > Metrics > ECS
- Ver métricas de CPU, Memory, Task Count

### **Ver Reportes en S3:**
- Ir a AWS Console > S3 > qa-automation-reports
- Navegar a `reports/qa/platform/[usuario]/`

---

## 💰 Optimización de Costos

### **Usar Fargate Spot:**
En el Task Definition, cambiar:
```json
"capacityProviderStrategy": [
  {
    "capacityProvider": "FARGATE_SPOT",
    "weight": 1
  }
]
```

### **Limpiar Imágenes Antiguas en ECR:**
```bash
# Configurar lifecycle policy en ECR para eliminar imágenes > 30 días
```

### **Configurar S3 Lifecycle:**
- Mover reportes antiguos a Glacier después de 90 días
- Eliminar reportes > 1 año

---

## ✅ Checklist de Despliegue

- [ ] AWS CLI configurado
- [ ] Script de setup ejecutado
- [ ] ECR repository creado
- [ ] ECS cluster creado
- [ ] S3 bucket creado
- [ ] CloudWatch log group creado
- [ ] IAM roles creados y configurados
- [ ] Docker image construida y subida
- [ ] Task Definition registrada
- [ ] Secrets Manager configurado
- [ ] Bitbucket variables configuradas
- [ ] Pipeline probado con push
- [ ] Reportes verificados en S3
- [ ] Logs verificados en CloudWatch

---

## 📚 Documentación Adicional

- **Arquitectura Completa:** Ver `ARQUITECTURA_AWS_FARGATE.md`
- **Costos Estimados:** Ver sección de costos en `ARQUITECTURA_AWS_FARGATE.md`
- **Scripts de Ejecución:** Ver `scripts/` directory

---

**¿Necesitas ayuda?** Revisa la documentación completa en `ARQUITECTURA_AWS_FARGATE.md` o los logs en CloudWatch.

