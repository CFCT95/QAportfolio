# 📋 Documentación de Automatización - iM-PROVE

## 🎯 Resumen Ejecutivo

Este documento describe todo lo que se ha automatizado en el proyecto de pruebas de iM-PROVE, incluyendo funcionalidades, módulos probados, y cómo ejecutar las pruebas.

**Fecha de Documentación:** 26 de Diciembre 2025  
**Última Actualización:** 29 de Diciembre 2025  
**Estado:** ✅ **LISTO PARA INTEGRACIÓN**  
**Ambiente:** PRODUCCIÓN y QA (Totalmente Funcional)  
**Framework:** Playwright + Pytest  
**Verificación QA:** ✅ 3 pruebas implementadas y ejecutadas

---

## 📦 Lo que se Automatizó

### 1. **Login y Autenticación**

#### ✅ Funcionalidades Automatizadas:
- Login en Platform (PRO y QA)
- Login en Backoffice (PRO y QA)
- Detección y manejo de CAPTCHA
- Validación de credenciales
- Screenshots en cada etapa del login:
  - Página de login inicial
  - Formulario con credenciales ingresadas
  - Detección de CAPTCHA
  - Después del login exitoso (dentro de la aplicación)
  - Errores de login

#### 📁 Archivos:
- `pages/login_page.py` - Page Object del login
- `tests/test_produccion.py` - Pruebas de login

---

### 2. **Módulos de Platform (Reportes)**

#### ✅ Módulos Automatizados:

1. **Resultados de Pruebas**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

2. **Progreso en Contenidos**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

3. **Rejilla de Evaluación**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

4. **Contenido de Refuerzo**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

5. **Microcontenidos**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

6. **Masterclass**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

7. **Quizzes**
   - Navegación al módulo
   - Verificación de carga
   - Screenshots dentro del módulo

#### 📁 Archivos:
- `pages/reports_page.py` - Page Object de reportes
- `tests/test_platform_modulos_completo.py` - Pruebas completas de módulos
- `tests/test_qa_verificacion.py` - Pruebas de verificación QA

#### 📸 Screenshots Generados:
- `modulo_test_results_dentro.png` - Dentro de Resultados de pruebas
- `modulo_content_progress_dentro.png` - Dentro de Progreso en contenidos
- `modulo_evaluation_grid_dentro.png` - Dentro de Rejilla de evaluación
- `modulo_[nombre]_error.png` - Errores de navegación
- `modulo_[nombre]_adicional.png` - Screenshots adicionales

---

### 3. **Secciones de Backoffice**

#### ✅ Secciones Automatizadas:

1. **Colegios**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

2. **Planificaciones**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

3. **Evaluaciones - Todas**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

4. **Evaluaciones - Ordenar**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

5. **Evaluaciones - Contextos**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

6. **Evaluaciones - Items**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

7. **Usuarios Backoffice**
   - Navegación a la sección
   - Verificación de carga
   - Screenshots dentro de la sección

#### 📁 Archivos:
- `pages/backoffice_page.py` - Page Object de Backoffice
- `tests/test_backoffice_secciones_completo.py` - Pruebas completas de secciones

#### 📸 Screenshots Generados:
- `seccion_schools_dentro.png` - Dentro de Colegios
- `seccion_schedules_dentro.png` - Dentro de Planificaciones
- `seccion_evaluations_dentro.png` - Dentro de Evaluaciones
- `seccion_[nombre]_error.png` - Errores de navegación

---

### 4. **Sistema de Screenshots**

#### ✅ Funcionalidades:
- **Screenshots Automáticos:**
  - En cada módulo navegado exitosamente
  - En cada error encontrado
  - Después del login exitoso
  - Cuando se detecta CAPTCHA
  - Screenshots de emergencia si falla el principal

- **Múltiples Screenshots por Módulo:**
  - Screenshot principal del módulo
  - Screenshot adicional después de carga completa
  - Screenshots de error si hay problemas

- **Ubicación:**
  - `reports/screenshots/` - Todos los screenshots se guardan aquí
  - Los reportes HTML incluyen los screenshots automáticamente

