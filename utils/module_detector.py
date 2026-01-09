"""
Helper para detectar módulos disponibles dinámicamente en la plataforma
"""
from playwright.sync_api import Page
from typing import List, Dict
import re


def get_available_modules(page: Page, timeout: int = 10000) -> List[Dict[str, str]]:
    """
    Obtiene todos los módulos disponibles en el menú lateral de reportes
    
    Args:
        page: Objeto page de Playwright
        timeout: Timeout para buscar el menú
    
    Returns:
        Lista de diccionarios con información de módulos:
        [
            {"name": "Resultados de pruebas", "method": "click_test_results", "sanitized": "resultados_pruebas"},
            ...
        ]
    """
    modules = []
    
    # Selectores para encontrar el menú de reportes
    menu_selectors = [
        ".sidebar",
        "[class*='sidebar']",
        "nav",
        "aside",
        "[class*='menu']",
        "[data-testid*='menu']",
    ]
    
    menu_container = None
    for selector in menu_selectors:
        try:
            locator = page.locator(selector).first
            if locator.is_visible(timeout=5000):
                menu_container = locator
                break
        except Exception:
            continue
    
    if menu_container is None:
        print("⚠️  No se encontró el menú de reportes")
        return modules
    
    # Módulos conocidos con sus selectores y métodos
    known_modules = [
        {
            "name": "Resultados de pruebas",
            "selectors": [
                "span.menu-item:has-text('Resultados de pruebas')",
                "text=Resultados de pruebas",
                "a:has-text('Resultados de pruebas')"
            ],
            "method": "click_test_results",
            "sanitized": "resultados_pruebas"
        },
        {
            "name": "Progreso en contenidos",
            "selectors": [
                "span.menu-item:has-text('Progreso en contenidos')",
                "text=Progreso en contenidos",
                "a:has-text('Progreso en contenidos')"
            ],
            "method": "click_content_progress",
            "sanitized": "progreso_contenidos"
        },
        {
            "name": "Rejilla de evaluación",
            "selectors": [
                "span.menu-item:has-text('Rejilla de evaluación')",
                "text=Rejilla de evaluación",
                "a:has-text('Rejilla de evaluación')"
            ],
            "method": "click_evaluation_grid",
            "sanitized": "rejilla_evaluacion"
        },
        {
            "name": "Contenido de refuerzo",
            "selectors": [
                "span.menu-item:has-text('Contenido de refuerzo')",
                "text=Contenido de refuerzo",
                "a:has-text('Contenido de refuerzo')"
            ],
            "method": "click_reinforcement_content",
            "sanitized": "contenido_refuerzo"
        },
        {
            "name": "Microcontenidos",
            "selectors": [
                "span.menu-item:has-text('Microcontenidos')",
                "text=Microcontenidos",
                "a:has-text('Microcontenidos')"
            ],
            "method": "click_microcontent",
            "sanitized": "microcontenidos"
        },
        {
            "name": "Masterclass",
            "selectors": [
                "span.menu-item:has-text('Masterclass')",
                "text=Masterclass",
                "a:has-text('Masterclass')"
            ],
            "method": "click_masterclass",
            "sanitized": "masterclass"
        },
        {
            "name": "Quizzes",
            "selectors": [
                "a[href='/quizzes']",
                "span.menu-item:has-text('Quizzes')",
                "text=Quizzes"
            ],
            "method": "click_quizzes",
            "sanitized": "quizzes"
        },
    ]
    
    # Verificar qué módulos están disponibles
    for module_info in known_modules:
        module_name = module_info["name"]
        found = False
        
        for selector in module_info["selectors"]:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=3000):
                    found = True
                    break
            except Exception:
                continue
        
        if found:
            modules.append({
                "name": module_name,
                "method": module_info["method"],
                "sanitized": module_info["sanitized"]
            })
            print(f"   📋 Módulo encontrado: {module_name}")
    
    # Si no encontramos módulos conocidos, intentar detectar dinámicamente
    if not modules:
        try:
            # Buscar todos los elementos de menú
            menu_items = page.locator("span.menu-item, a.menu-item, [class*='menu-item']").all()
            
            for item in menu_items[:20]:  # Limitar a 20 para evitar demasiados
                try:
                    text = item.inner_text().strip()
                    if text and len(text) > 3 and len(text) < 50:
                        # Filtrar elementos que no son módulos
                        if not any(skip in text.lower() for skip in ['home', 'inicio', 'logout', 'salir', 'perfil', 'configuración']):
                            sanitized = sanitize_module_name(text)
                            modules.append({
                                "name": text,
                                "method": f"click_{sanitized}",
                                "sanitized": sanitized
                            })
                            print(f"   📋 Módulo detectado dinámicamente: {text}")
                except Exception:
                    continue
        except Exception as e:
            print(f"⚠️  Error al detectar módulos dinámicamente: {str(e)}")
    
    return modules


def sanitize_module_name(module_name: str) -> str:
    """
    Sanitiza el nombre del módulo para usarlo como nombre de archivo
    
    Args:
        module_name: Nombre del módulo (ej: "Resultados de pruebas")
    
    Returns:
        Nombre sanitizado (ej: "resultados_pruebas")
    """
    # Reemplazar espacios y caracteres especiales
    sanitized = re.sub(r'[^\w\s-]', '', module_name.lower())
    # Reemplazar espacios múltiples con guión bajo
    sanitized = re.sub(r'\s+', '_', sanitized.strip())
    # Limitar longitud
    if len(sanitized) > 50:
        sanitized = sanitized[:50]
    return sanitized

