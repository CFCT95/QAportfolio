"""
Clase base con métodos comunes para interactuar con las páginas
Todos los page objects heredan de esta clase para tener acceso a funciones básicas
"""
import re
import os
from playwright.sync_api import Page, expect

from config.settings import TIMEOUT, SCREENSHOTS_DIR, SHORT_WAIT, MEDIUM_WAIT, get_screenshot_folder_name


def _sanitize_dir_name(name: str, max_len: int = 50) -> str:
    """Sanitiza un nombre para usarlo como directorio o archivo."""
    if not name:
        return ""
    clean = re.sub(r"[^\w\s-]", "", str(name))
    clean = clean.replace(" ", "_").replace("/", "_").replace("\\", "_").strip()
    return clean[:max_len] if clean else ""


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
        # Siempre bajo config.settings.SCREENSHOTS_DIR; estructura [usuario]/[calendario_o_sistema]
        self._screenshot_dir = SCREENSHOTS_DIR
        self._screenshot_subdirs = []  # Compatibilidad con tests que usan set_screenshot_dir + subdirs
        self._screenshot_context = None  # (usuario, calendario_o_sistema) preferido
        self._evidence_base_override = None  # Opcional: base para ticket IMPR-1057 (evidencias/IMPR-1057)

    def set_screenshot_context(self, usuario: str, calendario_o_sistema: str = "sistema"):
        """
        Establece el contexto de screenshots según la jerarquía obligatoria.
        Ruta final: SCREENSHOTS_DIR / [nombre_carpeta] / [calendario_o_sistema] / [nombre].png
        El nombre de carpeta se resuelve con get_screenshot_folder_name (ej. cristian → profesor).

        Args:
            usuario: Identificador de usuario (user_key; ej. cristian, rector_torres).
            calendario_o_sistema: Subcarpeta "sistema" o nombre de calendario.
        """
        folder_name = get_screenshot_folder_name(usuario) or usuario
        usuario_clean = _sanitize_dir_name(folder_name)
        cal_clean = _sanitize_dir_name(calendario_o_sistema) or "sistema"
        self._screenshot_context = (usuario_clean, cal_clean)

    def set_screenshot_dir(self, directory: str):
        """
        Establece el directorio base para screenshots (compatibilidad).
        Debe ser una ruta bajo config.settings.SCREENSHOTS_DIR (ej. SCREENSHOTS_DIR / user_key).

        Args:
            directory: Ruta bajo SCREENSHOTS_DIR (ej. os.path.join(SCREENSHOTS_DIR, user_key))
        """
        self._screenshot_dir = directory
        self._screenshot_context = None  # Desactivar context para usar dir + subdirs
        os.makedirs(directory, exist_ok=True)

    def set_screenshot_subdirs(self, subdirs: list):
        """
        Establece subdirectorios (compatibilidad). Ej.: [calendario] o ["sistema"].

        Args:
            subdirs: Lista de nombres (ej. [calendario_sanitized] o ["sistema"])
        """
        self._screenshot_subdirs = subdirs if isinstance(subdirs, list) else []

    def set_evidence_base_override(self, base_path: str):
        """
        Override de la base para evidencias (ej. ticket IMPR-1057: evidencias/IMPR-1057).
        La ruta final será base_path / [usuario] / [calendario_o_sistema] / [nombre].png
        """
        self._evidence_base_override = base_path

    def get_screenshot_path(self, filename: str, subdir: str = "sistema") -> str:
        """
        Devuelve la ruta absoluta donde se guardaría un screenshot (siempre absoluta desde raíz del proyecto).
        Estructura: evidencias/IMPR-1057/profesor/[ciclo]/ cuando hay override activo.
        """
        base_dir = getattr(self, "_evidence_base_override", None) or SCREENSHOTS_DIR
        if base_dir and not os.path.isabs(base_dir):
            base_dir = os.path.abspath(base_dir)
        if getattr(self, "_evidence_base_override", None):
            usuario = "profesor"
            calendario_o_sistema = getattr(self, "_screenshot_context", (None, subdir))[1] or subdir
        elif getattr(self, "_screenshot_context", None):
            usuario, calendario_o_sistema = self._screenshot_context
        else:
            usuario, calendario_o_sistema = "sistema", subdir
        dir_path = os.path.join(base_dir, usuario, calendario_o_sistema)
        name = _sanitize_dir_name(filename) or "screenshot"
        if not name.endswith(".png"):
            name = f"{name}.png"
        return os.path.join(dir_path, name)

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
                raise Exception(
                    "No se puede navegar: página o contexto cerrado. URL: {}. "
                    "Solución: ejecute ./RUN_ME_FIRST.sh (login manual) para regenerar auth.json, "
                    "o pruebe con HEADLESS=false.".format(url)
                )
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
        Toma un screenshot respetando SCREENSHOTS_DIR y la jerarquía [usuario]/[calendario_o_sistema].

        - Path: siempre bajo config.settings.SCREENSHOTS_DIR.
        - Estructura: SCREENSHOTS_DIR / [usuario] / [calendario_o_sistema] / [nombre].png
        - NUNCA guardar en la raíz de screenshots.

        Args:
            filename: Nombre del archivo (sin extensión .png, se agrega automáticamente). Máx. 50 caracteres.
            force_sistema_dir: Si True, usa "sistema" como segundo nivel cuando se usa dir+subdirs.

        Returns:
            Ruta del screenshot o None si falla.
        """
        try:
            base_dir = getattr(self, "_evidence_base_override", None) or SCREENSHOTS_DIR
            if base_dir and not os.path.isabs(base_dir):
                base_dir = os.path.abspath(base_dir)
            # Preferir contexto explícito (bajo base_dir: SCREENSHOTS_DIR o evidencias/IMPR-1057)
            if getattr(self, "_screenshot_context", None):
                usuario, calendario_o_sistema = self._screenshot_context
                screenshot_dir = os.path.join(base_dir, usuario, calendario_o_sistema)
            else:
                # Compatibilidad: directorio + subdirs (debe haberse construido desde SCREENSHOTS_DIR)
                screenshot_dir = getattr(self, "_screenshot_dir", base_dir)
                subdirs = getattr(self, "_screenshot_subdirs", [])
                if force_sistema_dir or not subdirs:
                    subdirs = ["sistema"]
                for subdir in subdirs:
                    if subdir:
                        subdir_clean = _sanitize_dir_name(subdir)
                        if subdir_clean:
                            screenshot_dir = os.path.join(screenshot_dir, subdir_clean)

            os.makedirs(screenshot_dir, exist_ok=True)

            filename_clean = _sanitize_dir_name(filename) or "screenshot"
            if not filename_clean.endswith(".png"):
                filename_clean = f"{filename_clean}.png"

            screenshot_path = os.path.join(screenshot_dir, filename_clean)
            if self.page.is_closed():
                return None
            self.page.screenshot(path=screenshot_path, full_page=True)
            if os.path.exists(screenshot_path):
                return screenshot_path
            return None
        except Exception:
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

