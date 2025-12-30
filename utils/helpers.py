"""
Funciones auxiliares y helpers para las pruebas
"""
from datetime import datetime

# Nota: take_screenshot fue removido - usar BasePage.take_screenshot() en su lugar


def wait_for_network_idle(page, timeout: int = 30000):
    """
    Espera a que la red esté inactiva (útil para páginas con muchas peticiones)
    
    Args:
        page: Objeto page de Playwright
        timeout: Timeout en milisegundos
    """
    try:
        page.wait_for_load_state("networkidle", timeout=timeout)
    except Exception:
        # Si falla, al menos esperamos a que el DOM esté listo
        page.wait_for_load_state("domcontentloaded")


def format_date(date_string: str, format_from: str = "%Y-%m-%d", format_to: str = "%d/%m/%Y") -> str:
    """
    Formatea una fecha de un formato a otro
    
    Args:
        date_string: Fecha en formato string
        format_from: Formato original
        format_to: Formato deseado
    
    Returns:
        Fecha formateada
    """
    try:
        date_obj = datetime.strptime(date_string, format_from)
        return date_obj.strftime(format_to)
    except Exception:
        return date_string

