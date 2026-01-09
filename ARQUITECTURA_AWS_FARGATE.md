# 🏗️ Arquitectura AWS Fargate - QA Automation

## 📋 Resumen Ejecutivo

Este documento describe la arquitectura propuesta para desplegar el sistema de automatización de QA en **AWS Fargate**, permitiendo ejecución automática de pruebas después de cada push al repositorio.

### 🎯 Objetivos

- ✅ Ejecución automática de pruebas después de cada push
- ✅ Separación de pruebas por aplicación (Platform, Backoffice) y usuario
- ✅ Escalabilidad automática según demanda
- ✅ Costos optimizados usando Fargate Spot
- ✅ Almacenamiento de reportes en S3
- ✅ Logs centralizados en CloudWatch

---

## 🏛️ Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    Bitbucket Repository                      │
│                                                              │
│  Push Event ────────────────────────┐                        │
└─────────────────────────────────────┼────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Bitbucket Pipelines (CI/CD)                     │
│                                                              │
│  1. Build Docker Image                                       │
│  2. Push to ECR                                             │
│  3. Trigger ECS Task                                        │
└─────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Amazon ECR                               │
│              (Docker Image Registry)                         │
│                                                              │
│  • qa-automation:latest                                      │
│  • qa-automation:COMMIT_HASH                                 │
└─────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Amazon ECS (Fargate)                            │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Task Definition: qa-automation-fargate            │    │
│  │  • CPU: 1 vCPU                                      │    │
│  │  • Memory: 2 GB                                     │    │
│  │  • Launch Type: FARGATE / FARGATE_SPOT              │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Container: qa-automation-container                │    │
│  │  • Ejecuta pruebas según comando                    │    │
│  │  • Genera reportes HTML                             │    │
│  │  • Captura screenshots                              │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    ▼                  ▼                  ▼
        ┌──────────────────┐  ┌──────────────┐  ┌──────────────┐
        │   Amazon S3      │  │ CloudWatch   │  │ Secrets      │
        │                  │  │   Logs       │  │  Manager     │
        │  • Reportes HTML │  │              │  │              │
        │  • Screenshots   │  │  • Logs de   │  │  • Usuarios  │
        │  • Evidencias    │  │    ejecución │  │  • Passwords │
        └──────────────────┘  └──────────────┘  └──────────────┘
```

---

## 🔧 Componentes Principales

### 1. **Amazon ECR (Elastic Container Registry)**
- **Propósito:** Almacenar imágenes Docker
- **Configuración:**
  - Image scanning habilitado
  - Encriptación AES256
  - Lifecycle policies para limpiar imágenes antiguas

### 2. **Amazon ECS (Elastic Container Service)**
- **Launch Type:** Fargate (serverless)
- **Cluster:** `qa-automation-cluster`
- **Task Definition:** `qa-automation-fargate`
  - CPU: 1 vCPU (1024 units)
  - Memory: 2 GB (2048 MB)
  - Network: awsvpc
  - Logs: CloudWatch

### 3. **Amazon S3**
- **Bucket:** `qa-automation-reports`
- **Estructura:**
  ```
  qa-automation-reports/
  ├── reports/
  │   ├── qa/
  │   │   ├── platform/
  │   │   │   ├── cristian/
  │   │   │   ├── gestor/
  │   │   │   └── ...
  │   │   └── backoffice/
  │   │       └── cristian/
  │   └── pro/
  └── screenshots/
      └── [misma estructura]
  ```

### 4. **CloudWatch Logs**
- **Log Group:** `/ecs/qa-automation`
- **Retention:** 30 días
- **Streams:** Por task execution

### 5. **AWS Secrets Manager**
- **Secret:** `qa-automation/users`
- **Contenido:** Credenciales de usuarios QA
- **Rotación:** Manual (cuando sea necesario)

---

## 💰 Análisis de Costos

### Costos Estimados (Región: us-east-1)

#### **Fargate Pricing:**
- **CPU:** $0.04048 por vCPU-hora
- **Memory:** $0.004445 por GB-hora
- **Task (1 vCPU, 2 GB):** ~$0.04937 por hora

#### **Escenarios de Uso:**

**Escenario 1: Ejecución después de cada push (5-10 pushes/día)**
- Tiempo promedio por ejecución: 10 minutos
- Ejecuciones diarias: 5-10
- Tiempo total diario: ~1.5 horas
- **Costo diario:** ~$0.074
- **Costo mensual:** ~$2.22

**Escenario 2: Ejecución en paralelo (todos los usuarios)**
- 5 usuarios Platform + 1 Backoffice = 6 tasks paralelas
- Tiempo por task: 5 minutos
- **Costo por ejecución:** ~$0.025
- **Costo mensual (10 ejecuciones):** ~$0.25

**Escenario 3: Uso de Fargate Spot (70% descuento)**
- **Costo mensual:** ~$0.67 (escenario 1)
- **Ahorro:** ~$1.55/mes

#### **Otros Costos:**
- **ECR:** $0.10 por GB/mes (primer 500 MB gratis)
- **S3:** $0.023 por GB/mes (primeros 50 GB gratis)
- **CloudWatch Logs:** $0.50 por GB ingerido
- **Secrets Manager:** $0.40 por secret/mes

#### **Costo Total Estimado:**
- **Mínimo (uso básico):** ~$3-5/mes
- **Promedio (uso moderado):** ~$5-10/mes
- **Máximo (uso intensivo):** ~$15-20/mes

**💡 Recomendación:** Usar Fargate Spot para reducir costos en ~70%

---

## 🚀 Flujo de Ejecución

### **Flujo Automático (Post-Push):**

1. **Developer hace push** a Bitbucket
2. **Bitbucket Pipeline se activa:**
   - Build Docker image
   - Push a ECR
   - Actualizar Task Definition
3. **Ejecutar ECS Task:**
   - Determinar qué pruebas ejecutar según branch
   - Lanzar task en Fargate
   - Esperar completación
4. **Procesar resultados:**
   - Subir reportes a S3
   - Enviar notificaciones (opcional)
   - Mostrar resultados en Pipeline

### **Ejecución por Branch:**

- **main/master:** Ejecuta todas las pruebas (todos los usuarios)
- **develop/feature:** Ejecuta pruebas básicas (1 usuario)
- **Pull Requests:** Ejecuta smoke tests

---

## 📝 Scripts de Ejecución

### **Estructura de Scripts:**

```
scripts/
├── ejecutar_platform_usuario.sh      # Platform - usuario específico
├── ejecutar_backoffice_usuario.sh    # Backoffice - usuario específico
├── ejecutar_todos_usuarios.sh         # Todas las pruebas
└── docker-entrypoint.sh               # Entrypoint del contenedor
```

### **Comandos Disponibles:**

```bash
# Ejecutar Platform para un usuario
docker-entrypoint.sh platform cristian qa

