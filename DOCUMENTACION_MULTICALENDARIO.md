# 📅 Documentación - Navegación Multicalendario y Organización Jerárquica

## 📋 Resumen

Se implementó un sistema completo de navegación multicalendario que permite:
- Obtener automáticamente todos los calendarios disponibles para cada usuario
- Iterar sobre cada calendario y navegar por todos los módulos
- Organizar screenshots jerárquicamente: `[usuario]/[calendario]/[modulo].png`
- Validar cambios de calendario antes de proceder

---

## 🏗️ Arquitectura Implementada

### **1. Helper de Calendarios (`utils/calendar_helper.py`)**

#### **Funciones Principales:**

- **`get_available_calendars(page)`**: Obtiene todos los calendarios disponibles del dropdown
  - Retorna lista de diccionarios con `value`, `label` y `sanitized` (nombre para carpeta)
  
- **`select_calendar(page, calendar_label)`**: Selecciona un calendario específico
  - Busca el dropdown con múltiples estrategias
  - Espera a que la página se actualice
  
- **`validate_calendar_change(page, expected_calendar)`**: Valida que el cambio se aplicó
  - Verifica el dropdown seleccionado
  - Verifica cambios en URL
  - Verifica actualización de contenido
  
- **`sanitize_calendar_name(calendar_name)`**: Sanitiza nombres para carpetas
  - Elimina caracteres especiales
  - Reemplaza espacios con guiones bajos
  - Limita longitud a 50 caracteres

### **2. Actualización de BasePage (`pages/base_page.py`)**

#### **Nuevos Métodos:**

- **`set_screenshot_subdirs(subdirs)`**: Establece subdirectorios jerárquicos
  - Permite estructura: `[usuario]/[calendario]/[modulo].png`
  - Sanitiza automáticamente nombres de carpetas

#### **Modificación de `take_screenshot()`:**

- Ahora soporta estructura jerárquica automáticamente
- Construye ruta completa: `base_dir/subdir1/subdir2/filename.png`
- Crea todas las carpetas necesarias automáticamente

### **3. Actualización de ReportsPage (`pages/reports_page.py`)**

#### **Nuevos Métodos:**

- **`get_all_calendars()`**: Obtiene todos los calendarios disponibles
  - Usa el helper `get_available_calendars()`
  - Retorna lista formateada para el test

#### **Mejora de `select_calendar()`:**

- Ahora acepta tanto claves de `CALENDARS` como texto completo
- Usa el helper `select_calendar()` y `validate_calendar_change()`
- Espera validación antes de continuar

### **4. Test Multicalendario (`tests/test_multicalendario_modulos.py`)**

#### **Flujo de Ejecución:**

1. **Login** del usuario
2. **Navegación a Reportes**
3. **Obtención de Calendarios** disponibles
4. **Iteración sobre Calendarios:**
   - Selección de calendario
   - Validación de cambio
   - Configuración de subdirectorio para screenshots
   - **Iteración sobre Módulos:**
     - Navegación al módulo
     - Validación de carga
     - Screenshot guardado en `usuario/calendario/modulo.png`
5. **Resumen Final** con estadísticas

---

## 📁 Estructura de Screenshots

### **Antes:**
```
reports/screenshots/
├── cristian/
│   ├── 00_despues_login.png
│   ├── 01_antes_modulos_usuario.png
│   ├── 02_resultados_pruebas.png
│   └── ...
```

### **Ahora (Jerárquica):**
```
reports/screenshots/
├── cristian/
│   ├── 2024_Calendario_B/
│   │   ├── resultados_pruebas.png
│   │   ├── progreso_contenidos.png
│   │   └── rejilla_evaluacion.png
│   ├── 2025_Calendario_A/
│   │   ├── resultados_pruebas.png
│   │   ├── progreso_contenidos.png
│   │   └── rejilla_evaluacion.png
│   └── 2025_Calendario_B/
│       ├── resultados_pruebas.png
│       ├── progreso_contenidos.png
│       └── rejilla_evaluacion.png
├── rector_torres/
│   └── [misma estructura]
└── coordinador_torres/
    └── [misma estructura]
```

---

## 🔍 Validación de Cambios de Calendario

El sistema valida cambios de calendario usando múltiples estrategias:

1. **Verificación del Dropdown:**
   - Verifica que el dropdown muestre el calendario seleccionado
   - Compara texto seleccionado con el esperado

2. **Verificación de URL:**
   - Si la URL contiene parámetros de calendario, verifica cambios

3. **Verificación de Contenido:**
   - Espera a que la red esté inactiva (indica carga de nuevo contenido)
   - Verifica que elementos del dashboard estén presentes

4. **Timeout Adaptativo:**
   - Timeout base de 10 segundos
   - Espera adicional de 2-3 segundos para cambios visuales

---

## 🚀 Uso

### **Ejecutar Pruebas Multicalendario:**

```bash
# Opción 1: Usando el script
./scripts/ejecutar_multicalendario.sh

# Opción 2: Directamente con pytest
source venv/bin/activate
export ENVIRONMENT=qa
export HEADLESS=True
pytest tests/test_multicalendario_modulos.py -v \
    --html=reports/report_multicalendario.html \
    --self-contained-html
```

### **Ejecutar para un Usuario Específico:**

```bash
pytest tests/test_multicalendario_modulos.py::TestMulticalendarioModulos::test_navegacion_multicalendario_modulos \
    -v -k "cristian" \
    --html=reports/report_multicalendario_cristian.html
```

---

## 📊 Ejemplo de Salida

