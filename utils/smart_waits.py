"""
Utilidades para esperas inteligentes que reducen flakiness
Reemplaza wait_for_timeout fijos con esperas basadas en condiciones
"""
from playwright.sync_api import Page
from typing import Callable, Optional
import time


def wait_for_condition(
    page: Page,
    condition: Callable[[], bool],
    timeout: int = 30000,
    poll_interval: int = 500,
    description: str = "condition"
) -> bool:
    """
    Espera hasta que una condición se cumpla
    
    Args:
        page: Página de Playwright
        condition: Función que retorna True cuando la condición se cumple
        timeout: Timeout máximo en milisegundos
        poll_interval: Intervalo de polling en milisegundos
        description: Descripción de la condición (para logs)
    
    Returns:
        True si la condición se cumplió, False si timeout
    """
    start_time = time.time()
    timeout_seconds = timeout / 1000
    
    while time.time() - start_time < timeout_seconds:
        try:
            if condition():
                return True
        except Exception:
            pass  # Continuar intentando
        
        page.wait_for_timeout(poll_interval)
    
    print(f"⚠️  Timeout esperando {description}")
    return False


def wait_for_element_visible(
    page: Page,
    selector: str,
    timeout: int = 30000,
    poll_interval: int = 500
) -> bool:
    """
    Espera hasta que un elemento sea visible
    
    Args:
        page: Página de Playwright
        selector: Selector CSS del elemento
        timeout: Timeout máximo en milisegundos
        poll_interval: Intervalo de polling en milisegundos
    
    Returns:
        True si el elemento es visible, False si timeout
    """
    return wait_for_condition(
        page,
        lambda: page.locator(selector).first.is_visible(timeout=100),
        timeout=timeout,
        poll_interval=poll_interval,
        description=f"elemento visible: {selector}"
    )


def wait_for_url_change(
    page: Page,
    from_url: str,
    timeout: int = 30000,
    poll_interval: int = 500
) -> bool:
    """
    Espera hasta que la URL cambie desde una URL específica
    
    Args:
        page: Página de Playwright
        from_url: URL desde la cual esperamos que cambie
        timeout: Timeout máximo en milisegundos
        poll_interval: Intervalo de polling en milisegundos
    
    Returns:
        True si la URL cambió, False si timeout
    """
    return wait_for_condition(
        page,
        lambda: from_url.lower() not in page.url.lower(),
        timeout=timeout,
        poll_interval=poll_interval,
        description=f"cambio de URL desde {from_url}"
    )


def wait_for_content_load(
    page: Page,
    min_content_length: int = 2000,
    timeout: int = 30000,
    poll_interval: int = 500
) -> bool:
    """
    Espera hasta que el contenido de la página tenga un tamaño mínimo
    
    Args:
        page: Página de Playwright
        min_content_length: Longitud mínima del contenido en caracteres
        timeout: Timeout máximo en milisegundos
        poll_interval: Intervalo de polling en milisegundos
    
    Returns:
        True si el contenido tiene el tamaño mínimo, False si timeout
    """
    return wait_for_condition(
        page,
        lambda: len(page.content()) >= min_content_length,
        timeout=timeout,
        poll_interval=poll_interval,
        description=f"contenido con longitud mínima de {min_content_length}"
    )


def wait_for_network_idle_smart(
    page: Page,
    timeout: int = 30000,
    idle_time: int = 500
) -> bool:
    """
    Espera inteligente para network idle
    
    Args:
        page: Página de Playwright
        timeout: Timeout máximo en milisegundos
        idle_time: Tiempo que la red debe estar inactiva en milisegundos
    
    Returns:
        True si la red está inactiva, False si timeout
    """
    try:
        page.wait_for_load_state("networkidle", timeout=timeout)
        return True
    except Exception:
        # Fallback: esperar un tiempo fijo si networkidle falla
        page.wait_for_timeout(idle_time)
        return False

