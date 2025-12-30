# 🤖 Automatización de Pruebas - iM-PROVE

Sistema de pruebas automatizadas para validar Platform en ambiente QA.

## 🚀 Inicio Rápido

```bash
# 1. Activar entorno virtual
source venv/bin/activate

# 2. Instalar/actualizar dependencias (si es necesario)
pip install -r requirements.txt

# 3. Ejecutar pruebas de QA
./ejecutar_qa.sh
```

## 📋 Tecnologías

- **Python 3.9+**
- **Playwright** - Automatización de navegadores
- **pytest** - Framework de testing
- **Firefox** - Navegador predeterminado

## 🎯 Funcionalidades

- ✅ Login y autenticación con múltiples usuarios
- ✅ Navegación en módulos de Platform
- ✅ Detección y manejo de CAPTCHA
- ✅ Screenshots automáticos en cada etapa
- ✅ Reportes HTML profesionales
- ✅ Validación de contenido y carga de módulos

## 📁 Estructura

```
improve-automation/
├── pages/              # Page Objects (interacción con UI)
├── tests/              # Casos de prueba
├── config/             # Configuración (URLs, usuarios)
├── utils/              # Utilidades
├── ejecutar_qa.sh      # Script para ejecutar pruebas QA
└── reports/            # Reportes y screenshots
```

## 📚 Documentación

- `DOCUMENTACION_AUTOMATIZACION_CONFLUENCE.md` - **⭐ Documentación oficial del proyecto (para Confluence)**

## 🔧 Configuración

Las URLs y usuarios se configuran en `config/settings.py` o mediante variables de entorno (`.env`).

## 📊 Reportes

Los reportes se generan automáticamente en `reports/report_qa.html` con:
- Resumen de pruebas ejecutadas
- Screenshots embebidos
- Logs detallados
- Estadísticas de éxito/fallo

---

**Última actualización**: Diciembre 2025
