h1. Usuarios y Configuración - QA Platform

{panel:title=Objetivo de esta página}
Esta página describe los usuarios configurados para las pruebas en QA Platform y cómo gestionarlos.
{panel}

----

h2. Usuarios Disponibles

El sistema está configurado con *5 usuarios* diferentes para realizar pruebas en Platform QA. Cada usuario representa un rol diferente en el sistema.

|| Rol || Usuario || Estado || Variable de Entorno ||
| Profesor | cristian.profesor | Verificado | QA_USER_CRISTIAN_PLATFORM |
| Gestor | gestor.qa | Configurado | QA_USER_GESTOR_PLATFORM |
| Rector | rector.qa | Configurado | QA_USER_RECTOR_PLATFORM |
| Rector Torres | cristian.torres.3 | Verificado | QA_USER_RECTOR_TORRES_PLATFORM |
| Coordinador Torres | cristian.torres.5 | Verificado | QA_USER_COORDINADOR_TORRES_PLATFORM |

h3. Descripción de Roles

* *Profesor:* Usuario principal para pruebas básicas de la plataforma
* *Gestor:* Usuario con permisos de gestión (pendiente configuración de contraseña)
* *Rector:* Usuario con permisos de rectoría (pendiente configuración de contraseña)
* *Rector Torres:* Usuario adicional de rectoría, verificado y funcionando
* *Coordinador Torres:* Usuario de coordinación, verificado y funcionando

----

h2. Configuración de Usuarios

h3. Ubicación de la Configuración

Los usuarios se configuran en el archivo: *config/settings.py*

h3. Estructura de Configuración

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

h2. Variables de Entorno

Para mayor seguridad, las contraseñas pueden configurarse mediante variables de entorno en lugar de escribirlas directamente en el código.

h3. Crear archivo .env

Crea un archivo llamado *.env* en la raíz del proyecto:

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
{code}

{warning:title=Importante}
El archivo .env contiene información sensible. *NO* debe subirse al repositorio. Ya está incluido en .gitignore.
{warning}

----

h2. Agregar Nuevos Usuarios

Si necesitas agregar un nuevo usuario para las pruebas:

h3. Paso 1: Agregar al diccionario

Edita *config/settings.py* y agrega el nuevo usuario al diccionario QA_USERS_PLATFORM:

{code:python}
QA_USERS_PLATFORM = {
    # ... usuarios existentes ...
    "nuevo_usuario": {
        "username": os.getenv("QA_USER_NUEVO_PLATFORM", "usuario.nuevo"),
        "password": os.getenv("QA_PASS_NUEVO_PLATFORM", "password_nuevo")
    }
}
{code}

h3. Paso 2: Agregar variable de entorno (opcional)

Si quieres usar variables de entorno, agrégalas al archivo .env:

{code:env}
QA_USER_NUEVO_PLATFORM=usuario.nuevo
QA_PASS_NUEVO_PLATFORM=password_nuevo
{code}

h3. Paso 3: Verificar

Ejecuta las pruebas para verificar que el nuevo usuario funciona correctamente.

----

h2. Usuarios Verificados vs Configurados

* *Verificado:* El usuario ha sido probado y confirmado que funciona correctamente
* *Configurado:* El usuario está en el sistema pero aún no se ha verificado completamente

Para verificar un usuario, se ejecutan pruebas que confirman:
* Login exitoso
* Acceso a la plataforma
* Navegación a módulos principales

----

h2. Seguridad

h3. Buenas Prácticas

* Usa variables de entorno para contraseñas en lugar de hardcodearlas
* No compartas el archivo .env
* No subas credenciales al repositorio
* Rota las contraseñas periódicamente si es necesario

h3. Gestión de Credenciales

Las contraseñas se gestionan de forma segura:
* Se pueden configurar mediante variables de entorno
* No se muestran en los logs
* Se almacenan de forma segura en el sistema

----

h2. Siguiente Paso

* Revisa [03 - Funcionalidades Automatizadas|03_FUNCIONALIDADES] para entender qué puede hacer cada usuario
* Consulta [04 - Pruebas y Reportes|04_PRUEBAS_REPORTES] para ver cómo se utilizan estos usuarios en las pruebas

----

{info:title=Nota}
Si necesitas agregar un nuevo usuario o modificar la configuración existente, contacta al equipo de automatización para asegurar que se haga correctamente.
{info}

