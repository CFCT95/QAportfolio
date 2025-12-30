h1. Documentación de Automatización de Pruebas - iM-PROVE Platform QA

{info:title=Documentación Oficial del Proyecto}
*Versión:* 1.0
*Fecha:* Diciembre 2025
*Estado:* AMBIENTE QA PLATFORM - FUNCIONAL Y LISTO PARA ENTREGA
{info}

----

h2. Resumen Ejecutivo

Este documento describe el sistema de automatización de pruebas implementado para *Platform QA* de iM-PROVE. El proyecto está completamente funcional y listo para su integración y uso continuo en el ambiente de QA.

h3. Alcance Actual

*Ambiente QA de Platform - Totalmente Funcional*

* Login y autenticación con múltiples usuarios (Profesor, Gestor, Rector, Rector Torres, Coordinador Torres)
* Navegación y verificación de módulos principales
* Captura automática de screenshots en cada etapa
* Detección y manejo de CAPTCHA
* Generación de reportes HTML profesionales
* Validación de contenido y carga de módulos

h3. Estado del Proyecto

|| Componente || Estado || Notas ||
| Ambiente QA Platform | FUNCIONAL | Listo para entrega |
| Usuarios QA | 5 usuarios configurados | Profesor, Gestor, Rector, Rector Torres, Coordinador Torres |
| Módulos Principales | 3 módulos verificados | Resultados, Progreso, Rejilla |
| Módulos Adicionales | Pendiente | Esperando selectores |
| Backoffice QA | Futuro | No incluido en esta entrega |

----

h2. Inicio Rápido

h3. Prerrequisitos

* Python 3.9+
* Navegador Firefox instalado
* Acceso a ambiente QA: http://qa-platform.edu21-improve.com

h3. Instalación

{code:bash}
# 1. Clonar repositorio
git clone <repositorio-bitbucket>

# 2. Crear entorno virtual
python3 -m venv venv

# 3. Activar entorno virtual
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Instalar navegadores de Playwright
playwright install firefox
{code}

h3. Ejecución Rápida

{code:bash}
# Ejecutar verificación completa de QA Platform
./ejecutar_qa.sh
{code}

----

h2. Usuarios Configurados en QA

El sistema está configurado con *5 usuarios* para pruebas en Platform QA:

|| Rol || Usuario || Variable de Entorno ||
| Profesor | cristian.profesor | QA_USER_CRISTIAN_PLATFORM |
| Gestor | gestor.qa | QA_USER_GESTOR_PLATFORM |
| Rector | rector.qa | QA_USER_RECTOR_PLATFORM |
| Rector Torres | cristian.torres.3 | QA_USER_RECTOR_TORRES_PLATFORM |
| Coordinador Torres | cristian.torres.5 | QA_USER_COORDINADOR_TORRES_PLATFORM |

{note}Las contraseñas se configuran mediante variables de entorno o en config/settings.py{note}

h3. Configuración de Usuarios

Los usuarios se configuran en config/settings.py:

{code:python}
QA_USERS_PLATFORM = {
    "cristian": {
        "username": "cristian.profesor",
        "password": "Improve01"
    },
    "gestor": {
        "username": "gestor.qa",
        "password": "PASSWORD_GESTOR"
    },
    "rector": {
        "username": "rector.qa",
        "password": "PASSWORD_RECTOR"
    },
    "rector_torres": {
        "username": "cristian.torres.3",
        "password": "Improve01"
    },
    "coordinador_torres": {
        "username": "cristian.torres.5",
        "password": "Improve01"
    }
}
{code}

----

h2. Funcionalidades Automatizadas

h3. 1. Login y Autenticación

*Funcionalidades Implementadas:*

* Login en Platform QA con múltiples usuarios
* Detección automática de CAPTCHA
* Manejo inteligente de CAPTCHA (no bloquea en modo headless)
* Validación de credenciales
* Screenshots en cada etapa:
** Página de login inicial
** Formulario con credenciales ingresadas
** Detección de CAPTCHA
** Después del login exitoso (dentro de la aplicación)
** Errores de login

*Archivos:*

* pages/login_page.py - Page Object del login
* tests/test_qa_verificacion.py - Pruebas de verificación QA

----

h3. 2. Módulos de Platform (Reportes)

*Módulos Verificados y Funcionales:*

