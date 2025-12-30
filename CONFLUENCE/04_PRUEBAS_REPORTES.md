h1. Pruebas y Reportes - QA Platform

{panel:title=Objetivo de esta página}
Esta página explica qué pruebas están disponibles, cómo interpretar los reportes generados y dónde encontrar las evidencias.
{panel}

----

h2. Pruebas Implementadas

El sistema incluye *3 pruebas principales* que verifican que QA Platform está totalmente funcional.

h3. Prueba 1: Login y Acceso Básico

*Nombre técnico:* test_qa_01_login_y_acceso_plataforma

*¿Qué verifica?*

Esta prueba confirma que:
* El login funciona correctamente en Platform QA
* Los usuarios pueden acceder a la aplicación después del login
* Se capturan screenshots de cada etapa del proceso
* El sistema maneja correctamente el CAPTCHA si aparece

*¿Para quién es útil?*

* *QA/Testing:* Para verificar que el login funciona
* *Desarrolladores:* Para confirmar que los cambios no rompieron el login
* *Stakeholders:* Para saber que los usuarios pueden acceder al sistema

h3. Prueba 2: Navegación por Módulos

*Nombre técnico:* test_qa_02_navegacion_modulos_platform

*¿Qué verifica?*

Esta prueba confirma que:
* Se puede navegar al módulo de reportes principal
* Cada módulo (Resultados, Progreso, Rejilla) carga correctamente
* El contenido completo se carga, incluyendo componentes de Power BI
* Se capturan screenshots dentro de cada módulo
* El contenido tiene el tamaño esperado (más de 50,000 caracteres por módulo)

*¿Para quién es útil?*

* *QA/Testing:* Para verificar que todos los módulos funcionan
* *Product Owners:* Para confirmar que las funcionalidades están disponibles
* *Desarrolladores:* Para detectar problemas de carga de contenido

h3. Prueba 3: Navegación por Backoffice

*Nombre técnico:* test_qa_03_navegacion_backoffice

*¿Qué verifica?*

Esta prueba verifica la navegación por las secciones de Backoffice.

{note}Esta prueba está disponible pero Backoffice QA no está incluido en esta entrega. Se incluirá en futuras versiones.{note}

----

h2. Ejecutar las Pruebas

h3. Comando Principal

Para ejecutar todas las pruebas de verificación QA:

{code:bash}
./ejecutar_qa.sh
{code}

Este comando:
* Activa automáticamente el entorno virtual
* Configura las variables de ambiente necesarias
* Ejecuta las 3 pruebas de verificación
* Genera un reporte HTML completo
* Abre el reporte automáticamente en el navegador

h3. Tiempo de Ejecución

* *Login y acceso básico:* Aproximadamente 2-3 minutos
* *Navegación por módulos:* Aproximadamente 5-7 minutos
* *Verificación completa (todas las pruebas):* Aproximadamente 7-10 minutos

----

h2. Reportes Generados

h3. Reporte HTML

Después de cada ejecución, se genera un reporte HTML auto-contenido.

* *Ubicación:* reports/report_qa.html
* *Formato:* HTML que se puede abrir en cualquier navegador
* *Contenido:*
** Resumen de todas las pruebas ejecutadas
** Screenshots embebidos en el reporte
** Logs detallados de cada paso
** Tiempo de ejecución de cada prueba
** Estadísticas de éxito/fallo

h3. ¿Cómo Interpretar el Reporte?

* *Verde (Passed):* La prueba se completó exitosamente
* *Rojo (Failed):* La prueba falló - revisa los logs para más detalles
* *Amarillo (Skipped):* La prueba se saltó (normalmente por configuración)

h3. Screenshots en el Reporte

Cada screenshot en el reporte muestra:
* Qué estaba pasando en ese momento
* Si hubo algún error visible
* El estado de la aplicación

----

h2. Screenshots y Evidencias

h3. Ubicación de Screenshots

Todos los screenshots se guardan en: *reports/screenshots/*

h3. Nombres de Archivos

Los screenshots tienen nombres que indican:

* *pagina_login_[usuario].png* - Página de login antes de ingresar credenciales
* *despues_login_dentro_app_[usuario].png* - Después de un login exitoso
* *modulo_[nombre]_dentro.png* - Dentro de cada módulo
* *qa_02_modulo_[nombre]_dentro.png* - Screenshots específicos de las pruebas QA
* *error_*.png* - Screenshots de errores para debugging

h3. ¿Para qué sirven los Screenshots?

* *Evidencia visual:* Muestran que las funcionalidades realmente funcionan
* *Debugging:* Ayudan a identificar problemas cuando algo falla
* *Documentación:* Sirven como registro de cómo se ve la aplicación
* *Reportes:* Se incluyen en los reportes HTML generados

----

h2. Tasa de Éxito

Basado en las ejecuciones realizadas, el sistema tiene las siguientes tasas de éxito:

|| Funcionalidad || Tasa de Éxito || Notas ||
| Login | 100% | Con manejo de CAPTCHA |
| Navegación a módulos | 100% | Todos los módulos verificados funcionan |
| Carga de contenido | 100% | Incluyendo contenido dinámico |
| Screenshots | 100% | Se capturan en cada etapa |

----

h2. Interpretación de Resultados

h3. Si todas las pruebas pasan

* *Significado:* El ambiente QA está funcionando correctamente
* *Acción:* Puedes proceder con confianza
* *Reporte:* Revisa los screenshots para confirmar visualmente

h3. Si alguna prueba falla

* *Significado:* Hay un problema que necesita atención
* *Acción:*
** Revisa los logs en el reporte HTML
** Revisa los screenshots de error
** Verifica si el problema es temporal (red, servidor, etc.)
** Contacta al equipo de desarrollo si el problema persiste

h3. Si hay warnings

* *Significado:* Algo no es ideal pero no bloquea el funcionamiento
* *Acción:* Revisa los warnings pero generalmente no requieren acción inmediata
* *Ejemplo:* CAPTCHA detectado pero el login continuó exitosamente

----

h2. Compartir Resultados

h3. Reporte HTML

El reporte HTML es auto-contenido, lo que significa:
* Puedes compartirlo con cualquier persona
* No necesita conexión a internet para ver los screenshots
* Se puede abrir en cualquier navegador

h3. Screenshots Individuales

Los screenshots individuales se pueden:
* Usar en presentaciones
* Incluir en documentación
* Enviar por correo para reportar problemas

----

h2. Siguiente Paso

* Revisa [05 - Configuración Técnica|05_CONFIGURACION_TECNICA] si necesitas detalles técnicos sobre cómo funcionan las pruebas
* Consulta [06 - Métricas y Resultados|06_METRICAS_RESULTADOS] para ver estadísticas y mejoras

----

{tip:title=Consejo}
Guarda los reportes HTML de cada ejecución para tener un historial de cómo ha funcionado el sistema a lo largo del tiempo.
{tip}

