# 🚀 Guía Rápida de Ejecución

## ⚡ Comando Único (Todo en Uno)

```bash
./ejecutar_todas_las_pruebas.sh "Nombre del Release" [ambiente]
```

**Ejemplos:**
```bash
# Producción (por defecto)
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025"

# QA
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025" qa

# Producción explícito
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025" pro
```

Este comando:
- ✅ Activa el entorno virtual automáticamente
- ✅ Ejecuta TODAS las pruebas del ambiente especificado
- ✅ Genera UN reporte consolidado con logo de iM-PROVE
- ✅ Organiza screenshots con formato `IMPR_Release_TestName`
- ✅ **Muestra dashboard visual con estadísticas al finalizar**
- ✅ **Abre automáticamente el reporte HTML en el navegador**
- ✅ Muestra tiempo de ejecución
- ✅ Crea carpeta organizada: `IMPR_Release_Timestamp/`

---

## 📋 Configuración Inicial (Solo Primera Vez)

```bash
# 1. Crear entorno virtual
python3 -m venv venv

# 2. Activar entorno virtual
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
playwright install firefox
```

---

## 🎯 Opciones de Ejecución

### ⚡ Opción 1: Pruebas Rápidas (2-4 minutos) - **RECOMENDADO PARA DEMO**
```bash
./ejecutar_quick.sh [pro|qa]
```
**Resultado**: Pruebas esenciales (smoke + critical), dashboard visual, abre reporte automáticamente
- ✅ Solo pruebas críticas
- ✅ 1 usuario por sistema
- ✅ Dashboard visual al finalizar
- ✅ Abre reporte automáticamente

### 🎯 Opción 2: Demo Completa (3-5 minutos)
```bash
./ejecutar_demo.sh
```
**Resultado**: Pruebas de demostración completas, dashboard visual, abre reporte automáticamente
- ✅ Accesibilidad + Login + Navegación
- ✅ Validación de status codes HTTP
- ✅ Dashboard visual al finalizar

### 📊 Opción 3: Reporte Consolidado Completo (15-25 minutos)
```bash
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025" [pro|qa]
```
**Resultado**: 1 reporte HTML con TODAS las pruebas
- ✅ Suite completa (68 pruebas)
- ✅ Dashboard visual al finalizar
- ✅ Abre reporte automáticamente

---

## 📊 Ver Resultados

El script **abre automáticamente** el reporte HTML al finalizar. Si necesitas abrirlo manualmente:

```bash
# Abrir el reporte consolidado
open IMPR_*/IMPR_*_Reporte_Completo.html

# O abrir todos los reportes
open IMPR_*/*.html

# Abrir carpeta completa de evidencias
open IMPR_*/
```

### Dashboard Visual

Al finalizar, el script muestra un **dashboard visual** con:
- 📊 Estadísticas de pruebas (Passed, Failed, Error, Skipped)
- 📈 Barras de progreso visuales con porcentajes
- 📁 Lista de archivos generados con tamaños
- 📸 Cantidad de screenshots capturados
- 💡 Información importante sobre errores
- 🚀 Comandos útiles para ver los reportes

---

## 🧹 Limpieza

```bash
# Eliminar evidencias antiguas
rm -rf IMPR_* evidencias_produccion_*

# Limpiar cache
rm -rf .pytest_cache
```

---

## ⏱️ Tiempo de Ejecución

Las pruebas pueden tardar **15-25 minutos** porque:
- ✅ Se ejecutan **68 pruebas** en total
- ✅ Cada prueba navega por la aplicación real (producción)
- ✅ Se esperan cargas de página y elementos
- ✅ Se toman screenshots en caso de fallos
- ✅ Se generan reportes HTML detallados

**Nota**: Este tiempo es normal para pruebas end-to-end en producción.

---

## 📝 Estructura de Archivos Generados

```
IMPR_Release_Timestamp/
├── IMPR_Release_Reporte_Completo.html  (Reporte consolidado)
├── IMPR_Release_Resumen.txt           (Resumen en texto)
└── screenshots/
    ├── IMPR_Release_TestName1.png
    ├── IMPR_Release_TestName2.png
    └── ...
```

---

## 💡 Tips

- **Primera ejecución**: Puede tardar más (descarga de navegadores)
- **Ver navegador**: Cambiar `HEADLESS=False` en `.env`
- **Ejecutar solo una suite**: Ver sección "Opciones de Ejecución"
- **Problemas**: Ver `INICIO_RAPIDO.md` para troubleshooting

---

**Última actualización**: Diciembre 2025
