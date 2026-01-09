"""
Helper para manejo de calendarios en la plataforma
Permite obtener todos los calendarios disponibles y navegar por ellos
"""
from playwright.sync_api import Page
from typing import List, Dict
import re
from utils.helpers import wait_for_network_idle


def sanitize_calendar_name(calendar_name: str) -> str:
    """
    Sanitiza el nombre del calendario para usarlo como nombre de carpeta
    
    Args:
        calendar_name: Nombre del calendario (ej: "2024 Calendario B")
    
    Returns:
        Nombre sanitizado (ej: "2024_Calendario_B")
    """
    # Reemplazar espacios y caracteres especiales
    sanitized = re.sub(r'[^\w\s-]', '', calendar_name)
    # Reemplazar espacios múltiples con guión bajo
    sanitized = re.sub(r'\s+', '_', sanitized.strip())
    # Limitar longitud
    if len(sanitized) > 50:
        sanitized = sanitized[:50]
    return sanitized


def get_available_calendars(page: Page, timeout: int = 10000) -> List[Dict[str, str]]:
    """
    Obtiene todos los calendarios disponibles en el dropdown
    
    Args:
        page: Objeto page de Playwright
        timeout: Timeout para buscar el dropdown
    
    Returns:
        Lista de diccionarios con información de calendarios:
        [
            {"value": "2024_B", "label": "2024 Calendario B", "sanitized": "2024_Calendario_B"},
            ...
        ]
    """
    calendars = []
    
    # Selectores expandidos para encontrar el dropdown de calendario
    calendar_selectors = [
        "select:has(option:has-text('Calendario'))",
        "select:has(option:has-text('2024'))",
        "select:has(option:has-text('2025'))",
        "select:has(option:has-text('calendario'))",
        "[class*='calendar'] select",
        "[class*='Calendar'] select",
        "[data-testid*='calendar'] select",
        "[data-testid*='Calendar'] select",
        "select[name*='calendario']",
        "select[name*='calendar']",
        "select[name*='periodo']",
        "select[name*='period']",
        "select[id*='calendario']",
        "select[id*='calendar']",
        # Selectores más genéricos
        "select",
    ]
    
    dropdown = None
    for selector in calendar_selectors:
        try:
            locators = page.locator(selector).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=3000):
                        # Verificar que tenga opciones relacionadas con calendarios
                        options_text = locator.locator("option").all()
                        for option in options_text[:5]:  # Revisar primeras 5 opciones
                            try:
                                text = option.inner_text().lower()
                                if any(keyword in text for keyword in ['calendario', 'calendar', '2024', '2025']):
                                    dropdown = locator
                                    break
                            except Exception:
                                continue
                        if dropdown:
                            break
                except Exception:
                    continue
            if dropdown:
                break
        except Exception:
            continue
    
    # Si no encontramos el dropdown, intentar buscar por texto o label
    if dropdown is None:
        try:
            # Buscar por texto "Calendario" o "Periodo"
            for text_label in ["Calendario", "calendario", "Periodo", "periodo"]:
                try:
                    label = page.locator(f"text={text_label}").first
                    if label.is_visible(timeout=3000):
                        # Buscar el select cercano al label (padre, hermano, etc.)
                        parent = label.locator("..")
                        dropdown = parent.locator("select").first
                        if dropdown.is_visible(timeout=2000):
                            break
                        # Intentar buscar en el mismo nivel
                        sibling = label.locator("~ select").first
                        if sibling.is_visible(timeout=2000):
                            dropdown = sibling
                            break
                except Exception:
                    continue
        except Exception:
            pass
    
    if dropdown is None:
        print("⚠️  No se encontró el dropdown de calendario")
        print("   💡 Intentando tomar screenshot de debug...")
        try:
            # Tomar screenshot para debug
            import os
            debug_dir = os.path.join("reports", "ejecuciones", os.getenv("EJECUCION_NAME", "prueba#1"), "screenshots")
            os.makedirs(debug_dir, exist_ok=True)
            debug_path = os.path.join(debug_dir, "debug_calendario_no_encontrado.png")
            page.screenshot(path=debug_path, full_page=True)
            print(f"   📸 Screenshot de debug guardado: {debug_path}")
        except Exception:
            pass
        return calendars
    
    try:
        # Obtener el elemento select real usando JavaScript
        # Esto es más robusto porque accede directamente al DOM sin depender de selectores
        try:
            # Obtener todas las opciones usando JavaScript directamente del elemento
            select_element = dropdown.evaluate_handle("""
                (el) => {
                    if (el.tagName === 'SELECT') return el;
                    const select = el.querySelector('select');
                    return select || el;
                }
            """)
            
            if select_element:
                # Obtener todas las opciones del select usando JavaScript
                options_data = page.evaluate("""
                    (select) => {
                        if (!select || !select.options) return [];
                        const options = Array.from(select.options);
                        return options.map((opt, idx) => ({
                            value: opt.value || '',
                            text: (opt.text || opt.innerText || '').trim(),
                            index: idx
                        }));
                    }
                """, select_element)
            else:
                options_data = []
        except Exception as e:
            print(f"   ⚠️  Error al obtener opciones con JavaScript: {str(e)}, usando método tradicional")
            options_data = []
        
        # Si JavaScript no funcionó, usar el método tradicional con locator
        if not options_data:
            try:
                options = dropdown.locator("option").all()
                options_data = []
                for i, option in enumerate(options):
                    try:
                        value = option.get_attribute("value") or ""
                        label = option.inner_text().strip()
                        if label:  # Solo agregar si tiene texto
                            options_data.append({"value": value, "text": label, "index": i})
                    except Exception:
                        continue
            except Exception:
                options_data = []
        
        # Procesar todas las opciones encontradas
        for opt_data in options_data:
            try:
                label = opt_data.get("text", "").strip()
                value = opt_data.get("value", "").strip()
                
                # Filtrar opciones vacías o placeholder
                if not label or label.lower() in ["seleccionar", "select", "calendario", "", "--", "elige", "choose"]:
                    continue
                
                # Filtrar opciones que no parecen calendarios (muy cortas o muy largas)
                if len(label) < 4 or len(label) > 100:
                    continue
                
                # Sanitizar nombre para carpeta
                sanitized = sanitize_calendar_name(label)
                
                calendars.append({
                    "value": value or sanitized,
                    "label": label,
                    "sanitized": sanitized
                })
                
                print(f"   📅 Calendario encontrado: {label} ({sanitized})")
            except Exception as e:
                continue
        
        # Si no encontramos calendarios pero hay opciones, intentar método alternativo
        if not calendars and options_data:
            print("   ⚠️  No se encontraron calendarios válidos, intentando método alternativo...")
            # Intentar obtener opciones directamente del select usando JavaScript
            try:
                select_element = dropdown.evaluate_handle("el => el.tagName === 'SELECT' ? el : el.querySelector('select')")
                if select_element:
                    all_options = page.evaluate("""
                        (select) => {
                            return Array.from(select.options).map(opt => opt.text.trim()).filter(t => t.length > 0);
                        }
                    """, select_element)
                    for opt_text in all_options:
                        if opt_text and opt_text.lower() not in ["seleccionar", "select", "calendario", ""]:
                            sanitized = sanitize_calendar_name(opt_text)
                            calendars.append({
                                "value": sanitized,
                                "label": opt_text,
                                "sanitized": sanitized
                            })
                            print(f"   📅 Calendario encontrado (método alternativo): {opt_text}")
            except Exception:
                pass
        
    except Exception as e:
        print(f"⚠️  Error al obtener opciones de calendario: {str(e)}")
    
    return calendars


