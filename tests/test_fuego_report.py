"""
Prueba de fuego: validar que el reporte HTML embebe screenshots en fallos.

Evidencias: no usan user_key; los fallos se guardan en config.settings.SCREENSHOTS_DIR/sistema/
(evidencias/EJECUCION_NAME/screenshots/sistema/). No hay colisión con tests que usan user_key
(test_platform_modulos_completo, etc.), que escriben en SCREENSHOTS_DIR/[user_key]/sistema/.

Ejecutar (con venv activado y playwright install hecho):

  # 1. Solo el test que debe pasar
  pytest tests/test_fuego_report.py::test_debe_pasar -v --html=reports/report_fuego.html --self-contained-html

  # 2. Solo el test que falla (para ver screenshot embebido en el HTML)
  pytest tests/test_fuego_report.py::test_debe_fallar_screenshot -v --html=reports/report_fuego.html --self-contained-html

  # 3. Ambos (1 passed, 1 failed); abrir reports/report_fuego.html y en el fallo debe verse la imagen
  pytest tests/test_fuego_report.py -v --html=reports/report_fuego.html --self-contained-html

En el reporte, el test fallido debe mostrar una fila con "Screenshot fallo" y la imagen en base64.
"""
import pytest
from playwright.sync_api import Page


@pytest.mark.smoke
def test_debe_pasar(page: Page):
    """Test que debe pasar: solo verifica que la página existe."""
    assert page is not None
    assert True


@pytest.mark.smoke
def test_debe_fallar_screenshot(page: Page):
    """Fallo forzado para validar que el reporte HTML embebe el screenshot (conftest rep.extra)."""
    page.goto("about:blank", wait_until="domcontentloaded")
    page.wait_for_timeout(500)
    assert False, "Fallo forzado para validar screenshot embebido en el reporte HTML"