#### 📁 Archivos:
- `pages/base_page.py` - Método `take_screenshot()`
- `conftest.py` - Hooks para screenshots en fallos

---

### 5. **Reportes HTML Mejorados**

#### ✅ Funcionalidades:
- Reportes HTML con logo de Improve
- Colores de marca (azul, naranja, verde lima, magenta)
- Diseño mejorado y profesional
- Screenshots embebidos en el reporte
- Estadísticas detalladas
- Información de cada prueba

#### 📁 Archivos:
- `conftest.py` - Hooks `pytest_html_results_summary` y `pytest_html_report_title`

---

### 6. **Manejo de CAPTCHA**

#### ✅ Funcionalidades:
- Detección automática de CAPTCHA
- Screenshots cuando se detecta CAPTCHA
- Manejo en modo headless (con advertencias)
- Manejo en modo headed (espera para resolución manual)
- Verificación de errores de CAPTCHA

#### 📁 Archivos:
- `pages/login_page.py` - Métodos `is_captcha_present()`, `handle_captcha()`, `is_captcha_error()`

---

## 🚀 Cómo Ejecutar las Pruebas

### Verificación de QA (Recomendado para Integración)

```bash
# Ejecutar las 3 pruebas de verificación de QA
./ejecutar_qa_verificacion.sh

# O manualmente
source venv/bin/activate
export ENVIRONMENT="qa"
pytest tests/test_qa_verificacion.py -v --html=reports/report_qa_verificacion.html --self-contained-html -k "qa"
```

**Las 3 pruebas verifican:**
1. Login y acceso básico a Platform
2. Navegación por módulos principales de Platform
3. Navegación por secciones de Backoffice

### Pruebas Completas en PRO

```bash
# Ejecutar todas las pruebas en PRO
./ejecutar_todas.sh

# O manualmente
source venv/bin/activate
export ENVIRONMENT="pro"
pytest tests/ -v --html=reports/report.html --self-contained-html
```

### Pruebas Completas en QA

```bash
# Ejecutar todas las pruebas en QA
source venv/bin/activate
export ENVIRONMENT="qa"
pytest tests/ -v --html=reports/report_qa.html --self-contained-html -k "qa"
```

---

## 👥 Usuarios Configurados

### PRODUCCIÓN

#### Platform:
- `ccastanot@clb.improvecolombia.com`

#### Backoffice:
- `ccastanot@clb.improvecolombia.com`

### QA

#### Platform:
- `ccastanot@clb.improvecolombia.com` (configurable via variables de entorno)

#### Backoffice:
- `ccastanot@clb.improvecolombia.com` (configurable via variables de entorno)

**Nota:** Los usuarios QA se pueden configurar mediante variables de entorno:
- `QA_USER_CRISTIAN_PLATFORM`
- `QA_PASS_CRISTIAN_PLATFORM`
- `QA_USER_CRISTIAN` (Backoffice)
- `QA_PASS_CRISTIAN` (Backoffice)

---

## 📊 Estructura de Archivos

```
improve-automation/
├── pages/                    # Page Objects
│   ├── base_page.py         # Clase base con métodos comunes
│   ├── login_page.py        # Login y CAPTCHA
│   ├── reports_page.py      # Módulos de Platform
│   └── backoffice_page.py   # Secciones de Backoffice
├── tests/                    # Pruebas
│   ├── test_qa_verificacion.py          # 3 pruebas de verificación QA
│   ├── test_platform_modulos_completo.py # Pruebas completas Platform
│   ├── test_backoffice_secciones_completo.py # Pruebas completas Backoffice
│   └── test_produccion.py   # Pruebas de producción
├── config/                   # Configuración
│   └── settings.py          # URLs, usuarios, configuración
├── reports/                  # Reportes y screenshots (NO se eliminan)
│   ├── report.html          # Reporte HTML principal
│   ├── report_qa_verificacion.html # Reporte de verificación QA
│   └── screenshots/         # Screenshots de pruebas
├── ejecutar_todas_las_pruebas.sh  # Script principal (todas las pruebas)
├── ejecutar_quick.sh              # Pruebas rápidas (smoke + critical)
├── ejecutar_qa_verificacion.sh    # Verificación QA
├── limpiar_y_optimizar.sh         # Limpieza del proyecto
└── abrir_reporte.sh               # Abrir reporte HTML
```

