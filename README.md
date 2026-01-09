# 🤖 Automatización de Pruebas - iM-PROVE

Sistema de pruebas automatizadas para validar Platform en ambiente QA.

## 🚀 Inicio Rápido

### **Ejecución Local:**

```bash
# 1. Activar entorno virtual
source venv/bin/activate

# 2. Instalar/actualizar dependencias (si es necesario)
pip install -r requirements.txt

# 3. Ejecutar pruebas de QA
./ejecutar_qa.sh

# O ejecutar prueba específica de usuarios y módulos (ideal para demostraciones)
./ejecutar_usuarios_modulos.sh
```

### **Ejecución Separada por Aplicación y Usuario:**

```bash
# Platform - usuario específico
./scripts/ejecutar_platform_usuario.sh cristian qa

# Backoffice - usuario específico
./scripts/ejecutar_backoffice_usuario.sh cristian qa

# Todas las pruebas (todos los usuarios)
./scripts/ejecutar_todos_usuarios.sh qa
```

### **Despliegue en AWS Fargate:**

```bash
# Ver guía completa de despliegue
cat GUIA_DESPLIEGUE_FARGATE.md

# Setup inicial (una vez)
./aws/setup-fargate.sh
```

## 📋 Tecnologías

- **Python 3.9+**
- **Playwright** - Automatización de navegadores
- **pytest** - Framework de testing
- **Firefox** - Navegador predeterminado

## 🎯 Funcionalidades

- ✅ Login y autenticación con múltiples usuarios
- ✅ Navegación en módulos de Platform y Backoffice
- ✅ Detección y manejo de CAPTCHA
- ✅ Screenshots automáticos en cada etapa
- ✅ Reportes HTML profesionales
- ✅ Validación de contenido y carga de módulos
- ✅ **Ejecución separada por aplicación (Platform/Backoffice) y usuario**
- ✅ **Despliegue en AWS Fargate con CI/CD automático**
- ✅ **Ejecución automática después de cada push**

## 📁 Estructura

```
improve-automation/
├── pages/                      # Page Objects (interacción con UI)
├── tests/                      # Casos de prueba
├── config/                     # Configuración (URLs, usuarios)
├── utils/                      # Utilidades
├── scripts/                    # Scripts de ejecución
│   ├── ejecutar_platform_usuario.sh    # Platform - usuario específico
│   ├── ejecutar_backoffice_usuario.sh # Backoffice - usuario específico
│   ├── ejecutar_todos_usuarios.sh     # Todas las pruebas
│   └── docker-entrypoint.sh            # Entrypoint para Docker
├── aws/                        # Configuración AWS Fargate
│   ├── ecs-task-definition.json        # Task Definition ECS
│   └── setup-fargate.sh                # Script de setup inicial
├── ejecutar_qa.sh              # Script para ejecutar pruebas QA completas
├── ejecutar_usuarios_modulos.sh # Script para prueba de usuarios y módulos (demo)
├── Dockerfile                   # Imagen Docker para Fargate
├── bitbucket-pipelines.yml     # CI/CD Pipeline
├── CONFLUENCE/                 # Documentación para Confluence
├── ARQUITECTURA_AWS_FARGATE.md # Arquitectura y costos AWS
├── GUIA_DESPLIEGUE_FARGATE.md  # Guía de despliegue
└── reports/                    # Reportes y screenshots
    └── screenshots/            # Screenshots organizados por usuario
```

## 📚 Documentación

### **Documentación General:**
- `CONFLUENCE/` - **⭐ Documentación completa lista para Confluence** (carpeta con múltiples páginas)
- `DOCUMENTACION_AUTOMATIZACION_CONFLUENCE.md` - Documentación consolidada (legacy)

### **Despliegue AWS Fargate:**
- `ARQUITECTURA_AWS_FARGATE.md` - **🏗️ Arquitectura completa, costos y diseño**
- `GUIA_DESPLIEGUE_FARGATE.md` - **🚀 Guía paso a paso para desplegar en Fargate**

### **Uso:**
- `README.md` - Esta guía

## 🔧 Configuración

Las URLs y usuarios se configuran en `config/settings.py` o mediante variables de entorno (`.env`).

## 📊 Reportes

Los reportes se generan automáticamente en `reports/report_qa.html` con:
- Resumen de pruebas ejecutadas
- Screenshots embebidos
- Logs detallados
- Estadísticas de éxito/fallo

---

**Última actualización**: Diciembre 2025
