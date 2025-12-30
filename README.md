# 🤖 Automatización de Pruebas - iM-PROVE

Sistema de pruebas automatizadas para validar Platform y Backoffice en producción y QA.

## 🚀 Inicio Rápido

```bash
# 1. Activar entorno virtual
source venv/bin/activate

# 2. Instalar/actualizar dependencias (si es necesario)
pip install -r requirements.txt

# 3. Ejecutar todas las pruebas
./ejecutar_todas_las_pruebas.sh "Release 11 Diciembre 2025" pro

# O pruebas rápidas (2-4 minutos)
./ejecutar_quick.sh pro
```

## 📋 Tecnologías

- **Python 3.9+**
- **Playwright** - Automatización de navegadores
- **pytest** - Framework de testing
- **Firefox** - Navegador predeterminado

## 🎯 Funcionalidades

- ✅ Validación de accesibilidad (Platform y Backoffice)
- ✅ Pruebas de login con múltiples usuarios
- ✅ Navegación en módulos y secciones
- ✅ Validación de errores (JavaScript y HTTP)
- ✅ Detección y manejo de CAPTCHA (skip en headless, no falla)
- ✅ Screenshots automáticos en cada paso (login, módulos, fallos)
- ✅ Reportes HTML profesionales con dashboard visual
- ✅ Ejecución en PRO y QA automáticamente
- ✅ Subida automática a S3 bucket (opcional)

## 📁 Estructura

```
improve-automation/
├── pages/              # Page Objects (interacción con UI)
├── tests/              # Casos de prueba
├── config/             # Configuración (URLs, usuarios)
├── utils/              # Utilidades (validación HTTP)
├── ejecutar_todas_las_pruebas.sh  # Script principal (todas las pruebas)
├── ejecutar_quick.sh   # Pruebas rápidas (smoke + critical)
├── ejecutar_qa_verificacion.sh  # Verificación QA
├── limpiar_y_optimizar.sh  # Limpieza del proyecto
└── abrir_reporte.sh    # Abrir reporte HTML
```

## 📚 Documentación

- `DOCUMENTACION_AUTOMATIZACION.md` - **⭐ Documentación completa del proyecto**
- `COMANDOS_EJECUCION.md` - Guía rápida de comandos de ejecución
- `CONFIGURACION_REPOSITORIO.md` - Configurar repositorio Bitbucket
- `CONFIGURACION_S3.md` - Configuración de S3 para reportes
- `USUARIOS_PRODUCCION.md` - Información de usuarios de producción
- `bitbucket-pipelines.example.yml` - Ejemplo de configuración CI/CD

## 🔧 Configuración

Las URLs y usuarios se configuran en `config/settings.py` o mediante variables de entorno (`.env`).

## 📊 Reportes

Los reportes se generan automáticamente en carpetas `IMPR_Release_Timestamp/` con:
- Reporte HTML consolidado
- Screenshots de cada paso
- Explicación de errores
- Resumen de resultados

---

**Última actualización**: Diciembre 2025