```
📅 NAVEGACIÓN MULTICALENDARIO: cristian
================================================================================
   Usuario: cristian.profesor
   Ambiente: QA
   Carpeta screenshots: reports/screenshots/cristian
================================================================================

📋 FASE 1: LOGIN
--------------------------------------------------------------------------------
   → Navegando a Platform QA...
   → Realizando login para cristian.profesor...
   ✅ Login completado

📋 FASE 2: NAVEGACIÓN A REPORTES
--------------------------------------------------------------------------------
   → Navegando a sección de reportes...
   ✅ Reportes cargados

📋 FASE 3: OBTENER CALENDARIOS DISPONIBLES
--------------------------------------------------------------------------------
   ✅ Calendarios encontrados: 3
      • 2024 Calendario B (2024_Calendario_B)
      • 2025 Calendario A (2025_Calendario_A)
      • 2025 Calendario B (2025_Calendario_B)

📋 FASE 4: NAVEGACIÓN POR CALENDARIOS Y MÓDULOS
--------------------------------------------------------------------------------

   📅 Calendario: 2024 Calendario B
   ------------------------------------------------------------
      → Seleccionando calendario '2024 Calendario B'...
      ✅ Calendario seleccionado: 2024 Calendario B

      🔍 Módulo: Resultados de Pruebas
         → Navegando a Resultados de Pruebas...
         ✅ Resultados de Pruebas - Screenshot guardado
         📸 reports/screenshots/cristian/2024_Calendario_B/resultados_pruebas.png

      🔍 Módulo: Progreso en Contenidos
         → Navegando a Progreso en Contenidos...
         ✅ Progreso en Contenidos - Screenshot guardado
         📸 reports/screenshots/cristian/2024_Calendario_B/progreso_contenidos.png

      🔍 Módulo: Rejilla de Evaluación
         → Navegando a Rejilla de Evaluación...
         ✅ Rejilla de Evaluación - Screenshot guardado
         📸 reports/screenshots/cristian/2024_Calendario_B/rejilla_evaluacion.png

      📊 Resumen para 2024 Calendario B:
         ✅ Módulos exitosos: 3/3
         ❌ Módulos fallidos: 0

   📅 Calendario: 2025 Calendario A
   [continúa...]

================================================================================
📊 RESUMEN FINAL - cristian
================================================================================
   ✅ Calendarios exitosos: 3/3
      • 2024 Calendario B
      • 2025 Calendario A
      • 2025 Calendario B

   📸 Screenshots generados: 9
   📁 Ubicación: reports/screenshots/cristian/[calendario]/
================================================================================
```

---

## ✅ Características Implementadas

### **1. Detección Automática de Calendarios**
- ✅ Obtiene todos los calendarios disponibles dinámicamente
- ✅ No requiere configuración manual de calendarios
- ✅ Funciona con cualquier número de calendarios

### **2. Navegación Completa**
- ✅ Itera sobre todos los calendarios disponibles
- ✅ Para cada calendario, navega por todos los módulos
- ✅ Manejo robusto de errores con screenshots FAIL_

### **3. Organización Jerárquica**
- ✅ Estructura: `[usuario]/[calendario]/[modulo].png`
- ✅ Nombres sanitizados automáticamente
- ✅ Sin sobrescritura de screenshots entre calendarios

### **4. Validación Robusta**
- ✅ Valida cambios de calendario antes de continuar
- ✅ Múltiples estrategias de validación
- ✅ Timeouts adaptativos

### **5. Manejo de Errores**
- ✅ Screenshots de error con prefijo FAIL_
- ✅ Continuación aunque un módulo falle
- ✅ Resumen detallado de éxitos/fallos

---

## 🔧 Configuración

### **Variables de Entorno:**

```bash
export ENVIRONMENT=qa
export HEADLESS=True
export RELEASE_NAME=MULTICALENDARIO_$(date +%Y%m%d_%H%M%S)
```

### **Marcadores de Pytest:**

- `@pytest.mark.multicalendario` - Marca pruebas multicalendario
- `@pytest.mark.qa` - Marca pruebas de QA

---

## 📝 Notas Técnicas

### **Sanitización de Nombres:**

Los nombres de calendario se sanitizan automáticamente:
- `"2024 Calendario B"` → `"2024_Calendario_B"`
- `"2025 Calendario A"` → `"2025_Calendario_A"`
- Caracteres especiales eliminados
- Longitud limitada a 50 caracteres

### **Selectores de Calendario:**

El sistema usa múltiples selectores para encontrar el dropdown:
```python
selectors = [
    "select:has(option:has-text('Calendario'))",
    "select:has(option:has-text('2024'))",
    "select:has(option:has-text('2025'))",
    "[class*='calendar'] select",
    "[data-testid*='calendar'] select",
]
```

### **Timeouts:**

- **Selección de calendario:** 15 segundos
- **Validación:** 10 segundos
- **Carga de módulo:** 20 segundos
- **Espera entre acciones:** 2-3 segundos

---

## ✅ Ventajas de la Implementación

1. **Escalable:** Funciona con cualquier número de calendarios
2. **Robusto:** Múltiples estrategias de validación
3. **Organizado:** Estructura jerárquica clara
4. **Mantenible:** Código modular y bien documentado
5. **Completo:** Cubre todos los casos de uso requeridos

---

## 🚀 Próximos Pasos (Opcional)

1. **Paralelización:** Ejecutar pruebas de diferentes usuarios en paralelo
2. **Caché de Calendarios:** Guardar calendarios disponibles para evitar consultas repetidas
3. **Reporte Detallado:** Generar reporte HTML con estadísticas por calendario
4. **Validación de Datos:** Verificar que los datos mostrados corresponden al calendario seleccionado

---

**✨ Sistema de Navegación Multicalendario Implementado y Listo para Uso**

---

**Generado por:** Sistema de QA Automation  
**Fecha:** Enero 2025