# Ejecutar Backoffice para un usuario
docker-entrypoint.sh backoffice cristian qa

# Ejecutar todas las pruebas
docker-entrypoint.sh all qa
```

---

## 🔐 Seguridad

### **IAM Roles Requeridos:**

1. **ecsTaskExecutionRole:**
   - Permiso para pull de ECR
   - Permiso para escribir logs en CloudWatch
   - Permiso para leer secrets de Secrets Manager

2. **ecsTaskRole:**
   - Permiso para escribir en S3
   - Permiso para leer secrets (opcional)

### **Secrets Manager:**
- Credenciales almacenadas encriptadas
- Rotación manual
- Acceso solo desde ECS tasks

### **Network:**
- Tasks en VPC privada (recomendado)
- Security Groups restrictivos
- No expone puertos públicos

---

## 📊 Monitoreo y Alertas

### **Métricas Clave:**
- Tasa de éxito de pruebas
- Tiempo de ejecución
- Costo por ejecución
- Número de fallos

### **CloudWatch Alarms (Opcional):**
- Alertar si tasa de fallos > 20%
- Alertar si costo diario > $1
- Alertar si tiempo de ejecución > 30 min

---

## 🛠️ Configuración Paso a Paso

### **1. Prerrequisitos:**
- AWS Account con permisos adecuados
- AWS CLI configurado
- Docker instalado
- Bitbucket repository con Pipelines habilitado

### **2. Ejecutar Setup Script:**
```bash
chmod +x aws/setup-fargate.sh
./aws/setup-fargate.sh
```

### **3. Construir y Subir Imagen:**
```bash
# Login a ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Build
docker build -t qa-automation:latest .

# Tag y Push
docker tag qa-automation:latest \
  YOUR_ECR_URI:latest
docker push YOUR_ECR_URI:latest
```

### **4. Configurar Bitbucket Variables:**
En Bitbucket > Repository Settings > Pipelines > Repository variables:
- `AWS_REGION`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `ECR_REPOSITORY_URI`
- `ECS_CLUSTER_NAME`
- `ECS_SUBNET_IDS`
- `ECS_SECURITY_GROUP_IDS`
- `S3_BUCKET_NAME`

### **5. Configurar Secrets:**
```bash
aws secretsmanager create-secret \
  --name qa-automation/users \
  --secret-string file://secrets.json \
  --region us-east-1
```

---

## ✅ Ventajas de esta Arquitectura

1. **💰 Costo-Efectivo:**
   - Solo pagas por lo que usas
   - Fargate Spot reduce costos 70%
   - Sin servidores que mantener

2. **🚀 Escalable:**
   - Ejecuta múltiples pruebas en paralelo
   - Escala automáticamente según demanda
   - Sin límites de concurrencia

3. **🔒 Seguro:**
   - Credenciales en Secrets Manager
   - Network isolation
   - IAM roles con permisos mínimos

4. **📊 Observabilidad:**
   - Logs centralizados en CloudWatch
   - Reportes en S3
   - Métricas disponibles

5. **🔄 Automatizado:**
   - CI/CD integrado
   - Ejecución automática en push
   - Sin intervención manual

---

## 🎯 Próximos Pasos

1. ✅ Revisar y ajustar configuración según necesidades
2. ✅ Ejecutar setup script
3. ✅ Probar ejecución local del contenedor
4. ✅ Configurar Bitbucket Pipelines
5. ✅ Hacer primer push y verificar ejecución
6. ✅ Configurar alertas y monitoreo
7. ✅ Documentar proceso para el equipo

---

**Última actualización:** Diciembre 2025