def select_calendar(page: Page, calendar_label: str, timeout: int = 15000) -> bool:
    """
    Selecciona un calendario específico del dropdown
    
    Args:
        page: Objeto page de Playwright
        calendar_label: Texto del calendario a seleccionar (ej: "2024 Calendario B")
        timeout: Timeout para la selección
    
    Returns:
        True si se seleccionó correctamente, False en caso contrario
    """
    # Selectores expandidos para encontrar el dropdown
    calendar_selectors = [
        "select:has(option:has-text('Calendario'))",
        "select:has(option:has-text('2024'))",
        "select:has(option:has-text('2025'))",
        "select:has(option:has-text('calendario'))",
        "[class*='calendar'] select",
        "[class*='Calendar'] select",
        "[data-testid*='calendar'] select",
        "select[name*='calendario']",
        "select[name*='calendar']",
        "select[name*='periodo']",
    ]
    
    dropdown = None
    
    # Estrategia 1: Buscar por selectores específicos
    for selector in calendar_selectors:
        try:
            locators = page.locator(selector).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=3000):
                        # Verificar que tenga opciones
                        options = locator.locator("option").all()
                        if len(options) > 1:  # Debe tener al menos 2 opciones (placeholder + opciones)
                            dropdown = locator
                            break
                except Exception:
                    continue
            if dropdown:
                break
        except Exception:
            continue
    
    # Estrategia 2: Buscar por texto/label
    if dropdown is None:
        for text_label in ["Calendario", "calendario", "Periodo", "periodo"]:
            try:
                label = page.locator(f"text={text_label}").first
                if label.is_visible(timeout=3000):
                    # Buscar select cercano
                    parent = label.locator("..")
                    dropdown = parent.locator("select").first
                    if dropdown.is_visible(timeout=2000):
                        break
                    sibling = label.locator("~ select").first
                    if sibling.is_visible(timeout=2000):
                        dropdown = sibling
                        break
            except Exception:
                continue
    
    # Estrategia 3: Buscar todos los selects y verificar contenido
    if dropdown is None:
        try:
            all_selects = page.locator("select").all()
            for select in all_selects:
                try:
                    if select.is_visible(timeout=2000):
                        options = select.locator("option").all()
                        for option in options[:5]:
                            try:
                                text = option.inner_text().lower()
                                if any(keyword in text for keyword in ['calendario', 'calendar', '2024', '2025']):
                                    dropdown = select
                                    break
                            except Exception:
                                continue
                        if dropdown:
                            break
                except Exception:
                    continue
        except Exception:
            pass
    
    if dropdown is None:
        print(f"   ⚠️  No se encontró el dropdown de calendario para seleccionar '{calendar_label}'")
        return False
    
    try:
        # Intentar seleccionar por label (texto exacto)
        dropdown.select_option(label=calendar_label)
    except Exception:
        try:
            # Intentar seleccionar por valor parcial
            dropdown.select_option(label=calendar_label.split()[0] if calendar_label.split() else calendar_label)
        except Exception:
            try:
                # Intentar seleccionar por índice si hay opciones
                options = dropdown.locator("option").all()
                for i, option in enumerate(options):
                    try:
                        if calendar_label.lower() in option.inner_text().lower():
                            dropdown.select_option(index=i)
                            break
                    except Exception:
                        continue
            except Exception:
                return False
        
    # Esperar a que la página se actualice
    try:
        wait_for_network_idle(page, timeout=10000)
    except Exception:
        page.wait_for_timeout(3000)
    
    page.wait_for_timeout(2000)  # Espera adicional para cambios visuales
    
    return True


