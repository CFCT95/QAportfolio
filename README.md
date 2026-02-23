# 🤖 Automatización de Pruebas - iM-PROVE

Sistema de pruebas automatizadas para validar Platform en ambiente QA.  
**Primera entrega:** ticket IMPR-1057 (perfil docente: Reporte Académico y Reporte de Rejillas).

---

## ✅ Cómo ejecutar (primera entrega IMPR-1057)

### Opción 1: Todo en uno (recomendado la primera vez)

```bash
./RUN_ME_FIRST.sh
```

Hace: limpieza → dependencias → generación de sesión (`auth.json`) si no existe → ejecución de tests en headless. Si no hay sesión, se abre el navegador para que inicies sesión manualmente; luego se ejecutan los tests.

### Opción 2: Solo ejecutar tests (con sesión ya generada)

```bash
# 1. Activar entorno e instalar dependencias (si aplica)
source .venv/bin/activate   # o venv/bin/activate
pip install -r requirements.txt
playwright install

# 2. Generar sesión una vez (abre navegador para login manual)
python scripts/setup_session.py

# 3. Ejecutar pruebas IMPR-1057
./scripts/ejecutar_IMPR-1057.sh
```

El reporte se genera en `evidencias/reporte_IMPR-1057.html` y se abre al finalizar. Las evidencias quedan en `evidencias/IMPR-1057/profesor/<ciclo>/` (reporte académico y rejillas por año lectivo) y `evidencias/IMPR-1057/profesor/sistema/` (login/bypass).

---

## 📋 Tecnologías

- **Python 3.9+**
- **Playwright** (API síncrona)
- **pytest** + Page Object Model
- **Firefox** por defecto

## 🎯 Alcance primera entrega (IMPR-1057)

- Ingreso a plataforma (docente)
- Selector de año lectivo (validación sin ciclos A y B combinados)
- Carga de Reporte Académico (PowerBI) y Reporte de Rejillas de Evaluación
- Evidencias por cada ciclo lectivo; reporte HTML al finalizar

## 📁 Estructura

```
improve-automation/
├── pages/                 # Page Objects (login_page, reports_page, base_page)
├── tests/                 # test_matriz_profesor_completa.py (IMPR-1057)
├── config/                # settings.py (URLs, usuarios, evidencias)
├── utils/                 # calendar_helper, screenshot_helper, stealth
├── scripts/
│   ├── ejecutar_IMPR-1057.sh   # Ejecuta tests y abre reporte
│   └── setup_session.py        # Genera auth.json para headless
├── RUN_ME_FIRST.sh        # Orquestador: limpieza → sesión → tests
├── evidencias/             # No se sube a git (reporte HTML, IMPR-1057/profesor/...)
└── docs/GUIA_PROYECTO.md  # Guía única del proyecto
```

## 📚 Documentación

- **`docs/GUIA_PROYECTO.md`** — Guía única: uso, estructura, evidencias y configuración.
- **Despliegue AWS:** `GUIA_DESPLIEGUE_FARGATE.md`, `ARQUITECTURA_AWS_FARGATE.md` (opcional).
- **Confluence:** carpeta `CONFLUENCE/` para exportar.

## 🔧 Configuración

URLs y usuarios en `config/settings.py` o variables de entorno (`.env`). Comprobación de salud: `python check_health.py --run-cleanup`.

---

**Última actualización**: Febrero 2025
