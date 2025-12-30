"""
Page Object para las páginas de Backoffice
Basado en la estructura real de la UI de Backoffice
"""
from playwright.sync_api import Page
from pages.base_page import BasePage
from config.settings import BACKOFFICE_URL, BACKOFFICE_LOGIN_URL, BACKOFFICE_URLS, SCREENSHOT_WAIT, SHORT_WAIT, LONG_WAIT
from utils.helpers import wait_for_network_idle


class BackofficePage(BasePage):
    """
    Página de Backoffice de la plataforma iM-PROVE
    """
    
    # Selectores basados en la estructura real de la UI
    # Título de Backoffice
    BACKOFFICE_TITLE = "h2.brand-text:has-text('Back-Office')"
    
    # Menú de navegación
    SCHOOLS_LINK = "span.menu-item:has-text('Colegios'), a[href*='MaintainerSchools']"
    SCHEDULES_LINK = "span.menu-item:has-text('Planificaciones')"
    USERS_LINK = "span.menu-item:has-text('Usuarios backoffice')"
    
    # Menú de Evaluaciones
    EVALUATIONS_ALL_LINK = "a[href='/MaintainerEvaluations'] span.menu-item:has-text('Todas'), span.menu-item:has-text('Todas')"
    EVALUATIONS_ORDER_LINK = "span.menu-item:has-text('Ordenar')"
    EVALUATIONS_CONTEXTS_LINK = "span.menu-item:has-text('Contextos')"
    EVALUATIONS_ITEMS_LINK = "span.menu-item:has-text('Items')"
    
    def __init__(self, page: Page):
        """
        Inicializa la página de Backoffice
        
        Args:
            page: Objeto page de Playwright
        """
        super().__init__(page)
        self.page = page
    
    def navigate(self, base_url: str = None, take_screenshot: bool = True):
        """
        Navega a la página principal de Backoffice
        
        Args:
            base_url: URL base a usar (opcional, por defecto usa BACKOFFICE_URL)
            take_screenshot: Si True, toma screenshot después de navegar
        """
        if base_url is None:
            base_url = BACKOFFICE_URL
        
        self.navigate_to(base_url, take_screenshot=take_screenshot, screenshot_name="backoffice_principal")
        wait_for_network_idle(self.page)
    
    def navigate_to_section(self, section_name: str, base_url: str = None, take_screenshot: bool = True):
        """
        Navega a una sección específica de Backoffice
        
        Args:
            section_name: Nombre de la sección (key de BACKOFFICE_URLS)
            base_url: URL base (opcional)
            take_screenshot: Si True, toma screenshot después de navegar
        """
        from config.settings import BACKOFFICE_URLS
        
        if section_name not in BACKOFFICE_URLS:
            raise ValueError(f"Sección '{section_name}' no existe. Opciones: {list(BACKOFFICE_URLS.keys())}")
        
        url = BACKOFFICE_URLS[section_name]
        if base_url:
            url = url.replace(BACKOFFICE_URL, base_url)
        
        screenshot_name = f"backoffice_{section_name}"[:40]  # Limitar a 40 caracteres
        self.navigate_to(url, take_screenshot=take_screenshot, screenshot_name=screenshot_name)
        wait_for_network_idle(self.page)
        
        # Asegurar screenshot adicional después de que la página cargue completamente
        if take_screenshot:
            try:
                # Esperar a que la página esté completamente cargada
                try:
                    self.page.wait_for_load_state("networkidle", timeout=20000)
                except Exception:
                    try:
                        self.page.wait_for_load_state("load", timeout=15000)
                    except Exception:
                        pass
                
                # Esperar a que elementos de contenido estén visibles (tablas, listas, etc.)
                # Estos elementos indican que la página realmente cargó su contenido
                content_selectors = [
                    "table tbody tr",  # Filas de tabla (contenido real)
                    "table tbody td",  # Celdas de tabla
                    ".mdc-data-table tbody tr",  # Material Design table rows
                    "[class*='table'] tbody tr",  # Cualquier tabla con filas
                    "table",  # Tabla en general
                    ".mdc-data-table",  # Material Design tables
                    "[class*='data-table']",  # Tablas de datos
                    "tbody",  # Cuerpo de tabla
                ]
                
                content_loaded = False
                for selector in content_selectors:
                    try:
                        element = self.page.locator(selector).first
                        if element.count() > 0:
                            # Esperar a que el elemento esté visible y tenga contenido
                            element.wait_for(state="visible", timeout=10000)
                            # Verificar que realmente tiene contenido (no está vacío)
                            if element.count() > 0:
                                content_loaded = True
                                break
                    except Exception:
                        continue
                
                # Si no encontramos contenido de tabla, esperar a otros elementos
                if not content_loaded:
                    fallback_selectors = [
                        "main",  # Contenido principal
                        ".main-content",  # Contenido principal
                        "[role='main']",  # ARIA main
                        "article",  # Artículo
                        ".content",  # Contenido
                    ]
                    for selector in fallback_selectors:
                        try:
                            element = self.page.locator(selector).first
                            if element.count() > 0:
                                element.wait_for(state="visible", timeout=5000)
                                break
                        except Exception:
                            continue
                
                # Esperar un momento adicional para que cualquier animación termine
                self.page.wait_for_timeout(LONG_WAIT)
                
                # Tomar screenshot del módulo completamente cargado
                self.take_screenshot(f"modulo_{section_name}_cargado")
            except Exception:
                pass  # No fallar si no se puede tomar screenshot
    
    def _click_menu_item(self, selectors: list, screenshot_name: str = None, take_screenshot: bool = True):
        """
        Método helper para hacer click en elementos del menú con manejo robusto
        
        Args:
            selectors: Lista de selectores a intentar
            screenshot_name: Nombre para el screenshot (opcional)
            take_screenshot: Si True, toma screenshot después de navegar
        """
        # Primero esperar a que la página esté lista
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:
            pass
        
        # Esperar un momento para que el menú esté visible
        self.page.wait_for_timeout(2000)
        
        clicked = False
        
        # Estrategia 1: Buscar por selector directo
        for selector in selectors:
            try:
                element = self.page.locator(selector).first
                if element.count() > 0:
                    try:
                        element.wait_for(state="visible", timeout=5000)
                    except Exception:
                        pass
                    
                    if element.is_visible(timeout=3000):
                        if "span" in selector or "menu-item" in selector:
                            # Buscar el elemento padre clickeable
                            parent = element.locator("..")
                            if parent.count() > 0:
                                parent_tag = parent.evaluate("el => el.tagName.toLowerCase()")
                                if parent_tag in ['a', 'button'] or parent.get_attribute('onclick'):
                                    parent.click()
                                    clicked = True
                                else:
                                    # Buscar ancestro clickeable
                                    ancestor = element.locator("xpath=ancestor::a | ancestor::button | ancestor::*[@onclick]").first
                                    if ancestor.count() > 0:
                                        ancestor.click()
                                        clicked = True
                                    else:
                                        element.click()
                                        clicked = True
                            else:
                                element.click()
                                clicked = True
                        else:
                            element.click()
                            clicked = True
                        
                        if clicked:
                            wait_for_network_idle(self.page, timeout=15000)
                            
                            # SIEMPRE tomar screenshot después de navegar
                            if take_screenshot:
                                try:
                                    # Esperar a que la página esté completamente cargada
                                    try:
                                        self.page.wait_for_load_state("networkidle", timeout=20000)
                                    except Exception:
                                        try:
                                            self.page.wait_for_load_state("load", timeout=15000)
                                        except Exception:
                                            pass
                                    
                                    # Esperar adicional para contenido dinámico
                                    self.page.wait_for_timeout(5000)
                                    
                                    # Verificar que hay contenido antes de screenshot
                                    page_content = self.page.content()
                                    if len(page_content) > 1000:
                                        # TOMAR SCREENSHOT DENTRO DE LA SECCIÓN - SIEMPRE
                                        screenshot_name_final = screenshot_name or "seccion_navegada"
                                        print(f"📸 Tomando screenshot DENTRO de la sección: {screenshot_name_final}")
                                        screenshot_path = self.take_screenshot(screenshot_name_final)
                                        
                                        if screenshot_path:
                                            print(f"✅ Screenshot guardado: {screenshot_name_final}.png")
                                        
                                        # Esperar un momento más y tomar otro screenshot para asegurar
                                        self.page.wait_for_timeout(3000)
                                        screenshot_path_2 = self.take_screenshot(f"{screenshot_name_final}_dentro")
                                        
                                        if screenshot_path_2:
                                            print(f"✅ Screenshot adicional guardado: {screenshot_name_final}_dentro.png")
                                    else:
                                        print(f"⚠️  Contenido limitado, tomando screenshot de todas formas...")
                                        self.take_screenshot(screenshot_name_final or "seccion_contenido_limite")
                                except Exception as e:
                                    print(f"⚠️  Error al tomar screenshot en navegación: {str(e)}")
                                    # Intentar screenshot de emergencia
                                    try:
                                        self.take_screenshot(f"{screenshot_name or 'error'}_emergencia")
                                    except Exception:
                                        pass
                            return
            except Exception:
                continue
        
        # Estrategia 2: Buscar por texto extraído
        if not clicked:
            for selector in selectors:
                try:
                    if "has-text" in selector:
                        import re
                        text_match = re.search(r"has-text\('([^']+)'\)", selector)
                        if text_match:
                            text = text_match.group(1)
                            text_element = self.page.locator(f"text={text}").first
                            if text_element.count() > 0:
                                try:
                                    text_element.wait_for(state="visible", timeout=5000)
                                except Exception:
                                    pass
                                
                                if text_element.is_visible(timeout=3000):
                                    clickable = text_element.locator("xpath=ancestor::a | ancestor::button | ancestor::*[@onclick] | ancestor::*[@role='button']").first
                                    if clickable.count() > 0:
                                        clickable.click()
                                    else:
                                        text_element.click()
                                    
                                    wait_for_network_idle(self.page, timeout=15000)
                                    
                                    # SIEMPRE tomar screenshot después de navegar
                                    if take_screenshot:
                                        try:
                                            self.page.wait_for_load_state("networkidle", timeout=20000)
                                            self.page.wait_for_timeout(5000)
                                            
                                            # Verificar contenido
                                            page_content = self.page.content()
                                            if len(page_content) > 1000:
                                                screenshot_name_final = screenshot_name or "seccion_navegada"
                                                print(f"📸 Tomando screenshot DENTRO de la sección (estrategia 2): {screenshot_name_final}")
                                                screenshot_path = self.take_screenshot(screenshot_name_final)
                                                
                                                if screenshot_path:
                                                    print(f"✅ Screenshot guardado: {screenshot_name_final}.png")
                                                
                                                self.page.wait_for_timeout(3000)
                                                screenshot_path_2 = self.take_screenshot(f"{screenshot_name_final}_dentro")
                                                
                                                if screenshot_path_2:
                                                    print(f"✅ Screenshot adicional guardado: {screenshot_name_final}_dentro.png")
                                            else:
                                                print(f"⚠️  Contenido limitado, tomando screenshot de todas formas...")
                                                self.take_screenshot(screenshot_name_final or "seccion_contenido_limite")
                                        except Exception as e:
                                            print(f"⚠️  Error al tomar screenshot: {str(e)}")
                                            try:
                                                self.take_screenshot(f"{screenshot_name or 'error'}_emergencia")
                                            except Exception:
                                                pass
                                    return
                except Exception:
                    continue
        
        # SIEMPRE tomar screenshot de la página actual si no se encontró el elemento
        if take_screenshot:
            try:
                self.page.wait_for_timeout(2000)
                screenshot_name_final = screenshot_name or "error_no_encontrado"
                print(f"📸 Tomando screenshot de error: {screenshot_name_final}_intento")
                self.take_screenshot(f"{screenshot_name_final}_intento")
                # Tomar otro screenshot después de un momento
                self.page.wait_for_timeout(2000)
                self.take_screenshot(f"{screenshot_name_final}_error")
            except Exception as e:
                print(f"❌ Error crítico al tomar screenshot de error: {str(e)}")
        
        # NO lanzar excepción - solo registrar el problema
        print(f"⚠️  No se pudo encontrar el elemento con selectores: {selectors}")
        print(f"💡 Screenshots de error tomados para debug")
    
    def click_schools(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Colegios"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Colegios')",
            "a[href*='MaintainerSchools']",
            "text=Colegios"
        ]
        self._click_menu_item(selectors, "backoffice_schools", take_screenshot)
    
    def click_schedules(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Planificaciones"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Planificaciones')",
            "text=Planificaciones"
        ]
        self._click_menu_item(selectors, "backoffice_schedules", take_screenshot)
    
    def click_users(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Usuarios backoffice"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Usuarios backoffice')",
            "text=Usuarios backoffice"
        ]
        self._click_menu_item(selectors, "backoffice_users", take_screenshot)
    
    def click_evaluations_all(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Todas" (Evaluaciones)
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "a[href='/MaintainerEvaluations']",
            "a[href='/MaintainerEvaluations'] span.menu-item:has-text('Todas')",
            "span.menu-item:has-text('Todas')"
        ]
        self._click_menu_item(selectors, "backoffice_evaluations", take_screenshot)
    
    def click_evaluations_order(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Ordenar" (Evaluaciones)
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Ordenar')",
            "text=Ordenar"
        ]
        self._click_menu_item(selectors, "backoffice_evaluations_order", take_screenshot)
    
    def click_evaluations_contexts(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Contextos" (Evaluaciones)
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Contextos')",
            "text=Contextos"
        ]
        self._click_menu_item(selectors, "backoffice_contexts", take_screenshot)
    
    def click_evaluations_items(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Items" (Evaluaciones)
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Items')",
            "text=Items"
        ]
        self._click_menu_item(selectors, "backoffice_items", take_screenshot)
    
    def is_backoffice_title_visible(self) -> bool:
        """
        Verifica si el título de Backoffice es visible
        
        Returns:
            True si es visible, False en caso contrario
        """
        return self.is_visible(self.BACKOFFICE_TITLE, timeout=5000)
    
    def wait_for_page_to_load(self, timeout: int = 30000):
        """
        Espera a que la página cargue completamente
        
        Args:
            timeout: Timeout en milisegundos
        """
        wait_for_network_idle(self.page, timeout=timeout)

