# Ejecución IMPR-1057 — Solo dos módulos iniciales

## Requisitos

1. **Python 3.9+** con venv activado (`.venv`).
2. **Navegador Chromium** (recomendado si no tienes Firefox):
   ```bash
   .venv/bin/python -m playwright install chromium
   ```
3. **Sesión de login** para modo headless: `evidencias/IMPR-1057/auth.json` (generado con `RUN_ME_FIRST.sh` o `scripts/setup_session.py`).

## Comandos para ejecutar

### Opción 1: Script principal (recomendado)

```bash
./scripts/ejecutar_IMPR-1057.sh
```

- Usa **Chromium por defecto** (no requiere Firefox).
- Ejecuta solo la variante del navegador elegido.
- Genera el reporte en `evidencias/reporte_IMPR-1057.html`.
- Abre el reporte al finalizar (macOS/Linux).

Para usar Firefox: `BROWSER=firefox ./scripts/ejecutar_IMPR-1057.sh`

### Opción 2: Primera vez o sin auth.json

```bash
./RUN_ME_FIRST.sh
```

Instala dependencias, genera `auth.json` si falta, y luego ejecuta `scripts/ejecutar_IMPR-1057.sh`.

### Opción 3: Pytest directo

```bash
.venv/bin/python -m pytest tests/test_matriz_profesor_completa.py -v -m impr_1057 \
  --browser=chromium -k chromium \
  --html=evidencias/reporte_IMPR-1057.html --self-contained-html
```

## Cambios aplicados en el proyecto

1. **Parche Playwright (conftest.py)**  
   Evita `NameError: name 'Page' is not defined` cuando la página se cierra durante una navegación. El parche expone `Page` en el módulo interno de Playwright antes de ejecutar los tests.

2. **Timeouts y fallbacks (test)**  
   - Esperas más largas y fallback a `domcontentloaded` en la carga inicial.
   - Si se detecta `/login`, se llama a `login()` sin hacer un `goto` previo que pueda cerrar la página.

3. **Script ejecutar_IMPR-1057.sh**  
   - Navegador por defecto: **Chromium** (asegura `playwright install chromium` si hace falta).
   - Pasa `--browser` y `-k <navegador>` a pytest para ejecutar solo esa variante.
   - Captura el código de salida de pytest y siempre muestra/abre el reporte al finalizar.

## Si el test falla con "página o contexto cerrado"

Si aparece **"No se puede navegar: página o contexto cerrado"** o **TargetClosedError**:

1. **Regenerar sesión:** ejecute `./RUN_ME_FIRST.sh` y complete el login manual cuando se abra el navegador (regenera `auth.json`).
2. **Probar con navegador visible:** `HEADLESS=false ./scripts/ejecutar_IMPR-1057.sh` (requiere pantalla/display; en CI sin display puede fallar al crear el contexto).
3. Por defecto el script usa `auth.json` si existe (`IMPR_1057_HEADLESS_FRESH_LOGIN=false`); si la sesión expiró o la plataforma devuelve 401, el navegador puede cerrar la página — en ese caso ejecute `./RUN_ME_FIRST.sh` de nuevo o pruebe en una máquina con acceso normal a la plataforma QA.

## Salidas esperadas (solo 2 módulos)

- **Reporte HTML:** `evidencias/reporte_IMPR-1057.html`
- **Evidencias por ciclo:** `evidencias/IMPR-1057/profesor/[ciclo]/`
  - `reporte_academico_EXITO.png` (Reporte Académico / PowerBI)
  - `reporte_rejillas_EXITO.png` (Reporte de Rejillas de Evaluación)

## Estructura de carpetas IMPR-1057

```
evidencias/
├── reporte_IMPR-1057.html
└── IMPR-1057/
    ├── auth.json          # Sesión para bypass en headless
    ├── user-agent.txt     # User-Agent usado (opcional)
    ├── fallos/            # Logs o capturas de fallos
    └── profesor/
        ├── sistema/       # Login, bypass, console_log en fallo
        └── [ciclo]/        # Por año lectivo: reporte_academico_EXITO.png, reporte_rejillas_EXITO.png
```

No se crea la subcarpeta `screenshots` bajo IMPR-1057; las evidencias van directamente a `profesor/sistema` y `profesor/[ciclo]`.
