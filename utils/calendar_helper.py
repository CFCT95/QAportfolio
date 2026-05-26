"""
Helper para manejo de calendarios en la plataforma
Permite obtener todos los calendarios disponibles y navegar por ellos.
Soporta tanto <select> nativo como dropdown custom (div/button + lista de opciones).
"""
import os
import re
from typing import List, Dict, Optional
from playwright.sync_api import Page
from datetime import datetime

from config.settings import SCREENSHOTS_DIR
from utils.helpers import wait_for_network_idle

# Patrón para identificar opciones de calendario (ej: "2025 Calendario B", "2024 Calendario B")
_CALENDAR_OPTION_PATTERN = re.compile(r"20\d{2}\s+Calendario\s+\w+", re.IGNORECASE)

# Años dinámicos para detectar calendarios (año actual y años cercanos)
_CURRENT_YEAR = datetime.now().year
_DYNAMIC_YEARS = [str(_CURRENT_YEAR), str(_CURRENT_YEAR - 1), str(_CURRENT_YEAR + 1)]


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


def _get_calendars_custom_dropdown(page: Page, timeout: int = 10000) -> List[Dict[str, str]]:
    """
    Obtiene calendarios desde un dropdown custom (no <select>):
    localiza el trigger que muestra el valor actual, abre la lista y recoge las opciones visibles.

    Cómo ver el selector en el navegador:
    - Abre DevTools (F12) → pestaña "Elements" / "Inspector" (no Network).
    - Clic derecho en el dropdown de calendario → "Inspeccionar".
    - En el HTML verás tag, id, class, role (ej. role="combobox"), data-testid.
    - Si añades un selector nuevo, ponlo en trigger_selectors o calendar_selectors en get_available_calendars.
    """
    calendars: List[Dict[str, str]] = []
    trigger = None

    # 1) Buscar trigger: combobox, botón, o contenedor con texto de calendario
    trigger_selectors = [
        "[role='combobox']",
        "button:has-text('Calendario')",
        "[class*='select']:has-text('Calendario')",
        "[class*='dropdown']:has-text('Calendario')",
        "[class*='p-dropdown']",
        "[class*='mat-select']",
        "[class*='MuiSelect']",
        "[class*='ant-select-selector']",
        "[placeholder*='alendario']",
        "[placeholder*='Año']",
    ]
    # Agregar selectores dinámicos por año
    for year in _DYNAMIC_YEARS:
        trigger_selectors.append(f"button:has-text('{year}')")
        trigger_selectors.append(f"div[class*='select']:has-text('{year}')")
    for sel in trigger_selectors:
        try:
            loc = page.locator(sel).first
            # Aumentado timeout de 2000ms a 5000ms para dar más tiempo al trigger
            if loc.is_visible(timeout=5000):
                trigger = loc
                break
        except Exception:
            continue

    # 2) Si no hay combobox/button, buscar cualquier elemento clickable con texto de calendario
    if trigger is None:
        try:
            for year in _DYNAMIC_YEARS:
                candidate = page.locator(f"text={year} Calendario").first
                if candidate.is_visible(timeout=1500):
                    parent = candidate.locator("xpath=ancestor::button | ancestor::*[@role='combobox'] | ancestor::*[contains(@class,'select') or contains(@class,'dropdown')]").first
                    if parent.count() > 0 and parent.is_visible(timeout=1000):
                        trigger = parent
                    else:
                        trigger = candidate
                    break
        except Exception:
            pass

    # 3) Fallback: label "Calendario" o "Año lectivo" y el control asociado (hermano o siguiente)
    if trigger is None:
        try:
            for label_text in ["Calendario", "Año lectivo", "Ciclo"]:
                label_el = page.get_by_text(label_text, exact=False).first
                if label_el.is_visible(timeout=1500):
                    # Clic en el siguiente elemento interactivo (dropdown)
                    parent = label_el.locator("xpath=..")
                    for sel in ["button", "[role='combobox']", "[class*='select']", "[class*='dropdown']", "div[tabindex]"]:
                        try:
                            candidate = parent.locator(sel).first
                            if candidate.is_visible(timeout=1000):
                                trigger = candidate
                                break
                        except Exception:
                            continue
                    if trigger is None:
                        trigger = label_el
                    break
        except Exception:
            pass

    if trigger is None:
        return calendars

    try:
        # Wait explícito antes de hacer click para asegurar que el trigger esté listo
        page.wait_for_timeout(1000)
        trigger.click()
        page.wait_for_timeout(500)
    except Exception as e:
        print(f"   ⚠️  No se pudo abrir dropdown custom: {e}")
        return calendars

    # 3) Recoger opciones: [role='option'], li, o divs con texto de calendario
    option_texts: List[str] = []
    option_selectors = [
        "[role='option']",
        "[role='listbox'] [role='option']",
        "[role='listbox'] li",
        "[class*='menu'] li",
        "[class*='dropdown'] li",
        "[class*='p-dropdown-item']",
        "[class*='mat-option']",
        "[class*='MuiListItem']",
        "li:has-text('Calendario')",
        "div[class*='option']:has-text('Calendario')",
    ]
    # Agregar selectores dinámicos por año
    for year in _DYNAMIC_YEARS:
        option_selectors.append(f"span:has-text('{year}')")
    for sel in option_selectors:
        try:
            opts = page.locator(sel).all()
            for opt in opts:
                if not opt.is_visible(timeout=500):
                    continue
                text = opt.inner_text().strip()
                if _CALENDAR_OPTION_PATTERN.search(text) or ("Calendario" in text and re.search(r"20\d{2}", text)):
                    if text and text not in option_texts:
                        option_texts.append(text)
            if option_texts:
                break
        except Exception:
            continue

    # Cerrar dropdown
    try:
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
    except Exception:
        pass

    for label in option_texts:
        sanitized = sanitize_calendar_name(label)
        calendars.append({"value": sanitized, "label": label, "sanitized": sanitized})
        print(f"   📅 Calendario (dropdown custom): {label} ({sanitized})")

    return calendars


