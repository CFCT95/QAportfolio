h1. Cómo Pegar la Documentación en Confluence

{panel:title=Importante}
Sigue estos pasos para que el contenido se renderice correctamente en Confluence.
{panel}

----

h2. Método 1: Usar el Editor de Código Fuente (Recomendado)

Este es el método más confiable para pegar contenido con formato de Confluence.

h3. Pasos:

# Abre la página en Confluence donde quieres pegar el contenido
# Haz clic en el menú de tres puntos (⋮) en la barra de herramientas
# Selecciona *"Insertar"* o busca *"Markup"* o *"Código fuente"*
# Si no aparece, presiona *Ctrl+Shift+D* (o *Cmd+Shift+D* en Mac) para abrir el editor de código fuente
# Copia TODO el contenido del archivo .md (desde la primera línea hasta la última)
# Pega el contenido en el editor de código fuente
# Haz clic en *"Aplicar"* o *"Guardar"* para ver el resultado renderizado

{tip:title=Atajo de Teclado}
En la mayoría de las versiones de Confluence, puedes presionar *Ctrl+Shift+D* (Windows/Linux) o *Cmd+Shift+D* (Mac) para alternar entre el editor visual y el editor de código fuente.
{tip}

----

h2. Método 2: Usar el Editor Visual (Alternativa)

Si prefieres usar el editor visual, necesitas convertir algunos elementos manualmente:

h3. Pasos:

# Abre la página en Confluence
# Pega el contenido en el editor visual
# Convierte manualmente:
** Los títulos: Busca líneas que empiecen con "h1.", "h2.", etc. y conviértelas a títulos usando el menú de formato
** Las tablas: Las tablas con || || || se convertirán automáticamente, pero verifica el formato
** Los bloques de código: Selecciona el código y usa el botón de código en la barra de herramientas
** Los paneles: Usa el menú de macros para insertar paneles {info}, {note}, etc.

{warning:title=Nota}
Este método requiere más trabajo manual y puede no funcionar perfectamente para todos los elementos.
{warning}

----

h2. Método 3: Importar desde Markdown (Si está disponible)

Algunas versiones de Confluence permiten importar directamente desde Markdown:

# Ve a *"Espacio"* → *"Configuración del espacio"*
# Busca *"Importar"* o *"Herramientas"*
# Si hay opción de importar Markdown, úsala
# Selecciona el archivo .md y sigue las instrucciones

----

h2. Verificación

Después de pegar, verifica que:

* Los títulos se ven como títulos (no como texto plano con "h2.")
* Las tablas se ven como tablas (no como texto con || ||)
* Los bloques de código tienen fondo gris y formato monospace
* Los paneles {info} y {note} se ven como cajas destacadas
* Los enlaces funcionan correctamente

----

h2. Solución de Problemas

h3. Si ves el código fuente literal (h2., {info}, etc.)

* *Problema:* Estás en el editor visual y el código no se está renderizando
* *Solución:* Usa el Método 1 (Editor de código fuente) con *Ctrl+Shift+D*

h3. Si los enlaces no funcionan

* *Problema:* Los enlaces como [texto|archivo] no se están convirtiendo
* *Solución:* En Confluence, los enlaces entre páginas deben crearse manualmente o las páginas deben existir primero. Crea las páginas primero y luego actualiza los enlaces.

h3. Si las tablas se ven mal

* *Problema:* Las tablas con || || || no se están convirtiendo
* *Solución:* Usa el editor de código fuente o crea las tablas manualmente usando el botón de tabla en la barra de herramientas

----

h2. Orden Recomendado para Crear las Páginas

Para que los enlaces funcionen correctamente, crea las páginas en este orden:

# *00_INDICE_PRINCIPAL* - Página principal
# *01_INICIO_RAPIDO* - Primera página de contenido
# *02_USUARIOS_CONFIGURACION* - Segunda página
# *03_FUNCIONALIDADES* - Tercera página
# *04_PRUEBAS_REPORTES* - Cuarta página
# *05_CONFIGURACION_TECNICA* - Quinta página
# *06_METRICAS_RESULTADOS* - Sexta página

Después de crear todas las páginas, actualiza los enlaces en el índice principal para que apunten a las páginas reales de Confluence.

----

{info:title=Consejo Final}
El Método 1 (Editor de código fuente) es el más rápido y confiable. Una vez que te acostumbres a usar *Ctrl+Shift+D*, podrás pegar todo el contenido de una vez y verlo renderizado inmediatamente.
{info}