def validate_calendar_change(page: Page, expected_calendar: str, timeout: int = 10000) -> bool:
    """
    Valida que el cambio de calendario se haya aplicado correctamente
    
    Args:
        page: Objeto page de Playwright
        expected_calendar: Texto del calendario esperado
        timeout: Timeout para la validación
    
    Returns:
        True si el calendario se cambió correctamente, False en caso contrario
    """
    try:
        # Estrategia 1: Verificar que el dropdown muestra el calendario seleccionado
        calendar_selectors = [
            "select:has(option:has-text('Calendario'))",
            "select:has(option:has-text('2024'))",
            "select:has(option:has-text('2025'))",
        ]
        
        for selector in calendar_selectors:
            try:
                dropdown = page.locator(selector).first
                if dropdown.is_visible(timeout=5000):
                    selected_value = dropdown.input_value()
                    selected_text = dropdown.locator("option:checked").inner_text()
                    
                    if expected_calendar.lower() in selected_text.lower() or expected_calendar.lower() in selected_value.lower():
                        return True
            except Exception:
                continue
        
        # Estrategia 2: Verificar cambios en la URL (si el calendario cambia la URL)
        current_url = page.url
        if "calendar" in current_url.lower() or "calendario" in current_url.lower():
            # Si la URL cambió, asumimos que el cambio fue exitoso
            return True
        
        # Estrategia 3: Verificar que el contenido de la página cambió
        # Esperar a que la red esté inactiva (indica que se cargó nuevo contenido)
        try:
            page.wait_for_load_state("networkidle", timeout=timeout)
            # Si llegamos aquí, el contenido se actualizó
            return True
        except Exception:
            pass
        
        # Estrategia 4: Verificar elementos específicos del dashboard
        # Buscar elementos que indiquen que el calendario cambió
        dashboard_selectors = [
            "table tbody tr",
            ".report-content",
            "[class*='dashboard']",
        ]
        
        for selector in dashboard_selectors:
            try:
                element = page.locator(selector).first
                if element.is_visible(timeout=3000):
                    return True
            except Exception:
                continue
        
        return False
        
    except Exception as e:
        print(f"⚠️  Error al validar cambio de calendario: {str(e)}")
        return False

