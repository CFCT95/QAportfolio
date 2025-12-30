h1. Funcionalidades Automatizadas - QA Platform

{panel:title=Objetivo de esta página}
Esta página describe en detalle todas las funcionalidades que el sistema de automatización puede realizar en Platform QA.
{panel}

----

h2. ¿Qué puede hacer el sistema?

El sistema de automatización puede realizar las siguientes tareas de forma automática:

* Iniciar sesión con diferentes usuarios
* Navegar por los módulos de la plataforma
* Verificar que los módulos cargan correctamente
* Capturar screenshots en cada paso
* Detectar y manejar CAPTCHA
* Generar reportes con los resultados

----

h2. Login y Autenticación

h3. Funcionalidades Implementadas

El sistema puede realizar login automático con las siguientes características:

* *Múltiples usuarios:* Puede iniciar sesión con cualquiera de los 5 usuarios configurados
* *Detección de CAPTCHA:* Detecta automáticamente si aparece un CAPTCHA en la página de login
* *Manejo inteligente:* En modo headless (sin interfaz gráfica), el sistema puede continuar aunque haya CAPTCHA
* *Validación de credenciales:* Verifica que las credenciales sean correctas
* *Screenshots automáticos:* Captura imágenes en cada etapa del proceso de login

h3. Screenshots Capturados Durante el Login

El sistema toma screenshots en los siguientes momentos:

# *Página de login inicial* - Antes de ingresar credenciales
# *Formulario con credenciales* - Después de ingresar usuario y contraseña
# *Detección de CAPTCHA* - Si aparece un CAPTCHA
# *Después del login exitoso* - Una vez dentro de la aplicación
# *Errores de login* - Si algo sale mal

h3. Archivos Relacionados

* *pages/login_page.py* - Contiene toda la lógica de login
* *tests/test_qa_verificacion.py* - Pruebas que verifican el login

----

h2. Módulos de Platform (Reportes)

El sistema puede navegar y verificar los diferentes módulos de reportes disponibles en Platform.

h3. Módulos Verificados y Funcionales

Estos módulos han sido probados y confirmados que funcionan correctamente:

h4. 1. Resultados de Pruebas

* *Navegación:* El sistema puede navegar automáticamente a este módulo
* *Verificación:* Confirma que el módulo carga completamente
* *Screenshots:* Captura imágenes dentro del módulo
* *Validación:* Verifica que hay contenido (tablas, filtros) visible

h4. 2. Progreso en Contenidos

* *Navegación:* Acceso automático al módulo
* *Verificación:* Confirma carga completa del contenido
* *Screenshots:* Evidencias visuales del módulo funcionando
* *Validación:* Verifica que el contenido se muestra correctamente

h4. 3. Rejilla de Evaluación

* *Navegación:* Acceso automático al módulo
* *Verificación:* Confirma carga completa, incluyendo componentes de Power BI
* *Screenshots:* Captura el módulo con todo su contenido dinámico
* *Validación:* Verifica que el contenido dinámico se carga correctamente

h3. Módulos Pendientes

Los siguientes módulos están identificados pero requieren selectores adicionales para completar la automatización:

* Contenido de Refuerzo
* Microcontenidos
* Masterclass
* Quizzes

{note}Una vez proporcionados los selectores necesarios, estos módulos se integrarán automáticamente al sistema.{note}

h3. Screenshots Generados

Para cada módulo, el sistema genera screenshots con nombres descriptivos:

* *modulo_test_results_dentro.png* - Dentro de Resultados de pruebas
* *modulo_content_progress_dentro.png* - Dentro de Progreso en contenidos
* *modulo_evaluation_grid_dentro.png* - Dentro de Rejilla de evaluación
* *qa_02_modulo_[nombre]_dentro.png* - Screenshots específicos de las pruebas QA

h3. Archivos Relacionados

* *pages/reports_page.py* - Contiene la lógica para navegar los módulos
* *tests/test_qa_verificacion.py* - Pruebas de verificación
* *tests/test_platform_modulos_completo.py* - Pruebas completas de todos los módulos

----

h2. Detección y Manejo de CAPTCHA

h3. ¿Qué es CAPTCHA?

CAPTCHA es un sistema de verificación que a veces aparece en la página de login para confirmar que es un humano quien está intentando acceder.

h3. ¿Cómo lo maneja el sistema?

* *Detección automática:* El sistema detecta si aparece un CAPTCHA
* *Manejo inteligente:* En modo headless, puede continuar aunque haya CAPTCHA
* *Screenshots:* Captura imágenes cuando detecta CAPTCHA para análisis
* *No bloquea:* El sistema no se detiene completamente si aparece CAPTCHA

{info:title=Para desarrolladores}
El sistema intenta resolver el CAPTCHA automáticamente, pero si no puede, continúa con el proceso de login de todas formas, ya que en muchos casos el CAPTCHA no bloquea realmente el acceso.
{info}

----

h2. Captura de Screenshots

h3. ¿Cuándo se toman screenshots?

El sistema captura screenshots automáticamente en:

* Cada etapa del proceso de login
* Al navegar a cada módulo
* Cuando se detecta un error
* Después de cargar contenido importante
* Al finalizar cada prueba

h3. ¿Dónde se guardan?

Todos los screenshots se guardan en: *reports/screenshots/*

h3. Nombres de Archivos

Los screenshots tienen nombres descriptivos que indican:
* Qué prueba los generó
* En qué momento se tomaron
* Qué usuario estaba activo
* Si hubo algún error

----

h2. Validación de Contenido

h3. ¿Qué valida el sistema?

El sistema verifica que:

* Los módulos cargan completamente
* Hay contenido visible (tablas, gráficos, etc.)
* El contenido tiene un tamaño mínimo (más de 5,000 caracteres)
* Los elementos interactivos están presentes (filtros, botones, etc.)

h3. ¿Por qué es importante?

Esta validación asegura que:
* Los módulos realmente funcionan, no solo cargan
* El contenido dinámico (como Power BI) se carga correctamente
* Los usuarios pueden interactuar con los módulos

----

h2. Siguiente Paso

* Revisa [04 - Pruebas y Reportes|04_PRUEBAS_REPORTES] para entender cómo se ejecutan estas funcionalidades
* Consulta [05 - Configuración Técnica|05_CONFIGURACION_TECNICA] si necesitas detalles técnicos

----

{tip:title=Para Stakeholders}
Estas funcionalidades aseguran que la plataforma funciona correctamente antes de cada release. Los screenshots proporcionan evidencia visual de que todo está funcionando como se espera.
{tip}

