h1. Configuración Técnica - Para Desarrolladores

{panel:title=Objetivo de esta página}
Esta página contiene información técnica detallada para desarrolladores que necesitan entender, modificar o extender el sistema.
{panel}

----

h2. Tecnologías Utilizadas

El sistema está construido con las siguientes tecnologías:

|| Tecnología || Versión || Propósito ||
| Python | 3.9+ | Lenguaje de programación principal |
| Playwright | Latest | Automatización de navegadores |
| pytest | Latest | Framework de testing |
| Firefox | Latest | Navegador predeterminado (mejor estabilidad en macOS) |

h3. ¿Por qué estas tecnologías?

* *Python:* Lenguaje ampliamente usado, fácil de leer y mantener
* *Playwright:* Moderno, rápido y confiable para automatización
* *pytest:* Framework estándar de la industria para pruebas en Python
* *Firefox:* Mejor estabilidad en macOS, donde se desarrolla principalmente

----

h2. Estructura del Proyecto

h3. Organización de Carpetas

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

h3. Descripción de Componentes

* *pages/:* Contiene los Page Objects - clases que representan las páginas de la aplicación
* *tests/:* Contiene todas las pruebas automatizadas
* *config/:* Configuración centralizada (URLs, usuarios, etc.)
* *utils/:* Funciones auxiliares reutilizables
* *reports/:* Donde se guardan los reportes y screenshots generados

----

h2. Page Object Model (POM)

El proyecto utiliza el patrón Page Object Model, que significa:

* Cada página de la aplicación tiene una clase correspondiente
* La clase contiene métodos para interactuar con esa página
* Los selectores (CSS, XPath) están centralizados en la clase
* Facilita el mantenimiento cuando la UI cambia

h3. Ejemplo de Page Object

{code:python}
class LoginPage(BasePage):
    USERNAME_INPUT = "#id_username"
    PASSWORD_INPUT = "#id_password"
    LOGIN_BUTTON = "button[type='submit']"
    
    def login(self, username, password):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
{code}

----

h2. Variables de Entorno

h3. Configuración Básica

Crear archivo *.env* en la raíz del proyecto:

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

h3. Variables Disponibles

|| Variable || Descripción || Valor por Defecto ||
| ENVIRONMENT | Ambiente a usar (qa/pro) | qa |
| BROWSER | Navegador a usar | firefox |
| HEADLESS | Ejecutar sin interfaz gráfica | True |
| TIMEOUT | Timeout en milisegundos | 30000 |

----

h2. Comandos Avanzados

h3. Ejecutar Pruebas Específicas

Ejecutar solo una prueba específica:

{code:bash}
pytest tests/test_qa_verificacion.py::TestQAVerificacion::test_qa_01_login_y_acceso_plataforma -v
{code}

h3. Ejecutar con Modo Visual (no headless)

Para ver el navegador mientras se ejecutan las pruebas:

{code:bash}
HEADLESS=False ./ejecutar_qa.sh
{code}

h3. Generar Reporte con Más Detalle

{code:bash}
pytest tests/test_qa_verificacion.py -v --html=reports/report_detallado.html --self-contained-html --tb=long
{code}

----

h2. Mejoras y Optimizaciones Implementadas

h3. Manejo de Contenido Dinámico

El sistema incluye mejoras específicas para manejar contenido que tarda en cargar:

* *Espera detallada de iframes:* Especialmente para Power BI (hasta 30 segundos por frame)
* *Scroll automático:* Para activar lazy loading de contenido
* *Búsqueda mejorada:* Múltiples selectores para encontrar elementos
* *Espera aumentada:* Hasta 20 segundos para contenido dinámico
* *Verificación de contenido:* Confirma que hay más de 5,000 caracteres antes de tomar screenshot

h3. Detección y Manejo de CAPTCHA

* *Detección automática:* Busca múltiples selectores comunes de CAPTCHA
* *Manejo inteligente:* No bloquea en modo headless
* *Screenshots de debugging:* Captura cuando detecta CAPTCHA
* *Continuación automática:* Intenta continuar aunque haya CAPTCHA

h3. Robustez de Navegación

* *Navegación directa por URL:* Como fallback si los clicks no funcionan
* *Múltiples estrategias:* Intenta diferentes formas de encontrar elementos
* *Verificación de contenido:* Confirma que el contenido se cargó antes de continuar
* *Manejo de errores:* Captura screenshots incluso cuando hay errores

----

h2. Extender el Sistema

h3. Agregar un Nuevo Módulo

Para agregar un nuevo módulo a las pruebas:

# Agregar selectores en *pages/reports_page.py*
# Crear método para navegar al módulo
# Agregar prueba en *tests/test_qa_verificacion.py*

h3. Agregar un Nuevo Usuario

Ver [02 - Usuarios y Configuración|02_USUARIOS_CONFIGURACION] para instrucciones detalladas.

h3. Agregar una Nueva Prueba

# Crear función de prueba en *tests/* con el prefijo *test_*
# Usar los fixtures de pytest proporcionados
# Seguir el patrón de las pruebas existentes

----

h2. Debugging

h3. Modo Visual

Para ver qué está pasando durante las pruebas:

{code:bash}
HEADLESS=False ./ejecutar_qa.sh
{code}

h3. Logs Detallados

Ejecutar con más verbosidad:

{code:bash}
pytest tests/ -v -s
{code}

El flag *-s* muestra los prints en la consola.

h3. Screenshots de Error

Los screenshots se capturan automáticamente cuando hay errores. Revisa *reports/screenshots/* para verlos.

----

h2. Siguiente Paso

* Revisa [06 - Métricas y Resultados|06_METRICAS_RESULTADOS] para ver estadísticas del sistema
* Consulta el código fuente para entender mejor la implementación

----

{info:title=Para Desarrolladores}
Si necesitas modificar o extender el sistema, asegúrate de:
* Seguir el patrón Page Object Model
* Agregar screenshots en puntos clave
* Manejar errores de forma robusta
* Documentar cambios importantes
{info}