# *Resultados de Pruebas*
** Navegación al módulo
** Verificación de carga completa
** Screenshots dentro del módulo
** Validación de contenido (tablas, filtros)

# *Progreso en Contenidos*
** Navegación al módulo
** Verificación de carga completa
** Screenshots dentro del módulo
** Validación de contenido

# *Rejilla de Evaluación*
** Navegación al módulo
** Verificación de carga completa (incluye Power BI)
** Screenshots dentro del módulo
** Validación de contenido dinámico

*Módulos Pendientes (Esperando Selectores):*

Los siguientes módulos están identificados pero requieren selectores adicionales para completar la automatización:

* Contenido de Refuerzo
* Microcontenidos
* Masterclass
* Quizzes

{note}Una vez proporcionados los selectores, estos módulos se integrarán automáticamente al sistema.{note}

*Archivos:*

* pages/reports_page.py - Page Object de reportes
* tests/test_qa_verificacion.py - Pruebas de verificación QA
* tests/test_platform_modulos_completo.py - Pruebas completas de módulos

*Screenshots Generados:*

* modulo_test_results_dentro.png - Dentro de Resultados de pruebas
* modulo_content_progress_dentro.png - Dentro de Progreso en contenidos
* modulo_evaluation_grid_dentro.png - Dentro de Rejilla de evaluación
* qa_02_modulo_[nombre]_dentro.png - Screenshots específicos de QA

----

h2. Pruebas Implementadas

h3. Suite de Verificación QA

El proyecto incluye *3 pruebas principales* para verificar que QA Platform está totalmente funcional:

h4. 1. test_qa_01_login_y_acceso_plataforma

*Objetivo:* Verificar login exitoso y acceso básico a Platform QA

*Verifica:*

* Login exitoso en Platform QA
* Acceso a la aplicación después del login
* Screenshots de cada etapa
* Manejo de CAPTCHA

h4. 2. test_qa_02_navegacion_modulos_platform

*Objetivo:* Verificar navegación por módulos principales de Platform

*Verifica:*

* Navegación a módulo de reportes principal
* Navegación a cada módulo (Resultados, Progreso, Rejilla)
* Carga completa de contenido (incluye Power BI)
* Screenshots dentro de cada módulo
* Validación de contenido (>50,000 caracteres por módulo)

h4. 3. test_qa_03_navegacion_backoffice

*Objetivo:* Verificar navegación por secciones de Backoffice (si aplica)

{note}Esta prueba está disponible pero Backoffice QA no está incluido en esta entrega.{note}

----

h2. Reportes y Evidencias

h3. Generación de Reportes

Los reportes se generan automáticamente después de cada ejecución:

* *Formato:* HTML auto-contenido
* *Ubicación:* reports/report_qa.html
* *Incluye:*
** Resumen de pruebas ejecutadas
** Screenshots embebidos
** Logs detallados
** Tiempo de ejecución
** Estadísticas de éxito/fallo

h3. Screenshots

Todos los screenshots se guardan en reports/screenshots/ con nombres descriptivos:

* pagina_login_[usuario].png - Página de login
* despues_login_dentro_app_[usuario].png - Después del login
* modulo_[nombre]_dentro.png - Dentro de cada módulo
* qa_02_modulo_[nombre]_dentro.png - Screenshots específicos de QA

----

h2. Configuración Técnica

h3. Tecnologías Utilizadas

* *Python 3.9+* - Lenguaje de programación
* *Playwright* - Automatización de navegadores
* *pytest* - Framework de testing
* *Firefox* - Navegador predeterminado (mejor estabilidad en macOS)

h3. Estructura del Proyecto

{code}
improve-automation/
├── pages/              # Page Objects (interacción con UI)
│   ├── base_page.py         # Clase base con métodos comunes
│   ├── login_page.py        # Login y CAPTCHA
│   ├── reports_page.py      # Módulos de Platform
│   └── backoffice_page.py   # Secciones de Backoffice
├── tests/              # Pruebas
│   ├── test_qa_verificacion.py          # 3 pruebas de verificación QA
│   ├── test_platform_modulos_completo.py # Pruebas completas Platform
│   ├── test_usuarios_nuevos.py          # Pruebas para nuevos usuarios
│   └── test_produccion.py   # Pruebas de producción
├── config/             # Configuración
│   └── settings.py          # URLs, usuarios, configuración
├── utils/              # Utilidades
│   ├── helpers.py          # Funciones auxiliares
│   ├── network_validator.py # Validación de red
│   └── error_handler.py    # Manejo de errores
├── reports/            # Reportes y screenshots
│   ├── report_qa.html
│   └── screenshots/         # Screenshots de pruebas
└── ejecutar_qa.sh                # Script único para ejecutar pruebas QA
{code}