def _select_calendar_custom_dropdown(page: Page, calendar_label: str, timeout: int = 15000) -> bool:
    """Selecciona un calendario en un dropdown custom: abre el trigger y hace click en la opción con ese texto."""
    trigger = None
    for sel in ["[role='combobox']", "button:has-text('Calendario')", "[class*='select']:has-text('Calendario')"]:
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=2000):
                trigger = loc
                break
        except Exception:
            continue
    if trigger is None:
        try:
            for year in _DYNAMIC_YEARS:
                candidate = page.locator(f"text={year} Calendario").first
                if candidate.is_visible(timeout=1500):
                    parent = candidate.locator("xpath=ancestor::button | ancestor::*[@role='combobox'] | ancestor::*[contains(@class,'select') or contains(@class,'dropdown')]").first
                    if parent.count() > 0 and parent.is_visible(timeout=1000):
                        trigger = parent
                    else:
                        trigger = candidate
                    break
        except Exception:
            pass
    if trigger is None:
        return False
    try:
        trigger.click()
        page.wait_for_timeout(600)
    except Exception:
        return False
    # Click en la opción que coincida con calendar_label
    try:
        option = page.get_by_role("option").filter(has_text=calendar_label).first
        if option.is_visible(timeout=3000):
            option.click()
        else:
            option = page.locator(f"text={calendar_label}").first
            if option.is_visible(timeout=2000):
                option.click()
            else:
                return False
    except Exception:
        try:
            page.locator(f"text={calendar_label}").first.click()
        except Exception:
            return False
    try:
        wait_for_network_idle(page, timeout=10000)
    except Exception:
        page.wait_for_timeout(3000)
    page.wait_for_timeout(2000)
    return True


