# Guía del Proyecto — QA Automation iM-PROVE

Documento único de referencia: cómo ejecutar pruebas, estructura del proyecto, evidencias y configuración.

---

## 1. Inicio rápido

### Requisitos

- **Python 3.9+**
- **Playwright** (navegador Firefox por defecto)
- **pytest** y dependencias en `requirements.txt`

### Primera vez

```bash
# Entorno virtual
python3 -m venv .venv && source .venv/bin/activate   # Linux/macOS
# o: venv\Scripts\activate   en Windows

# Dependencias
pip install -r requirements.txt
playwright install
```

---

## 2. Cómo ejecutar pruebas (primera entrega IMPR-1057)

### Scripts (solo los necesarios para IMPR-1057)

| Script | Uso |
|--------|-----|
| **`./RUN_ME_FIRST.sh`** | Todo en uno: limpieza → dependencias → sesión (si falta) → tests. Recomendado la primera vez. |
| **`./scripts/ejecutar_IMPR-1057.sh`** | Ejecuta solo los tests IMPR-1057 (requiere `auth.json` en headless). Genera reporte y lo abre. |
| **`scripts/setup_session.py`** | Genera `evidencias/IMPR-1057/auth.json` (abre navegador para login manual). |

### IMPR-1057 (docente — Reporte Académico y Rejillas)

1. **Sesión obligatoria en headless:** se usa `auth.json` en `evidencias/IMPR-1057/`. Sin él, el test falla en modo headless.
2. **Generar sesión (una vez):** abrir navegador, hacer login manual y guardar estado:
   ```bash
   python scripts/setup_session.py
   ```
   O usar el orquestador completo:
   ```bash
   ./RUN_ME_FIRST.sh
   ```
   Hace: limpieza → dependencias → setup_session si no hay auth válido → ejecuta tests IMPR-1057 en headless.
3. **Ejecutar solo tests IMPR-1057:**
   ```bash
   ./scripts/ejecutar_IMPR-1057.sh
   ```
   Reporte: `evidencias/reporte_IMPR-1057.html`. Evidencias: `evidencias/IMPR-1057/profesor/<ciclo>/` (reporte_academico_EXITO.png, reporte_rejillas_EXITO.png) y `profesor/sistema/` (login/bypass).

---

## 3. Estructura del proyecto

```
improve-automation/
├── config/settings.py    # URLs (QA/PRO), usuarios, BROWSER, HEADLESS, SCREENSHOTS_DIR, IMPR_1057_EVIDENCE_BASE
├── pages/                # Page Objects (base_page, login_page, reports_page, menu_page, backoffice_page)
├── tests/                # test_matriz_profesor_completa.py (IMPR-1057) y otros test_*.py
├── utils/                # calendar_helper, screenshot_helper, stealth, cleanup_orphans, s3_uploader
├── scripts/              # ejecutar_IMPR-1057.sh, setup_session.py
├── evidencias/           # Evidencias y reportes (no se sube a git). IMPR-1057: evidencias/IMPR-1057/
├── reports/              # Reportes HTML de otras suites (contenido en .gitignore; solo .gitkeep se versiona)
├── conftest.py           # Fixtures pytest, hooks (screenshots de fallo, embed IMPR-1057, auth)
├── pytest.ini             # Markers, timeout, opciones por defecto
└── requirements.txt
```

- **Evidencias:** siempre bajo `config.settings.SCREENSHOTS_DIR` (p. ej. `evidencias/<EJECUCION>/screenshots/`). Estructura: `[usuario]/[calendario_o_sistema]/<nombre>.png`. Para IMPR-1057: `evidencias/IMPR-1057/profesor/sistema/` y `profesor/<ciclo>/`.
- **Reporte IMPR-1057:** `evidencias/reporte_IMPR-1057.html`.

---

## 4. Estabilidad de capturas (smart waits)

- **No usar `time.sleep`.** Usar esperas dinámicas de Playwright.
- Antes de capturas: `page.wait_for_load_state("networkidle")` o esperar visibilidad de un elemento (`expect(locator).to_be_visible()`).
- **Rutas:** siempre desde `config.settings.SCREENSHOTS_DIR`; en Page Objects usar `set_screenshot_context(usuario, calendario_o_sistema)`.
- **Nombres:** descriptivos; en fallos usar prefijo `FAIL_` y, si aplica, `get_screenshot_name_for_test(request)`.
- Screenshots de fallo se embeben en el reporte HTML (pytest-html).

---

## 5. Configuración

- **URLs y usuarios:** `config/settings.py` (o variables de entorno / `.env`).
- **Variables útiles:** `ENVIRONMENT=qa`, `BROWSER=firefox`, `HEADLESS=true`, `EJECUCION_NAME=<nombre>`.
- **Comprobar salud del framework:** `python check_health.py --run-cleanup`.

---

## 6. Despliegue y documentación extra

- **AWS Fargate:** ver `GUIA_DESPLIEGUE_FARGATE.md` y `ARQUITECTURA_AWS_FARGATE.md` en la raíz.
- **Confluence:** la carpeta `CONFLUENCE/` contiene documentación lista para pegar en Confluence.

---

*Resumen consolidado a partir de guías, informes y documentación del proyecto. Para dudas de uso, revisar también `README.md`.*
