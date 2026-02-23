"""
Helpers para nombres y rutas de screenshots.
Siempre usar config.settings.SCREENSHOTS_DIR como base.
"""
import re


def get_screenshot_name_for_test(request) -> str:
    """
    Genera un nombre de archivo válido para screenshot a partir del test actual.
    Útil para que el nombre del archivo sea dinámico según el test que se ejecuta.

    Args:
        request: fixture de pytest (pytest.Request).

    Returns:
        Nombre sanitizado (sin extensión .png), listo para pasar a take_screenshot().
    """
    if request is None:
        return "screenshot"
    name = getattr(request.node, "name", "screenshot")
    # Quitar caracteres no válidos para archivos
    clean = re.sub(r"[^\w\s-]", "_", str(name))
    clean = clean.replace(" ", "_").replace("/", "_").replace("\\", "_").strip("_")
    return (clean[:50] + "..") if len(clean) > 50 else (clean or "screenshot")