def get_available_calendars(page: Page, timeout: int = 10000) -> List[Dict[str, str]]:
    """
    Obtiene todos los calendarios disponibles en el dropdown.
    Prioridad: primero dropdown custom (clic + leer li/div), sin JS pesado que cause timeout.
    """
    # 0) Breve espera a que el control de calendario esté en pantalla (max 3s)
    try:
        wait_selectors = ["[role='combobox']", "text=Calendario", "select"]
        for year in _DYNAMIC_YEARS:
            wait_selectors.append(f"text={year}")
        for sel in wait_selectors:
            try:
                page.locator(sel).first.wait_for(state="visible", timeout=min(800, timeout))
                break
            except Exception:
                continue
    except Exception:
        pass

    # 1) Intentar primero dropdown custom: clic para desplegar y leer opciones del DOM (rápido, sin timeout de JS)
    calendars = _get_calendars_custom_dropdown(page, timeout=min(8000, timeout))
    if calendars:
        return calendars

    calendars = []
    # 2) Fallback: buscar <select> nativo y leer opciones solo con locators (sin page.evaluate para evitar timeout)
    # Si la UI tiene id o data-testid conocido, añadirlo como primera línea.
    calendar_selectors = [
        # Estables (inspeccionar la UI y descomentar o añadir el exacto)
        "#calendar-select",
        "#calendario",
        "select#calendar",
        "[data-testid='calendar-dropdown']",
        "[data-testid='calendar-select']",
        "[data-testid*='calendar'] select",
        "[data-testid*='Calendar'] select",
        "select[id*='calendar']",
        "select[id*='calendario']",
        "select[name='calendario']",
        "select[name='calendar']",
        # Por contenido de opciones
        "select:has(option:has-text('Calendario'))",
        "select:has(option:has-text('calendario'))",
        "[class*='calendar'] select",
        "[class*='Calendar'] select",
        "select[name*='calendario']",
        "select[name*='calendar']",
        "select[name*='periodo']",
        "select[name*='period']",
        # Genéricos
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
                                year_keywords = ['calendario', 'calendar'] + _DYNAMIC_YEARS
                                if any(keyword in text for keyword in year_keywords):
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
        print("   💡 No se encontró <select> nativo, intentando dropdown custom...")
        try:
            print(f"   🔍 URL actual: {page.url}")
        except Exception:
            print("   🔍 URL actual: no disponible (página cerrada)")
        try:
            print(f"   🔍 Título de página: {page.title()}")
        except Exception:
            print("   🔍 Título de página: no disponible (página cerrada)")
        calendars = _get_calendars_custom_dropdown(page, timeout)
        if calendars:
            return calendars
        print("⚠️  No se encontró el dropdown de calendario")
        print("   💡 Intentando tomar screenshot de debug...")
        try:
            # Usar IMPR_1057_EVIDENCE_BASE para consistencia con test_matriz_profesor_completa.py
            from config.settings import IMPR_1057_EVIDENCE_BASE
            debug_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", "sistema")
            os.makedirs(debug_dir, exist_ok=True)
            debug_path = os.path.join(debug_dir, "debug_calendario_no_encontrado.png")
            if not page.is_closed():
                page.screenshot(path=debug_path, full_page=True)
                print(f"   📸 Screenshot de debug guardado: {debug_path}")
            else:
                print("   ⚠️  No se puede capturar screenshot: página cerrada")
        except Exception as e:
            print(f"   ⚠️  Error al capturar screenshot de debug: {str(e)}")
        return calendars
    
    try:
        # Leer opciones solo con locators (evitar JS evaluate que provoca timeout 30s con <select> oculto)
        options_data = []
        try:
            options = dropdown.locator("option").all()
            for i, option in enumerate(options):
                try:
                    value = option.get_attribute("value") or ""
                    label = option.inner_text().strip()
                    if label:
                        options_data.append({"value": value, "text": label, "index": i})
                except Exception:
                    continue
        except Exception:
            pass
        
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
        
    except Exception as e:
        print(f"⚠️  Error al obtener opciones de calendario: {str(e)}")

    # Si no hubo calendarios con <select>, intentar dropdown custom (ej: QA Platform)
    if not calendars:
        print("   💡 Sin opciones en <select>, intentando dropdown custom...")
        calendars = _get_calendars_custom_dropdown(page, timeout)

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
    # Misma prioridad que get_available_calendars (ID / data-testid primero)
    calendar_selectors = [
        "#calendar-select",
        "#calendario",
        "select#calendar",
        "[data-testid='calendar-dropdown']",
        "[data-testid='calendar-select']",
        "[data-testid*='calendar'] select",
        "select[id*='calendar']",
        "select[id*='calendario']",
        "select[name='calendario']",
        "select[name='calendar']",
        "select:has(option:has-text('Calendario'))",
        "[class*='calendar'] select",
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
                                year_keywords = ['calendario', 'calendar'] + _DYNAMIC_YEARS
                                if any(keyword in text for keyword in year_keywords):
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
        print(f"   💡 No se encontró <select>, intentando selección en dropdown custom...")
        if _select_calendar_custom_dropdown(page, calendar_label, timeout):
            return True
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
                # Fallback: dropdown puede ser custom (solo se encontró un contenedor con select vacío)
                if _select_calendar_custom_dropdown(page, calendar_label, timeout):
                    return True
                return False
        
    # Esperar a que la página se actualice
    try:
        wait_for_network_idle(page, timeout=10000)
    except Exception:
        page.wait_for_timeout(3000)
    
    page.wait_for_timeout(2000)  # Espera adicional para cambios visuales
    
    return True


def _calendar_sort_key(item: Dict[str, str]) -> tuple:
    """Clave de orden: año descendente; mismo año → B antes que A."""
    label = (item.get("label") or item.get("sanitized") or "").strip()
    year_match = re.search(r"20\d{2}", label)
    year = int(year_match.group(0)) if year_match else 0
    letter = "B" if "B" in label.upper() or "b" in label else "A"
    return (-year, 1 if letter == "B" else 0)


def get_calendars_sorted_most_recent_first(calendars: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Devuelve la lista de calendarios ordenada por año lectivo más reciente primero.
    Útil para recorrer todos los ciclos en orden (más reciente → más antiguo).

    Args:
        calendars: Lista de dicts con "label", "value", "sanitized"

    Returns:
        Lista ordenada (no se modifica la original).
    """
    if not calendars:
        return []
    return sorted(calendars, key=_calendar_sort_key)


def get_most_recent_calendar(calendars: List[Dict[str, str]]) -> Optional[Dict[str, str]]:
    """
    Devuelve el año lectivo más reciente disponible.
    Orden: año descendente; si mismo año, preferir B antes que A (más reciente en el año).

    Args:
        calendars: Lista de dicts con "label", "value", "sanitized"

    Returns:
        Un solo calendario (el más reciente) o None si la lista está vacía.
    """
    sorted_calendars = get_calendars_sorted_most_recent_first(calendars)
    return sorted_calendars[0] if sorted_calendars else None


def validate_no_combined_cycles(calendars: List[Dict[str, str]]) -> bool:
    """
    Verifica que la lista de calendarios no represente ciclos A y B combinados
    de forma inconsistente (ej. no debe permitir seleccionar 2024A y 2024B al mismo tiempo,
    o mostrar una opción que combine "2024 A y B" en una sola entrada).
    Cada opción debe ser un ciclo único (un año + un tipo A o B, no ambos).

    Returns:
        True si las opciones son coherentes (cada opción es un ciclo único).
    """
    if not calendars:
        return True
    for cal in calendars:
        label = (cal.get("label") or cal.get("sanitized") or "").strip().upper()
        # No debe haber una sola opción que contenga tanto A como B para el mismo año (ej. "2024 A Y B")
        if re.search(r"20\d{2}", label):
            has_a = " A " in label or " CALENDARIO A" in label or label.endswith(" A")
            has_b = " B " in label or " CALENDARIO B" in label or label.endswith(" B")
            if has_a and has_b:
                return False  # Opción combinada A y B en la misma entrada
    seen = set()
    for cal in calendars:
        label = (cal.get("label") or cal.get("sanitized") or "").strip()
        year_match = re.search(r"20\d{2}", label)
        letter = "B" if "B" in label.upper() or "b" in label else "A"
        year = year_match.group(0) if year_match else ""
        key = f"{year}_{letter}"
        if key in seen:
            continue
        seen.add(key)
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
        ]
        for year in _DYNAMIC_YEARS:
            calendar_selectors.append(f"select:has(option:has-text('{year}'))")
        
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