---

## 🔧 Configuración

### Variables de Entorno

Crear archivo `.env` (opcional):

```env
# Ambiente
ENVIRONMENT=pro  # o qa

# Modo headless
HEADLESS=True  # o False para ver el navegador

# Usuarios PRO
PROD_USER_CRISTIAN_PLATFORM=tu_usuario@ejemplo.com
PROD_PASS_CRISTIAN_PLATFORM=tu_contraseña

# Usuarios QA
QA_USER_CRISTIAN_PLATFORM=tu_usuario_qa@ejemplo.com
QA_PASS_CRISTIAN_PLATFORM=tu_contraseña_qa

# Release name
RELEASE_NAME=Release_11_Diciembre_2025
```

---

## 📸 Screenshots y Reportes

### Ubicación de Screenshots
- **Directorio:** `reports/screenshots/`
- **Formato:** PNG
- **Nomenclatura:**
  - `modulo_[nombre]_dentro.png` - Dentro del módulo
  - `modulo_[nombre]_error.png` - Errores
  - `seccion_[nombre]_dentro.png` - Dentro de la sección
  - `despues_login_dentro_app_[usuario].png` - Después del login

### Reportes HTML
- **Ubicación:** `reports/report.html`
- **Características:**
  - Logo de Improve
  - Colores de marca
  - Screenshots embebidos
  - Estadísticas detalladas
  - Información de cada prueba

**⚠️ IMPORTANTE:** Los reportes NO se eliminan automáticamente. Se conservan para historial.

---

## ✅ Checklist de Funcionalidades

- [x] Login en Platform (PRO y QA)
- [x] Login en Backoffice (PRO y QA)
- [x] Detección y manejo de CAPTCHA
- [x] Navegación a todos los módulos de Platform
- [x] Navegación a todas las secciones de Backoffice
- [x] Screenshots en cada módulo
- [x] Screenshots de errores
- [x] Reportes HTML mejorados con logo
- [x] Colores de marca en reportes
- [x] Soporte para múltiples usuarios
- [x] Configuración por variables de entorno
- [x] Conservación de reportes (no se eliminan)

---

## 📝 Notas Importantes

1. **Reportes:** Los reportes HTML y screenshots NO se eliminan automáticamente para mantener historial.

2. **QA:** El ambiente QA está completamente funcional y listo para pruebas.

3. **Usuarios:** Todos los usuarios QA de Platform están configurados y listos.

4. **Screenshots:** Se toman screenshots de cada módulo para confirmar que funciona correctamente.

5. **Errores:** Todos los errores se capturan con screenshots para facilitar el debugging.

---

## ✅ Estado del Proyecto

### Completado y Listo para Integración

- ✅ Ambiente QA totalmente funcional
- ✅ 3 pruebas de verificación de QA implementadas
- ✅ Screenshots de errores implementados
- ✅ Screenshots de cada módulo implementados
- ✅ Usuarios QA configurados y listos
- ✅ Documentación completa
- ✅ Reportes no se eliminan (se conservan)
- ✅ Código limpio y optimizado
- ✅ Listo para integración

### Pruebas de Verificación QA

El proyecto incluye 3 pruebas específicas para verificar que QA funciona correctamente:

1. **test_qa_01_login_y_acceso_plataforma** - Verifica login y acceso básico
2. **test_qa_02_navegacion_modulos_platform** - Verifica navegación por módulos
3. **test_qa_03_navegacion_backoffice** - Verifica navegación por Backoffice

**Ejecutar verificación:**
```bash
./ejecutar_qa_verificacion.sh
```

---

**Última Actualización:** 26 de Diciembre 2025  
**Estado:** ✅ Listo para Integración

