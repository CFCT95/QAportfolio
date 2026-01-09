"""
Clase base con métodos comunes para interactuar con las páginas
Todos los page objects heredan de esta clase para tener acceso a funciones básicas
"""
from playwright.sync_api import Page, expect
from config.settings import TIMEOUT, SCREENSHOTS_DIR, SHORT_WAIT, MEDIUM_WAIT
import os


class BasePage:
    """
    Clase base que contiene métodos comunes para todas las páginas
    """
    
    def __init__(self, page: Page):
        """
        Inicializa la página base
        
        Args:
            page: Objeto page de Playwright
        """
        self.page = page
        self.timeout = TIMEOUT
        self._screenshot_dir = SCREENSHOTS_DIR  # Directorio por defecto
        self._screenshot_subdirs = []  # Subdirectorios (ej: [usuario, calendario])
    
    def set_screenshot_dir(self, directory: str):
        """
        Establece el directorio personalizado para screenshots
        
        Args:
            directory: Ruta del directorio para screenshots
        """
        self._screenshot_dir = directory
        os.makedirs(directory, exist_ok=True)
    
    def set_screenshot_subdirs(self, subdirs: list):
        """
        Establece subdirectorios para organizar screenshots jerárquicamente
        Ejemplo: [usuario, calendario] -> reports/screenshots/usuario/calendario/
        
        Args:
            subdirs: Lista de nombres de subdirectorios
        """
        self._screenshot_subdirs = subdirs if isinstance(subdirs, list) else []
    
    def _wait_for_page_load(self, timeout_networkidle: int = 15000, timeout_load: int = 10000, timeout_dom: int = 5000):
        """
        Helper method para esperar a que la página cargue con múltiples estrategias
        
        Args:
            timeout_networkidle: Timeout para networkidle
            timeout_load: Timeout para load
            timeout_dom: Timeout para domcontentloaded
        """
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout_networkidle)
        except Exception:
            try:
                self.page.wait_for_load_state("load", timeout=timeout_load)
            except Exception:
                try:
                    self.page.wait_for_load_state("domcontentloaded", timeout=timeout_dom)
                except Exception:
                    self.page.wait_for_timeout(MEDIUM_WAIT)
    
    def navigate_to(self, url: str, take_screenshot: bool = True, screenshot_name: str = None, wait_for_selector: str = None):
        """
        Navega a una URL específica con manejo robusto de errores
        
        Args:
            url: URL a la que navegar
            take_screenshot: Si True, toma screenshot después de navegar
            screenshot_name: Nombre personalizado para el screenshot (opcional)
            wait_for_selector: Selector CSS a esperar antes de tomar screenshot (opcional)
        """
        try:
            self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
            
            # Esperar a que la página cargue completamente usando helper
            self._wait_for_page_load()
            
            # Si se especifica un selector, esperar a que esté visible
            if wait_for_selector:
                try:
                    self.page.wait_for_selector(wait_for_selector, state="visible", timeout=10000)
                except Exception:
                    # Si el selector no aparece, esperar un poco más
                    self.page.wait_for_timeout(MEDIUM_WAIT)
            
            # Esperar un momento adicional para que cualquier contenido dinámico cargue
            self.page.wait_for_timeout(MEDIUM_WAIT)
            
            # Tomar screenshot después de navegar
            if take_screenshot:
                try:
                    if screenshot_name:
                        self.take_screenshot(screenshot_name)
                    else:
                        # Generar nombre automático basado en la URL
                        url_clean = url.split("/")[-1] or url.split("/")[-2]
                        url_clean = url_clean.replace("?", "_").replace("&", "_").replace("=", "_")[:30]
                        self.take_screenshot(f"pagina_{url_clean}")
                except Exception:
                    pass  # No fallar si no se puede tomar screenshot
        except Exception as e:
            # Si la página está cerrada, no podemos navegar
            if "closed" in str(e).lower() or "target" in str(e).lower():
                raise Exception(f"No se puede navegar: página o contexto cerrado. URL: {url}")
            raise
    
    def click(self, selector: str, timeout: int = None):
        """
        Hace click en un elemento
        
        Args:
            selector: Selector del elemento
            timeout: Timeout personalizado (opcional)
        """
        timeout = timeout or self.timeout
        self.page.click(selector, timeout=timeout)
    
    def fill(self, selector: str, text: str, timeout: int = None):
        """
        Llena un campo de texto
        
        Args:
            selector: Selector del campo
            text: Texto a ingresar
            timeout: Timeout personalizado (opcional)
        """
        timeout = timeout or self.timeout
        self.page.fill(selector, text, timeout=timeout)
    
    def get_text(self, selector: str, timeout: int = None) -> str:
        """
        Obtiene el texto de un elemento
        
        Args:
            selector: Selector del elemento
            timeout: Timeout personalizado (opcional)
        
        Returns:
            Texto del elemento
        """
        timeout = timeout or self.timeout
        return self.page.locator(selector).inner_text(timeout=timeout)
    
    def is_visible(self, selector: str, timeout: int = None) -> bool:
        """
        Verifica si un elemento es visible
        
        Args:
            selector: Selector del elemento
            timeout: Timeout personalizado (opcional)
        
        Returns:
            True si es visible, False en caso contrario
        """
        timeout = timeout or self.timeout
        try:
            element = self.page.locator(selector).first
            return element.is_visible(timeout=timeout)
        except Exception:
            return False
    
    def wait_for_element(self, selector: str, timeout: int = None):
        """
        Espera a que un elemento esté presente
        
        Args:
            selector: Selector del elemento
            timeout: Timeout personalizado (opcional)
        """
        timeout = timeout or self.timeout
        self.page.locator(selector).wait_for(state="visible", timeout=timeout)
    
    def select_option(self, selector: str, value: str, timeout: int = None):
        """
        Selecciona una opción de un dropdown
        
        Args:
            selector: Selector del dropdown
            value: Valor a seleccionar
            timeout: Timeout personalizado (opcional)
        """
        timeout = timeout or self.timeout
        self.page.select_option(selector, value, timeout=timeout)
    
    def take_screenshot(self, filename: str, force_sistema_dir: bool = False):
        """
        Toma un screenshot con nombre corto y claro
        Soporta estructura jerárquica estricta: [prueba]/screenshots/[usuario]/[calendario]/[modulo].png
        
        REGLA DE ORO: 
        - Si hay calendario activo: [usuario]/[calendario]/[modulo].png
        - Si NO hay calendario activo: [usuario]/sistema/[tipo].png
        - NUNCA en la raíz de screenshots
        
        Args:
            filename: Nombre del archivo (sin extensión .png, se agrega automáticamente)
                     Se limita a 50 caracteres para mantener nombres cortos
            force_sistema_dir: Si True, fuerza guardar en [usuario]/sistema/ (para CAPTCHA, debug, etc.)
        
        Returns:
            Ruta del screenshot o None si falla
        """
        try:
            # Usar directorio personalizado si está configurado
            screenshot_dir = getattr(self, '_screenshot_dir', SCREENSHOTS_DIR)
            
            # Agregar subdirectorios si están configurados (estructura: [usuario]/[calendario])
            subdirs = getattr(self, '_screenshot_subdirs', [])
            
            # REGLA DE ORO: Si no hay calendario activo o se fuerza sistema, usar carpeta "sistema"
            if force_sistema_dir or not subdirs:
                # Si no hay subdirectorios (no hay calendario activo), usar carpeta "sistema"
                # Esto es para capturas especiales: CAPTCHA, debug, login, etc.
                subdirs = ["sistema"]
            
            if subdirs:
                # Sanitizar nombres de subdirectorios
                sanitized_subdirs = []
                for subdir in subdirs:
                    if subdir:
                        # Limpiar y sanitizar nombre de carpeta
                        import re
                        clean_subdir = re.sub(r'[^\w\s-]', '', str(subdir))  # Solo alfanuméricos, espacios y guiones
                        clean_subdir = clean_subdir.replace(" ", "_").replace("/", "_").replace("\\", "_")
                        clean_subdir = clean_subdir[:50]  # Limitar longitud
                        if clean_subdir:  # Solo agregar si no está vacío
                            sanitized_subdirs.append(clean_subdir)
                
                # Construir ruta completa con subdirectorios
                for subdir in sanitized_subdirs:
                    screenshot_dir = os.path.join(screenshot_dir, subdir)
            
            # Asegurar que el directorio existe (crear todas las carpetas necesarias)
            os.makedirs(screenshot_dir, exist_ok=True)
            print(f"📁 Directorio de screenshots: {screenshot_dir}")
            
            # Limpiar y limitar nombre del archivo
            filename_clean = filename.replace(" ", "_").replace("/", "_").replace("\\", "_")
            # Limitar a 50 caracteres
            if len(filename_clean) > 50:
                filename_clean = filename_clean[:50]
            
            if not filename_clean.endswith('.png'):
                filename_clean = f"{filename_clean}.png"
            
            screenshot_path = os.path.join(screenshot_dir, filename_clean)
            print(f"📸 Intentando tomar screenshot: {screenshot_path}")
            
            # Verificar que la página no esté cerrada
            if self.page.is_closed():
                print(f"❌ ERROR: Página cerrada - No se puede tomar screenshot: {filename_clean}")
                return None
            
            # Tomar screenshot
            print(f"📸 Ejecutando page.screenshot()...")
            self.page.screenshot(path=screenshot_path, full_page=True)
            print(f"✅ Screenshot tomado, verificando archivo...")
            
            # Verificar que el archivo se creó
            if os.path.exists(screenshot_path):
                file_size = os.path.getsize(screenshot_path)
                print(f"✅ Screenshot GUARDADO: {filename_clean} ({file_size} bytes) en {screenshot_path}")
                return screenshot_path
            else:
                print(f"❌ ERROR: Screenshot NO se creó - {filename_clean}")
                print(f"   Ruta esperada: {screenshot_path}")
                return None
        except Exception as e:
            # Mostrar el error para debug
            print(f"❌ ERROR CRÍTICO al tomar screenshot '{filename}': {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def wait_for_network_idle(self, timeout: int = None):
        """
        Espera a que la red esté inactiva
        """
        from utils.helpers import wait_for_network_idle as wait_network_idle
        timeout = timeout or self.timeout
        wait_network_idle(self.page, timeout)
    
    def get_current_url(self) -> str:
        """
        Obtiene la URL actual
        
        Returns:
            URL actual
        """
        return self.page.url

