# 🎯 Guía de Presentación Técnica - Sistema de Automatización QA iM-PROVE

## 📋 Índice

1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Evolución del Sistema](#evolución-del-sistema)
3. [Guía de Código para Demostración](#guía-de-código-para-demostración)
4. [Explicación del Reporte HTML](#explicación-del-reporte-html)
5. [Estructura de Evidencias](#estructura-de-evidencias)
6. [Puntos Clave para la Presentación](#puntos-clave-para-la-presentación)

---

## 📊 Resumen Ejecutivo

### ¿Qué es este sistema?

Un **sistema de automatización de pruebas QA** que valida la funcionalidad de la plataforma iM-PROVE de forma exhaustiva, navegando automáticamente por todos los calendarios activos y todos los módulos disponibles para cada usuario, generando evidencias visuales organizadas y un reporte HTML profesional con branding corporativo.

### Capacidades Principales

✅ **Autenticación Automática**: Login con detección inteligente de CAPTCHA  
✅ **Navegación Multicalendario**: Itera automáticamente por todos los periodos activos  
✅ **Detección Dinámica de Módulos**: Identifica y valida todos los módulos disponibles  
✅ **Evidencias Organizadas**: Screenshots jerárquicos por usuario/calendario/módulo  
✅ **Reporte HTML Premium**: Con branding iM-PROVE y visualización interactiva  

---

## 🚀 Evolución del Sistema

### Fase 1: Pruebas Simples (Inicial)

**Características:**
- Login básico para un usuario
- Navegación manual a 3 módulos fijos
- Screenshots en carpeta plana
- Reporte HTML básico

**Limitaciones:**
- Solo validaba un calendario
- Módulos hardcodeados
- No escalable para múltiples usuarios

### Fase 2: Auditoría Multicalendario (Actual)

**Mejoras Implementadas:**

#### 1. **Detección Dinámica de Calendarios**
- El sistema identifica automáticamente todos los calendarios activos para cada usuario
- No requiere configuración manual
- Se adapta a cambios en la plataforma

**Archivo clave:** `utils/calendar_helper.py`
- Función `get_available_calendars()`: Escanea el dropdown y extrae todos los periodos
- Función `select_calendar()`: Selecciona un calendario con múltiples estrategias de fallback
- Función `validate_calendar_change()`: Verifica que el cambio se aplicó correctamente

#### 2. **Detección Dinámica de Módulos**
- Identifica automáticamente todos los módulos disponibles en el menú lateral
- Combina módulos conocidos con detección dinámica
- Se adapta a nuevos módulos sin modificar código

**Archivo clave:** `utils/module_detector.py`
- Función `get_available_modules()`: Escanea el sidebar y detecta módulos visibles
- Mapea módulos a métodos de navegación en `ReportsPage`

#### 3. **Organización Jerárquica de Evidencias**
- Estructura: `[usuario]/[calendario]/[módulo].png`
- Facilita auditoría y análisis posterior
- Permite comparar resultados entre periodos

**Ejemplo de estructura:**
```
reports/ejecuciones/prueba#1/screenshots/
├── cristian/
│   ├── 2025_calendario_A/
│   │   ├── resultados_pruebas.png
│   │   ├── progreso_contenidos.png
│   │   └── rejilla_evaluacion.png
│   └── 2025_Calendario_B/
│       └── ...
├── rector_torres/
│   └── ...
└── coordinador_torres/
    └── ...
```

#### 4. **Esperas Inteligentes y Robustez**
- Esperas flexibles después de login (networkidle → load → domcontentloaded)
- Detección de Power BI iframes antes de capturar screenshots
- Manejo robusto de errores con screenshots de fallo
- Múltiples estrategias de navegación con fallback

**Archivo clave:** `tests/test_multicalendario_modulos.py`
- Método `_esperar_actualizacion_calendario()`: Espera inteligente después de cambiar calendario
- Método `_esperar_carga_modulo_inteligente()`: Detecta carga completa de módulos, incluyendo Power BI

#### 5. **Reporte HTML con Branding Corporativo**
- Logo iM-PROVE integrado (base64)
- Colores corporativos (Magenta, Negro, Blanco, Gris)
- Tablas con bordes redondeados y sombras
- Modal para expandir screenshots al hacer clic
- Título y subtítulo visibles con contraste adecuado

**Archivo clave:** `conftest.py`
- Hook `pytest_html_results_table_html()`: Inyecta CSS y JavaScript personalizado
- Logo embebido en base64 para portabilidad

---

## 💻 Guía de Código para Demostración

### Puntos Clave a Mostrar en la Reunión

#### 1. **Manejo Inteligente de CAPTCHA** (5 minutos)

**Archivo:** `pages/login_page.py`

**Líneas a mostrar:** 77-150

**Qué destacar:**
- Detección automática de CAPTCHA sin bloquear el flujo
- Múltiples selectores para diferentes tipos de CAPTCHA
- Intento automático de resolución
- Continuación del login aunque el CAPTCHA esté presente

**Código clave:**
```python
def is_captcha_present(self) -> bool:
    """Detecta si hay un CAPTCHA presente en la página"""
    for selector in self.CAPTCHA_SELECTORS:
        try:
            if self.page.locator(selector).first.is_visible(timeout=2000):
                return True
        except Exception:
            continue
    return False
```

**Mensaje para líderes:**
> "El sistema detecta automáticamente cuando aparece un CAPTCHA y maneja la situación de forma inteligente, sin bloquear la ejecución. Esto es crucial para entornos de producción donde el CAPTCHA puede aparecer intermitentemente."

---

#### 2. **Bucle de Navegación Multicalendario** (7 minutos)

**Archivo:** `tests/test_multicalendario_modulos.py`

**Líneas a mostrar:** 240-320

**Qué destacar:**
- Iteración automática sobre todos los calendarios detectados
- Configuración dinámica de subdirectorios para screenshots
- Detección de módulos por cada calendario
- Manejo de errores que permite continuar con el siguiente calendario

**Código clave:**
```python
for calendar_info in calendars:
    calendar_label = calendar_info["label"]
    calendar_sanitized = calendar_info["sanitized"]
    
    # Seleccionar calendario
    reports_page.select_calendar(calendar_label)
    
    # Configurar subdirectorio: usuario/calendario
    reports_page.set_screenshot_dir(screenshots_user_dir)
    reports_page.set_screenshot_subdirs([calendar_sanitized])
    
    # Detectar módulos disponibles dinámicamente
    modulos_disponibles = get_available_modules(page)
    
    # Navegar por cada módulo
    for modulo_name, metodo, sanitized in modulos_a_verificar:
        # ... navegación y captura
```

**Mensaje para líderes:**
> "El sistema no requiere configuración manual de calendarios. Detecta automáticamente todos los periodos activos y valida cada uno de ellos. Esto significa que cuando se agregue un nuevo calendario en la plataforma, el sistema lo detectará y lo validará automáticamente."

---

#### 3. **Detección Dinámica de Módulos** (5 minutos)

**Archivo:** `utils/module_detector.py`

**Líneas a mostrar:** 9-170

**Qué destacar:**
- Escaneo del sidebar para detectar módulos visibles
- Mapeo automático a métodos de navegación
- Detección de módulos nuevos sin modificar código
- Combinación de módulos conocidos con detección dinámica

**Código clave:**
```python
def get_available_modules(page: Page) -> List[Dict[str, str]]:
    """Obtiene todos los módulos disponibles en el menú lateral"""
    # Buscar menú
    menu_container = find_menu_container(page)
    
    # Verificar módulos conocidos
    for module_info in known_modules:
        if is_module_visible(page, module_info["selectors"]):
            modules.append({
                "name": module_info["name"],
                "method": module_info["method"],
                "sanitized": module_info["sanitized"]
            })
    
    # Detección dinámica de módulos adicionales
    # ...
```

**Mensaje para líderes:**
> "El sistema es autodocumentado. No necesitamos actualizar el código cuando se agregan nuevos módulos a la plataforma. El sistema los detecta automáticamente y los valida."

---

#### 4. **Esperas Inteligentes para Power BI** (4 minutos)

**Archivo:** `tests/test_multicalendario_modulos.py`

**Líneas a mostrar:** 195-230

**Qué destacar:**
- Detección específica de iframes de Power BI
- Espera hasta que el iframe esté completamente cargado
- Fallback a esperas genéricas si Power BI no está presente
- Prevención de screenshots vacíos o parciales

**Código clave:**
```python
def _esperar_carga_modulo_inteligente(self, page: Page, modulo_name: str):
    """Espera inteligente para carga completa de módulos"""
    # Esperar carga básica
    page.wait_for_load_state("networkidle", timeout=15000)
    
    # Detectar si hay Power BI iframes
    powerbi_iframes = page.locator("iframe[src*='powerbi'], iframe[src*='app.powerbi']").all()
    
    if powerbi_iframes:
        print(f"      → Detectados {len(powerbi_iframes)} iframes de Power BI, esperando carga...")
        for iframe in powerbi_iframes:
            try:
                iframe.wait_for_element_state("visible", timeout=10000)
                # Esperar a que el contenido del iframe cargue
                page.wait_for_timeout(5000)
            except Exception:
                pass
```

**Mensaje para líderes:**
> "El sistema detecta específicamente cuando un módulo contiene dashboards de Power BI y espera a que se carguen completamente antes de capturar la evidencia. Esto garantiza que los screenshots muestren información real y no pantallas en blanco."

---

#### 5. **Organización Jerárquica de Evidencias** (3 minutos)

**Archivo:** `pages/base_page.py`

**Líneas a mostrar:** Métodos `set_screenshot_dir()` y `set_screenshot_subdirs()`

**Qué destacar:**
- Configuración dinámica de rutas de screenshots
- Soporte para subdirectorios anidados
- Sanitización automática de nombres para compatibilidad con sistemas de archivos

**Código clave:**
```python
def set_screenshot_subdirs(self, subdirs: List[str]):
    """Configura subdirectorios para screenshots (ej: ['calendario', 'modulo'])"""
    self.screenshot_subdirs = subdirs

def take_screenshot(self, filename: str, full_page: bool = False):
    """Toma screenshot con estructura jerárquica"""
    # Construir ruta completa: base_dir/subdir1/subdir2/filename
    path = os.path.join(self.screenshot_dir, *self.screenshot_subdirs, filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    self.page.screenshot(path=path, full_page=full_page)
```

**Mensaje para líderes:**
> "Cada screenshot está organizado jerárquicamente: usuario → calendario → módulo. Esto facilita enormemente la auditoría y el análisis posterior. Podemos ver rápidamente qué módulos funcionan en qué calendarios para cada usuario."

---

## 🎨 Explicación del Reporte HTML

### Ubicación

**Ruta:** `reports/ejecuciones/prueba#1/report_multicalendario.html`

### Características Visuales

#### 1. **Header con Branding iM-PROVE**

- **Logo:** Logo corporativo embebido en base64 (visible en la parte superior)
- **Título:** "Reporte de Pruebas Automatizadas" (visible con contraste adecuado)
- **Subtítulo:** Incluye timestamp y nombre de ejecución
- **Colores:** Fondo negro con texto blanco, acentos en magenta

**Cómo resaltarlo:**
> "El reporte mantiene la identidad visual de iM-PROVE. El logo está embebido directamente en el HTML, por lo que el reporte es completamente portátil y puede compartirse sin dependencias externas."

#### 2. **Tabla de Resultados Mejorada**

- **Bordes redondeados:** Tablas con esquinas suaves
- **Sombras suaves:** Efecto de profundidad
- **Colores de estado:**
  - Verde vibrante para éxito
  - Rojo para fallos
  - Naranja para advertencias
- **Hover effects:** Resaltado al pasar el mouse

**Cómo resaltarlo:**
> "La tabla de resultados no solo muestra el estado de las pruebas, sino que lo hace de forma visualmente atractiva y profesional. Los colores corporativos refuerzan la identidad de marca."

#### 3. **Modal para Expandir Screenshots**

- **Click en screenshot:** Abre un modal a pantalla completa
- **Navegación:** Botones para cerrar y navegar entre imágenes
- **Zoom:** Permite ver detalles finos de las capturas

**Cómo resaltarlo:**
> "Cada screenshot es clickeable y se expande en un modal. Esto es crucial para revisar detalles en dashboards de Power BI o identificar problemas visuales específicos."

#### 4. **Organización por Usuario y Calendario**

- **Filtros:** Permite filtrar por usuario, calendario o módulo
- **Resumen:** Muestra estadísticas agregadas
- **Enlaces:** Links directos a screenshots organizados

**Cómo resaltarlo:**
> "El reporte refleja la estructura jerárquica de las evidencias. Podemos filtrar por usuario para ver todos sus calendarios, o por calendario para ver todos los usuarios que lo validaron."

---

## 📁 Estructura de Evidencias

### Organización Física

```
reports/ejecuciones/prueba#1/
├── report_multicalendario.html          # Reporte principal
└── screenshots/
    ├── cristian/                        # Usuario: Profesor
    │   ├── debug_pagina_reportes.png   # Screenshot de debug
    │   ├── pagina_login_*.png          # Evidencias de login
    │   ├── captcha_detectado_*.png     # Evidencias de CAPTCHA
    │   ├── 2025_calendario_A/          # Calendario específico
    │   │   ├── resultados_pruebas.png
    │   │   ├── progreso_contenidos.png
    │   │   └── rejilla_evaluacion.png
    │   └── 2025_Calendario_B/          # Otro calendario
    │       └── ...
    ├── rector_torres/                  # Usuario: Rector
    │   └── [misma estructura]
    └── coordinador_torres/             # Usuario: Coordinador
        └── [misma estructura]
```

### Interpretación

**Nivel 1 - Usuario:**
- Cada carpeta representa un perfil de usuario validado
- Contiene todas las evidencias de ese usuario

**Nivel 2 - Calendario:**
- Cada subcarpeta representa un periodo académico
- Contiene screenshots de todos los módulos para ese calendario

**Nivel 3 - Módulo:**
- Cada archivo PNG representa un módulo validado
- Nombre descriptivo del módulo (ej: `resultados_pruebas.png`)

### Beneficios de esta Estructura

1. **Auditoría Rápida:** Encontrar evidencias específicas en segundos
2. **Comparación Fácil:** Comparar el mismo módulo entre diferentes calendarios
3. **Análisis de Cobertura:** Ver qué módulos se validaron para cada usuario
4. **Portabilidad:** La carpeta `prueba#1` es un paquete completo de auditoría

**Cómo resaltarlo:**
> "Esta estructura convierte cada ejecución en un 'paquete de auditoría' completo. Podemos compartir la carpeta `prueba#1` con stakeholders y ellos pueden navegar fácilmente por todas las evidencias sin necesidad de herramientas especiales."

---

## 🎯 Puntos Clave para la Presentación

### 1. **Apertura (2 minutos)**

> "Hoy les presento un sistema de automatización de QA que ha evolucionado de pruebas simples a una auditoría exhaustiva y autónoma. El sistema valida automáticamente todos los calendarios activos y todos los módulos disponibles para cada usuario, generando evidencias organizadas y un reporte HTML profesional."

### 2. **Demostración del Código (20 minutos)**

**Orden sugerido:**
1. Manejo de CAPTCHA (5 min)
2. Bucle multicalendario (7 min)
3. Detección dinámica de módulos (5 min)
4. Esperas inteligentes (3 min)

### 3. **Demostración del Reporte HTML (5 minutos)**

1. Abrir `report_multicalendario.html` en navegador
2. Mostrar header con logo y branding
3. Mostrar tabla de resultados con colores
4. Hacer click en un screenshot para mostrar el modal
5. Navegar por la estructura de carpetas en el explorador de archivos

### 4. **Estructura de Evidencias (3 minutos)**

1. Mostrar estructura de carpetas `prueba#1`
2. Explicar jerarquía: usuario → calendario → módulo
3. Mostrar ejemplo de screenshot de Power BI cargado correctamente

### 5. **Cierre (2 minutos)**

> "Este sistema no solo automatiza las pruebas, sino que las organiza de forma que facilitan la auditoría y el análisis. Cada ejecución genera un 'paquete de auditoría' completo que puede compartirse con stakeholders. El sistema es autodocumentado y se adapta automáticamente a cambios en la plataforma, reduciendo el mantenimiento y aumentando la confiabilidad."

---

## 📝 Notas Adicionales

### Preguntas Frecuentes Anticipadas

**P: ¿Qué pasa si se agrega un nuevo módulo a la plataforma?**  
R: El sistema lo detecta automáticamente en la próxima ejecución. No requiere modificar código.

**P: ¿Cómo maneja el sistema los cambios en la UI?**  
R: Usa múltiples selectores y estrategias de fallback. Si un selector falla, intenta alternativas automáticamente.

**P: ¿Puede ejecutarse en CI/CD?**  
R: Sí, está diseñado para ejecutarse en headless mode y puede integrarse con Bitbucket Pipelines o Jenkins.

**P: ¿Cuánto tiempo toma una ejecución completa?**  
R: Aproximadamente 20-30 minutos para 3 usuarios con múltiples calendarios y módulos.

**P: ¿Qué pasa si falla un módulo?**  
R: El sistema captura un screenshot de error con prefijo `FAIL_` y continúa con el siguiente módulo. No detiene toda la ejecución.

---

## ✅ Checklist Pre-Presentación

- [ ] Verificar que `report_multicalendario.html` se abre correctamente
- [ ] Confirmar que el logo es visible
- [ ] Verificar que los screenshots se expanden en modal
- [ ] Revisar que la estructura `prueba#1` está completa
- [ ] Preparar ejemplos de código específicos para mostrar
- [ ] Tener abiertos los archivos clave en el IDE
- [ ] Preparar respuestas para preguntas frecuentes

---

**Última actualización:** 2025-01-06  
**Versión del sistema:** Multicalendario v2.0  
**Autor:** Equipo de QA Automation iM-PROVE