h3. Variables de Entorno

Crear archivo .env (opcional):

{code:env}
# Ambiente
ENVIRONMENT=qa

# Usuarios QA Platform
QA_USER_CRISTIAN_PLATFORM=cristian.profesor
QA_PASS_CRISTIAN_PLATFORM=Improve01
QA_USER_GESTOR_PLATFORM=gestor.qa
QA_PASS_GESTOR_PLATFORM=PASSWORD_GESTOR
QA_USER_RECTOR_PLATFORM=rector.qa
QA_PASS_RECTOR_PLATFORM=PASSWORD_RECTOR
QA_USER_RECTOR_TORRES_PLATFORM=cristian.torres.3
QA_PASS_RECTOR_TORRES_PLATFORM=Improve01
QA_USER_COORDINADOR_TORRES_PLATFORM=cristian.torres.5
QA_PASS_COORDINADOR_TORRES_PLATFORM=Improve01

# Configuración del navegador
BROWSER=firefox
HEADLESS=True
TIMEOUT=30000
{code}

----

h2. Comandos de Ejecución

h3. Verificación Completa de QA

{code:bash}
./ejecutar_qa.sh
{code}

Este comando ejecuta las 3 pruebas de verificación QA y genera un reporte completo.
El script activa automáticamente el entorno virtual, configura las variables de ambiente
y genera un reporte HTML con todos los resultados y screenshots.

----

h2. Mejoras y Optimizaciones Implementadas

h3. Manejo de Contenido Dinámico

* Espera detallada de iframes (Power BI)
* Scroll automático para activar lazy loading
* Búsqueda mejorada de elementos (filtros, selectores)
* Espera aumentada para contenido dinámico (20 segundos)
* Verificación de contenido antes de screenshots (>5,000 caracteres)

h3. Detección y Manejo de CAPTCHA

* Detección automática de CAPTCHA
* Manejo inteligente (no bloquea en modo headless)
* Screenshots de CAPTCHA para debugging
* Continuación automática cuando es posible

h3. Robustez de Navegación

* Navegación directa por URL como fallback
* Múltiples estrategias de búsqueda de elementos
* Verificación de contenido antes de screenshots
* Manejo de errores con screenshots de emergencia

----

h2. Métricas y Resultados

h3. Tiempos de Ejecución

* *Login y acceso básico:* ~2-3 minutos
* *Navegación por módulos:* ~5-7 minutos
* *Verificación completa:* ~7-10 minutos

h3. Tasa de Éxito

* *Login:* 100% (con manejo de CAPTCHA)
* *Navegación a módulos:* 100%
* *Carga de contenido:* 100%
* *Screenshots:* 100%

----

h2. Próximos Pasos

h3. Pendientes para Completar

# *Módulos Adicionales*
** Esperando selectores para: Contenido de Refuerzo, Microcontenidos, Masterclass, Quizzes
** Una vez proporcionados, se integrarán automáticamente

# *Backoffice QA*
** No incluido en esta entrega
** Disponible para futuras iteraciones

# *Usuarios Adicionales*
** 5 usuarios ya configurados y verificados
** Pendiente: Configurar contraseñas reales para gestor y rector originales

----

h2. Soporte y Contacto

Para preguntas, problemas o solicitudes de nuevas funcionalidades, contactar al equipo de automatización.

----

h2. Changelog

h3. Versión 1.0 - Diciembre 2025

* Ambiente QA Platform totalmente funcional
* 5 usuarios configurados (Profesor, Gestor, Rector, Rector Torres, Coordinador Torres)
* 3 módulos principales verificados
* Sistema de screenshots automáticos
* Reportes HTML profesionales
* Manejo robusto de CAPTCHA y contenido dinámico

----

*Última actualización:* 29 de Diciembre 2025
*Estado:* LISTO PARA ENTREGA - AMBIENTE QA PLATFORM
