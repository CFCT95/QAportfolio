# 🐳 Guía de Integración: Docker & Django para Automatización QA

## 📋 Índice

1. [Visión General](#visión-general)
2. [Arquitectura Propuesta](#arquitectura-propuesta)
3. [Estructura Django](#estructura-django)
4. [Contenerización con Docker](#contenerización-con-docker)
5. [Integración con CI/CD](#integración-con-cicd)
6. [Despliegue y Ejecución](#despliegue-y-ejecución)

---

## 🎯 Visión General

Esta guía explica cómo integrar el sistema de automatización QA de iM-PROVE en una arquitectura Django con Docker, permitiendo:

- **Ejecución Asíncrona**: Usar Celery o Django Q para ejecutar pruebas en background
- **API REST**: Exponer endpoints para trigger manual o automático de pruebas
- **Dashboard Web**: Visualizar reportes HTML y métricas en tiempo real
- **Contenerización**: Ejecutar en cualquier entorno (local, servidor, cloud)
- **CI/CD Integration**: Integrar con Bitbucket Pipelines o Jenkins

---

## 🏗️ Arquitectura Propuesta

### Componentes Principales

```
┌─────────────────────────────────────────────────────────────┐
│                    Django Application                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   API Views   │  │  Celery Tasks │  │   Dashboard  │    │
│  │  (Webhooks)   │  │  (Async Jobs) │  │   (Reports)  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│         │                  │                    │            │
│         └──────────────────┼────────────────────┘            │
│                            │                                  │
│                   ┌────────▼────────┐                        │
│                   │  Automation     │                        │
│                   │  Engine         │                        │
│                   │  (Playwright)   │                        │
│                   └────────┬────────┘                        │
└────────────────────────────┼─────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   Docker         │
                    │   Container      │
                    │   (Playwright)   │
                    └─────────────────┘
```

### Flujo de Ejecución

1. **Trigger**: Webhook/API recibe señal de despliegue
2. **Queue**: Celery/Django Q encola tarea de prueba
3. **Execution**: Worker ejecuta Playwright en contenedor Docker
4. **Storage**: Reportes y screenshots se guardan en S3 o sistema de archivos
5. **Notification**: Django actualiza dashboard y envía notificaciones

---

## 📁 Estructura Django

### Organización de Archivos

```
django-qa-automation/
├── manage.py
├── requirements.txt
├── qa_automation/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── automation/
│   ├── __init__.py
│   ├── models.py              # Modelos para ejecuciones, reportes
│   ├── views.py               # API endpoints y dashboard views
│   ├── serializers.py         # DRF serializers
│   ├── tasks.py               # Celery tasks
│   ├── admin.py               # Django admin
│   └── management/
│       └── commands/
│           └── run_tests.py    # Comando Django para ejecutar tests
├── playwright_engine/         # Motor de Playwright (código actual)
│   ├── config/
│   │   └── settings.py        # ← Mover desde improve-automation/config/
│   ├── pages/                 # ← Mover desde improve-automation/pages/
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   └── reports_page.py
│   ├── tests/                 # ← Mover desde improve-automation/tests/
│   │   └── test_multicalendario_modulos.py
│   └── utils/                 # ← Mover desde improve-automation/utils/
│       ├── calendar_helper.py
│       └── module_detector.py
└── static/
    └── reports/                # Reportes HTML servidos estáticamente
```

### Archivos a Migrar desde `improve-automation/`

#### 1. **Configuración** (`config/settings.py` → `playwright_engine/config/settings.py`)

**Cambios necesarios:**
- Convertir variables de entorno a configuración Django
- Usar `django.conf.settings` para URLs y credenciales
- Mantener compatibilidad con variables de entorno para Docker

**Ejemplo de adaptación:**

```python
# playwright_engine/config/settings.py
import os
from django.conf import settings

# URLs de plataforma
PLATFORM_URL_QA = getattr(settings, 'PLATFORM_URL_QA', os.getenv('PLATFORM_URL_QA', 'https://qa.improvecolombia.com'))
PLATFORM_URL_PRO = getattr(settings, 'PLATFORM_URL_PRO', os.getenv('PLATFORM_URL_PRO', 'https://improvecolombia.com'))

# Usuarios desde Django settings o .env
QA_USERS_PLATFORM = getattr(settings, 'QA_USERS_PLATFORM', {
    'cristian': {
        'username': os.getenv('QA_USER_CRISTIAN_USERNAME', 'cristian.profesor'),
        'password': os.getenv('QA_USER_CRISTIAN_PASSWORD', 'Improve01')
    },
    # ... más usuarios
})
```

#### 2. **Page Objects** (`pages/` → `playwright_engine/pages/`)

**Sin cambios necesarios**: Los Page Objects son independientes de Django y funcionan igual.

**Estructura:**
```
playwright_engine/pages/
├── __init__.py
├── base_page.py          # ← Copiar tal cual
├── login_page.py         # ← Copiar tal cual
└── reports_page.py       # ← Copiar tal cual
```

#### 3. **Tests** (`tests/` → `playwright_engine/tests/`)

**Cambios necesarios:**
- Adaptar para ejecutarse desde Django management command
- Usar configuración Django en lugar de `config.settings`
- Generar reportes en ubicación configurable (S3 o filesystem)

**Ejemplo de adaptación:**

```python
# playwright_engine/tests/test_multicalendario_modulos.py
import os
from django.conf import settings
from playwright_engine.config.settings import PLATFORM_URL_QA, QA_USERS_PLATFORM

# Usar configuración Django
SCREENSHOTS_DIR = getattr(settings, 'QA_SCREENSHOTS_DIR', '/app/reports/screenshots')
REPORTS_DIR = getattr(settings, 'QA_REPORTS_DIR', '/app/reports')
```

#### 4. **Utils** (`utils/` → `playwright_engine/utils/`)

**Sin cambios necesarios**: Helpers son independientes.

---

## 🐳 Contenerización con Docker

### Dockerfile Optimizado

```dockerfile
# Dockerfile para QA Automation con Playwright
FROM python:3.9-slim

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libc6 \
    libcairo2 \
    libcups2 \
    libdbus-1-3 \
    libexpat1 \
    libfontconfig1 \
    libgbm1 \
    libgcc1 \
    libglib2.0-0 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libstdc++6 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    lsb-release \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Instalar Firefox
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \
    && apt-get update \
    && apt-get install -y firefox-esr \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements
COPY requirements.txt .

# Instalar Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Instalar Playwright y browsers
RUN playwright install firefox \
    && playwright install-deps firefox

# Copiar código de la aplicación
COPY playwright_engine/ /app/playwright_engine/
COPY automation/ /app/automation/
COPY qa_automation/ /app/qa_automation/
COPY manage.py /app/

# Crear directorios para reportes
RUN mkdir -p /app/reports/ejecuciones \
    && mkdir -p /app/reports/screenshots \
    && chmod -R 777 /app/reports

# Variables de entorno por defecto
ENV ENVIRONMENT=qa \
    HEADLESS=True \
    BROWSER=firefox \
    TIMEOUT=30000

# Exponer puerto para Django (opcional, si se usa como servicio)
EXPOSE 8000

# Comando por defecto (puede ser sobrescrito en docker-compose o CI/CD)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### Docker Compose (Desarrollo Local)

```yaml
# docker-compose.yml
version: '3.8'

services:
  django:
    build: .
    container_name: qa-automation-django
    volumes:
      - ./playwright_engine:/app/playwright_engine
      - ./automation:/app/automation
      - ./reports:/app/reports
      - ./.env:/app/.env
    environment:
      - ENVIRONMENT=qa
      - HEADLESS=True
      - BROWSER=firefox
    ports:
      - "8000:8000"
    command: python manage.py runserver 0.0.0.0:8000

  celery:
    build: .
    container_name: qa-automation-celery
    volumes:
      - ./playwright_engine:/app/playwright_engine
      - ./automation:/app/automation
      - ./reports:/app/reports
      - ./.env:/app/.env
    environment:
      - ENVIRONMENT=qa
      - HEADLESS=True
      - BROWSER=firefox
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
    command: celery -A qa_automation worker -l info
    depends_on:
      - redis

  redis:
    image: redis:7-alpine
    container_name: qa-automation-redis
    ports:
      - "6379:6379"
```

### .dockerignore

```
venv/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
.pytest_cache/
reports/
*.log
.DS_Store
.git/
.gitignore
.env.local
*.md
!README.md
```

---

## 🔄 Integración con CI/CD

### Bitbucket Pipelines

```yaml
# bitbucket-pipelines.yml
image: atlassian/default-image:latest

definitions:
  services:
    docker:
      memory: 3072

  steps:
    - step: &deploy-qa
        name: Deploy to QA
        services:
          - docker
        script:
          # Build Docker image
          - docker build -t qa-automation:latest .
          
          # Push to ECR (AWS)
          - aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin $ECR_REGISTRY
          - docker tag qa-automation:latest $ECR_REGISTRY/qa-automation:latest
          - docker push $ECR_REGISTRY/qa-automation:latest
          
          # Deploy to ECS Fargate
          - aws ecs update-service --cluster qa-automation-cluster --service qa-automation-service --force-new-deployment
          
          # Trigger QA tests after deployment
          - |
            curl -X POST https://qa-api.improvecolombia.com/api/automation/trigger-tests/ \
              -H "Authorization: Bearer $API_TOKEN" \
              -H "Content-Type: application/json" \
              -d '{"environment": "qa", "users": ["cristian", "rector_torres", "coordinador_torres"]}'

pipelines:
  branches:
    develop:
      - step: *deploy-qa
```

### Jenkins Pipeline

```groovy
// Jenkinsfile
pipeline {
    agent any
    
    environment {
        DOCKER_IMAGE = 'qa-automation'
        ECR_REGISTRY = '123456789.dkr.ecr.us-east-1.amazonaws.com'
    }
    
    stages {
        stage('Build') {
            steps {
                sh 'docker build -t ${DOCKER_IMAGE}:${BUILD_NUMBER} .'
            }
        }
        
        stage('Push to ECR') {
            steps {
                sh '''
                    aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${ECR_REGISTRY}
                    docker tag ${DOCKER_IMAGE}:${BUILD_NUMBER} ${ECR_REGISTRY}/${DOCKER_IMAGE}:${BUILD_NUMBER}
                    docker push ${ECR_REGISTRY}/${DOCKER_IMAGE}:${BUILD_NUMBER}
                '''
            }
        }
        
        stage('Deploy to QA') {
            steps {
                sh 'aws ecs update-service --cluster qa-automation-cluster --service qa-automation-service --force-new-deployment'
            }
        }
        
        stage('Trigger QA Tests') {
            steps {
                sh '''
                    curl -X POST https://qa-api.improvecolombia.com/api/automation/trigger-tests/ \
                      -H "Authorization: Bearer ${API_TOKEN}" \
                      -H "Content-Type: application/json" \
                      -d '{"environment": "qa", "users": ["cristian", "rector_torres", "coordinador_torres"]}'
                '''
            }
        }
    }
}
```

---

## 🚀 Despliegue y Ejecución

### 1. Construcción de la Imagen

```bash
# Construir imagen
docker build -t qa-automation:latest .

# Verificar imagen
docker images | grep qa-automation
```

### 2. Ejecución Local (Testing)

```bash
# Ejecutar contenedor
docker run -d \
  --name qa-automation-test \
  -e ENVIRONMENT=qa \
  -e HEADLESS=True \
  -e BROWSER=firefox \
  -e QA_USER_CRISTIAN_USERNAME=cristian.profesor \
  -e QA_USER_CRISTIAN_PASSWORD=Improve01 \
  -v $(pwd)/reports:/app/reports \
  qa-automation:latest \
  python manage.py automation run_tests --users cristian rector_torres coordinador_torres
```

### 3. Ejecución en AWS Fargate

**Task Definition (ECS):**

```json
{
  "family": "qa-automation-fargate",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "containerDefinitions": [
    {
      "name": "qa-automation",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/qa-automation:latest",
      "essential": true,
      "environment": [
        {"name": "ENVIRONMENT", "value": "qa"},
        {"name": "HEADLESS", "value": "True"},
        {"name": "BROWSER", "value": "firefox"}
      ],
      "secrets": [
        {
          "name": "QA_USER_CRISTIAN_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:qa-automation/passwords"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/qa-automation",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "mountPoints": [
        {
          "sourceVolume": "reports",
          "containerPath": "/app/reports"
        }
      ]
    }
  ],
  "volumes": [
    {
      "name": "reports",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-12345678",
        "rootDirectory": "/reports"
      }
    }
  ]
}
```

### 4. API Endpoint para Trigger

```python
# automation/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .tasks import execute_qa_tests

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_tests(request):
    """
    Endpoint para trigger manual o automático de pruebas QA
    """
    environment = request.data.get('environment', 'qa')
    users = request.data.get('users', [])
    execution_name = request.data.get('execution_name', f'ejecucion_{timezone.now().strftime("%Y%m%d_%H%M%S")}')
    
    # Ejecutar asíncronamente con Celery
    task = execute_qa_tests.delay(
        environment=environment,
        users=users,
        execution_name=execution_name
    )
    
    return Response({
        'task_id': task.id,
        'status': 'queued',
        'message': f'Pruebas QA encoladas para {len(users)} usuarios'
    }, status=status.HTTP_202_ACCEPTED)
```

### 5. Celery Task

```python
# automation/tasks.py
from celery import shared_task
from django.conf import settings
import subprocess
import os

@shared_task
def execute_qa_tests(environment, users, execution_name):
    """
    Ejecuta pruebas QA de forma asíncrona
    """
    # Configurar variables de entorno
    env = os.environ.copy()
    env['ENVIRONMENT'] = environment
    env['HEADLESS'] = 'True'
    env['BROWSER'] = 'firefox'
    env['EJECUCION_NAME'] = execution_name
    
    # Construir comando pytest
    cmd = [
        'pytest',
        'playwright_engine/tests/test_multicalendario_modulos.py',
        '-v',
        '--timeout=900',
        f'--html=reports/ejecuciones/{execution_name}/report_multicalendario.html',
        '--self-contained-html',
        '-m', 'multicalendario and qa'
    ]
    
    # Filtrar por usuarios si se especifican
    if users:
        for user in users:
            cmd.extend(['-k', user])
    
    # Ejecutar
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    
    return {
        'status': 'completed' if result.returncode == 0 else 'failed',
        'returncode': result.returncode,
        'stdout': result.stdout,
        'stderr': result.stderr
    }
```

---

## 📝 Checklist de Migración

### Fase 1: Preparación
- [ ] Crear estructura Django
- [ ] Migrar `config/settings.py` a `playwright_engine/config/settings.py`
- [ ] Migrar `pages/` a `playwright_engine/pages/`
- [ ] Migrar `tests/` a `playwright_engine/tests/`
- [ ] Migrar `utils/` a `playwright_engine/utils/`
- [ ] Adaptar imports en tests

### Fase 2: Docker
- [ ] Crear Dockerfile optimizado
- [ ] Crear docker-compose.yml para desarrollo
- [ ] Crear .dockerignore
- [ ] Probar construcción de imagen localmente
- [ ] Verificar instalación de Firefox y Playwright

### Fase 3: Django Integration
- [ ] Crear modelos para ejecuciones y reportes
- [ ] Crear API endpoints (DRF)
- [ ] Crear Celery tasks
- [ ] Crear management command para ejecutar tests
- [ ] Configurar Redis/Celery broker

### Fase 4: CI/CD
- [ ] Configurar Bitbucket Pipelines o Jenkins
- [ ] Configurar ECR y ECS (si usa AWS)
- [ ] Configurar webhook para trigger automático
- [ ] Probar pipeline completo

### Fase 5: Testing
- [ ] Ejecutar tests en contenedor local
- [ ] Verificar generación de reportes
- [ ] Probar API endpoints
- [ ] Probar trigger desde CI/CD
- [ ] Validar dashboard de reportes

---

## 🔒 Seguridad

### Variables de Entorno Sensibles

Usar AWS Secrets Manager o similar:

```python
# automation/utils/secrets.py
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager', region_name='us-east-1')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# Uso
secrets = get_secret('qa-automation/passwords')
QA_USER_PASSWORD = secrets['cristian_password']
```

### Permisos IAM (AWS)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:us-east-1:123456789:secret:qa-automation/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken",
        "ecr:BatchCheckLayerAvailability",
        "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage"
      ],
      "Resource": "*"
    }
  ]
}
```

---

## 📊 Monitoreo y Logs

### CloudWatch Logs (AWS)

```python
# automation/utils/logging.py
import logging
import watchtower

logger = logging.getLogger('qa_automation')
logger.addHandler(watchtower.CloudWatchLogHandler(
    log_group='/ecs/qa-automation',
    stream_name='automation-tests'
))
```

### Métricas

```python
# automation/utils/metrics.py
import boto3

cloudwatch = boto3.client('cloudwatch')

def send_metric(metric_name, value, unit='Count'):
    cloudwatch.put_metric_data(
        Namespace='QA/Automation',
        MetricData=[
            {
                'MetricName': metric_name,
                'Value': value,
                'Unit': unit
            }
        ]
    )
```

---

## ✅ Conclusión

Esta arquitectura permite:

1. **Escalabilidad**: Ejecutar múltiples pruebas en paralelo
2. **Confiabilidad**: Aislamiento en contenedores
3. **Mantenibilidad**: Código organizado y separado por responsabilidades
4. **Integración**: Fácil integración con CI/CD pipelines
5. **Observabilidad**: Logs y métricas centralizadas

**Próximos pasos:**
1. Implementar estructura Django básica
2. Migrar código de Playwright
3. Crear Dockerfile y probar localmente
4. Integrar con CI/CD
5. Desplegar en producción

---

**Última actualización:** 2025-01-06  
**Versión:** 1.0  
**Autor:** Equipo de QA Automation iM-PROVE

