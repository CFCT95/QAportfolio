h1. Inicio Rápido - Automatización de Pruebas QA

{panel:title=Objetivo de esta página}
Esta página te guiará paso a paso para comenzar a usar el sistema de automatización de pruebas en el ambiente QA de Platform.
{panel}

----

h2. ¿Qué necesitas antes de empezar?

h3. Prerrequisitos

Antes de ejecutar las pruebas, asegúrate de tener instalado:

* *Python 3.9 o superior* - Lenguaje de programación utilizado
* *Navegador Firefox* - Navegador que utiliza el sistema para las pruebas
* *Acceso a internet* - Para acceder al ambiente QA
* *Acceso al repositorio* - Para obtener el código del proyecto

h3. Ambiente QA

El sistema está configurado para trabajar con el ambiente QA de Platform:
* *URL:* http://qa-platform.edu21-improve.com
* *Estado:* Funcional y disponible

----

h2. Instalación Paso a Paso

h3. Paso 1: Obtener el código

Clona el repositorio desde Bitbucket:

{code:bash}
git clone <repositorio-bitbucket>
cd improve-automation
{code}

h3. Paso 2: Crear el entorno virtual

Crea un entorno virtual de Python para aislar las dependencias:

{code:bash}
python3 -m venv venv
{code}

h3. Paso 3: Activar el entorno virtual

Activa el entorno virtual que acabas de crear:

{code:bash}
# En macOS/Linux:
source venv/bin/activate

# En Windows:
venv\Scripts\activate
{code}

Después de activar, deberías ver (venv) al inicio de tu línea de comandos.

h3. Paso 4: Instalar las dependencias

Instala todas las librerías necesarias para el proyecto:

{code:bash}
pip install -r requirements.txt
{code}

Esto instalará:
* Playwright (para automatizar el navegador)
* pytest (para ejecutar las pruebas)
* Otras dependencias necesarias

h3. Paso 5: Instalar los navegadores

Playwright necesita descargar los navegadores que utilizará:

{code:bash}
playwright install firefox
{code}

Este paso puede tardar unos minutos la primera vez.

----

h2. Ejecutar las Pruebas

Una vez completada la instalación, ejecutar las pruebas es muy simple:

{code:bash}
./ejecutar_qa.sh
{code}

Este comando:
* Activa automáticamente el entorno virtual
* Configura las variables de ambiente necesarias
* Ejecuta todas las pruebas de QA
* Genera un reporte HTML con los resultados

h3. ¿Cuánto tiempo toma?

* *Primera ejecución:* Puede tardar 5-10 minutos (descarga de navegadores si es necesario)
* *Ejecuciones posteriores:* 7-10 minutos aproximadamente

h3. ¿Dónde ver los resultados?

Después de ejecutar las pruebas, encontrarás:

* *Reporte HTML:* reports/report_qa.html
* *Screenshots:* reports/screenshots/
* El reporte se abrirá automáticamente en tu navegador

----

h2. Verificación de la Instalación

Para verificar que todo está instalado correctamente, ejecuta:

{code:bash}
python --version  # Debe mostrar Python 3.9 o superior
pytest --version  # Debe mostrar la versión de pytest
playwright --version  # Debe mostrar la versión de playwright
{code}

----

h2. Problemas Comunes

h3. Error: "command not found: python3"

* *Solución:* En algunos sistemas, Python se llama "python" en lugar de "python3". Intenta usar "python" en su lugar.

h3. Error: "No module named 'playwright'"

* *Solución:* Asegúrate de haber activado el entorno virtual y haber ejecutado "pip install -r requirements.txt"

h3. Error: "playwright install firefox" falla

* *Solución:* Verifica tu conexión a internet. El comando necesita descargar archivos grandes.

h3. El script ejecutar_qa.sh no tiene permisos

* *Solución:* Ejecuta "chmod +x ejecutar_qa.sh" para dar permisos de ejecución.

----

h2. Siguiente Paso

Una vez que hayas completado la instalación y ejecutado las pruebas exitosamente:

* Revisa [02 - Usuarios y Configuración|02_USUARIOS_CONFIGURACION] para entender qué usuarios están disponibles
* Consulta [04 - Pruebas y Reportes|04_PRUEBAS_REPORTES] para entender cómo interpretar los resultados

----

{tip:title=Consejo}
Si tienes problemas durante la instalación, revisa la sección "Problemas Comunes" arriba o contacta al equipo de automatización.
{tip}

