"""
Manejo de la página de login de Platform
Incluye la lógica para iniciar sesión y resolver CAPTCHA cuando aparece
"""
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from pages.base_page import BasePage
from config.settings import (
    LOGIN_URL,
    HEADLESS,
    SHORT_WAIT,
    MEDIUM_WAIT,
    LONG_WAIT,
    SCREENSHOT_WAIT,
    SCREENSHOTS_DIR,
    AUTH_STATE_PATH,
    IMPR_1057_EVIDENCE_BASE,
)
import time
import os
import random
import json
_VERBOSE = os.getenv("IMPR_1057_VERBOSE", "").lower() in ("1", "true", "yes")
def _log(*args, **kwargs):
    if _VERBOSE:
        print(*args, **kwargs)
try:
    import pytest
except ImportError:
    pytest = None  # pytest no disponible (no debería pasar en entorno de pruebas)


class LoginPage(BasePage):
    """
    Página de login de la plataforma iM-PROVE
    Incluye detección y manejo de CAPTCHA
    """
    
    # Selectores de la página de login
    # Selectores actualizados con la UI real de la plataforma
    USERNAME_INPUT = "#id_username"  # Campo de usuario (ID real identificado)
    PASSWORD_INPUT = "#id_password"  # Campo de contraseña (ID real identificado)
    LOGIN_BUTTON = "button.mdc-button, button[type='submit'], button:has-text('Iniciar'), button:has-text('Login'), button:has-text('Entrar')"  # Botón de login (Material Design Components)
    ERROR_MESSAGE = ".error, .alert, [role='alert']"
    
    # Selectores para detectar CAPTCHA (comunes en diferentes sistemas)
    CAPTCHA_SELECTORS = [
        "iframe[src*='recaptcha']",  # Google reCAPTCHA iframe
        "iframe[src*='captcha']",  # Cualquier captcha iframe
        ".g-recaptcha",  # Google reCAPTCHA container
        "#recaptcha",  # ID común de reCAPTCHA
        "[data-sitekey]",  # Atributo común de reCAPTCHA
        "img[alt*='captcha']",  # Imagen de captcha
        "img[alt*='CAPTCHA']",  # Imagen de captcha (mayúsculas)
        ".captcha",  # Clase común de captcha
        "#captcha",  # ID común de captcha
        "input[name*='captcha']",  # Input de captcha
        "input[id*='captcha']",  # Input de captcha por ID
    ]
    
    # Selectores para mensajes de error de CAPTCHA
    CAPTCHA_ERROR_SELECTORS = [
        "text=/captcha/i",  # Cualquier texto que contenga "captcha"
        "text=/verificación/i",  # Texto en español
        "text=/verifica/i",  # Texto en español
        ".error:has-text('captcha')",  # Error que menciona captcha
        ".alert:has-text('captcha')",  # Alerta que menciona captcha
    ]
    
    # Modo interactivo: si CAPTCHA persiste, page.pause() (Inspector) para resolución manual
    CAPTCHA_INTERACTIVE_ENV = "IMPR_1057_CAPTCHA_INTERACTIVE"
    POST_CAPTCHA_WAIT_SEC = 120  # Espera post-interacción para desafíos visuales complejos
    DASHBOARD_VALIDATION_RETRY_SEC = 30  # Reintento de detección de dashboard antes de RuntimeError

    # Selectores para considerar "dashboard" / sesión post-login válida
    DASHBOARD_SELECTORS = [
        "nav", "main", "[role='main']", "table", ".sidebar",
        "[class*='menu']", "[class*='dashboard']", "[class*='header']",
    ]

    def __init__(self, page: Page):
        """
        Inicializa la página de login
        
        Args:
            page: Objeto page de Playwright
        """
        super().__init__(page)
        self.page = page

    def _is_target_usable(self) -> bool:
        """
        Comprueba si la página y el contexto siguen abiertos.
        Evita TargetClosedError al llamar clear_cookies() o navigate en reintentos.
        """
        try:
            if self.page.is_closed():
                return False
            # Acceder al context puede lanzar si browser/context ya están cerrados
            _ = self.page.context
            return True
        except Exception:
            return False

    def _human_delay(self, min_sec: float = 2, max_sec: float = 5):
        """Retardo aleatorio entre 2 y 5 segundos para simular comportamiento humano."""
        delay_ms = int(random.uniform(min_sec, max_sec) * 1000)
        self.page.wait_for_timeout(delay_ms)

    def _random_mouse_move(self):
        """Movimiento humano con trayectoria Bezier y velocidad variable."""
        try:
            from utils.stealth import bezier_human_mouse_move
            vp = self.page.viewport_size or {"width": 1920, "height": 1080}
            w, h = vp.get("width", 1920), vp.get("height", 1080)
            end_x = random.randint(50, max(100, w - 50))
            end_y = random.randint(50, max(100, h - 50))
            bezier_human_mouse_move(self.page, end_x, end_y, duration_base_ms=random.randint(600, 1200))
        except Exception:
            pass

    def _human_click_element(self, locator, timeout: int = 5000, pressure_min_ms: int = 50, pressure_max_ms: int = 150):
        """
        Pre-clic humano: Bezier hasta el elemento, micro-jitter, luego mouse down/up con duración de presión.
        Para CAPTCHA usar pressure_min_ms=150, pressure_max_ms=300 (simula dedo humano).
        """
        try:
            from utils.stealth import bezier_human_mouse_move, micro_jitter, human_click
            locator.wait_for(state="visible", timeout=timeout)
            box = locator.bounding_box()
            if not box:
                locator.click(timeout=timeout)
                return
            cx = int(box["x"] + box["width"] / 2)
            cy = int(box["y"] + box["height"] / 2)
            vp = self.page.viewport_size or {"width": 1920, "height": 1080}
            cx = max(0, min(vp.get("width", 1920), cx))
            cy = max(0, min(vp.get("height", 1080), cy))
            bezier_human_mouse_move(self.page, cx, cy, duration_base_ms=random.randint(400, 800))
            micro_jitter(self.page, cx, cy, radius=6, steps=4)
            human_click(self.page, cx, cy, pressure_min_ms=pressure_min_ms, pressure_max_ms=pressure_max_ms)
        except Exception:
            try:
                locator.click(timeout=timeout)
            except Exception:
                pass

    def _write_debug_login_failure_report(self, login_url: str, username: str):
        """Genera reporte detallado para debug técnico cuando fallan 3 intentos automáticos."""
        try:
            debug_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", "sistema")
            os.makedirs(debug_dir, exist_ok=True)
            ts = time.strftime("%Y%m%d_%H%M%S")
            path = os.path.join(debug_dir, "debug_login_failure_{}.json".format(ts))
            payload = {
                "timestamp": ts,
                "login_url": login_url,
                "current_url": self.page.url if not self.page.is_closed() else None,
                "username": username,
                "document_title": self.page.title() if not self.page.is_closed() else None,
                "body_length": len(self.page.content()) if not self.page.is_closed() else 0,
                "note": "Revisar pestaña Network en DevTools para headers enviados.",
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            _log("Reporte de debug guardado:", path)
        except Exception:
            pass

    def try_start_at_dashboard(self, dashboard_url: str, timeout_sec: int = 10, expected_text: str = None) -> bool:
        """
        Bypass prioridad 1: si auth.json existe, ir directo al Dashboard y verificar sesión.
        expected_text: selector de texto real (ej. nombre del docente) para validar sesión activa.
        Solo si esta verificación falla debe redirigirse al login. No pasar por /login si el token es válido.
        """
        if not dashboard_url or not dashboard_url.strip():
            return False
        try:
            url = dashboard_url if dashboard_url.startswith("http") else "https://" + dashboard_url.strip("/")
            self.page.goto(url, wait_until="domcontentloaded", timeout=20000)
            self.page.wait_for_load_state("networkidle", timeout=15000)
            if "/login" in self.page.url.lower():
                return False
            if not self._wait_for_dashboard_visible(timeout_sec=timeout_sec):
                return False
            if expected_text and expected_text.strip():
                try:
                    self.page.get_by_text(expected_text.strip(), exact=False).first.wait_for(state="visible", timeout=5000)
                except Exception:
                    return False
            return True
        except Exception:
            return False

    def try_login_with_storage_state(self, platform_base_url: str, expected_text: str = None) -> bool:
        """
        Si el contexto tiene storage_state=auth.json, comprueba sesión en la plataforma.
        expected_text: si se indica, verifica que el texto (ej. nombre docente) sea visible.
        """
        if not platform_base_url:
            return False
        try:
            url = platform_base_url if platform_base_url.startswith("http") else "https://" + platform_base_url
            self.page.goto(url, wait_until="domcontentloaded", timeout=20000)
            self.page.wait_for_load_state("networkidle", timeout=15000)
            if "/login" in self.page.url.lower():
                return False
            if expected_text and expected_text.strip():
                try:
                    self.page.get_by_text(expected_text.strip(), exact=False).first.wait_for(state="visible", timeout=5000)
                except Exception:
                    return False
            return True
        except Exception:
            pass
        return False

    def save_storage_state(self) -> bool:
        """Guarda el estado de almacenamiento (cookies/session) en AUTH_STATE_PATH para autorreparación y próximas ejecuciones."""
        try:
            auth_dir = os.path.dirname(AUTH_STATE_PATH)
            if auth_dir:
                os.makedirs(auth_dir, exist_ok=True)
            self.page.context.storage_state(path=AUTH_STATE_PATH)
            return True
        except Exception:
            return False

    def _wait_for_dashboard_visible(self, timeout_sec: int = 30) -> bool:
        """
        Verifica si algún selector de dashboard/app es visible dentro del timeout.
        Usado antes de guardar auth.json para asegurar que el login realmente llegó al dashboard.
        """
        deadline = time.time() + timeout_sec
        step_ms = 2000
        while time.time() < deadline:
            for selector in self.DASHBOARD_SELECTORS:
                try:
                    loc = self.page.locator(selector).first
                    if loc.count() > 0 and loc.is_visible(timeout=1500):
                        return True
                except Exception:
                    continue
            self.page.wait_for_timeout(max(100, min(step_ms, int((deadline - time.time()) * 1000))))
        return False
    
    def navigate(self):
        """
        Navega a la página de login
        """
        self.navigate_to(LOGIN_URL)
        # Esperar a que la página cargue (más simple y robusto)
        try:
            self.page.wait_for_load_state("networkidle", timeout=20000)
        except Exception:
            # Si falla, esperar al menos a que el DOM esté listo
            try:
                self.page.wait_for_load_state("domcontentloaded", timeout=10000)
            except Exception:
                pass  # Continuar de todas formas
    
    def is_captcha_present(self) -> bool:
        """
        Detecta si hay un CAPTCHA presente en la página
        
        Returns:
            True si hay CAPTCHA, False en caso contrario
        """
        try:
            # Verificar cada selector de CAPTCHA
            for selector in self.CAPTCHA_SELECTORS:
                try:
                    element = self.page.locator(selector).first
                    if element.is_visible(timeout=2000):
                        return True
                except Exception:
                    continue
            
            # Verificar si hay mensajes de error relacionados con CAPTCHA
            for selector in self.CAPTCHA_ERROR_SELECTORS:
                try:
                    element = self.page.locator(selector).first
                    if element.is_visible(timeout=2000):
                        return True
                except Exception:
                    continue
            
            # Verificar en el contenido de la página si menciona captcha
            page_content = self.page.content().lower()
            captcha_keywords = ["captcha", "recaptcha", "verificación", "verifica que no eres un robot"]
            if any(keyword in page_content for keyword in captcha_keywords):
                # Verificar que no sea solo en comentarios HTML
                if "<!--" not in self.page.content()[:1000]:
                    return True
            
            return False
        except Exception:
            return False
    
    def _wait_recaptcha_frame_stable(self, timeout_ms: int = 15000) -> bool:
        """
        Observador de carga: espera a que el frame de reCAPTCHA esté en estado stable.
        Usa frame_locator (nivel superior) para evitar evaluate y 'e is null'.
        """
        try:
            fl = self.page.frame_locator("iframe[src*='recaptcha']")
            cb = fl.locator("[role='checkbox'], .recaptcha-checkbox-border, .recaptcha-checkbox, #recaptcha-anchor").first
            cb.wait_for(state="visible", timeout=timeout_ms)
            return True
        except Exception:
            return False

    def _recognition_phase_login_screen(self, num_moves: int = 4):
        """
        Fase de reconocimiento: el mouse recorre partes aleatorias de la pantalla de login
        antes de dirigirse al CAPTCHA (simula mirada/exploración humana).
        """
        try:
            from utils.stealth import bezier_human_mouse_move
            vp = self.page.viewport_size or {"width": 1920, "height": 1080}
            w, h = vp.get("width", 1920), vp.get("height", 1080)
            for _ in range(num_moves):
                x = random.randint(int(w * 0.1), int(w * 0.9))
                y = random.randint(int(h * 0.2), int(h * 0.8))
                bezier_human_mouse_move(self.page, x, y, duration_base_ms=random.randint(300, 700))
                self.page.wait_for_timeout(random.randint(200, 500))
        except Exception:
            pass

    def _try_click_recaptcha_checkbox(self) -> bool:
        """
        Interacción humana: frame_locator (sin evaluate), Bezier + micro-jitter + down/up con presión 150-300ms.
        """
        if not self._wait_recaptcha_frame_stable(timeout_ms=15000):
            return False
        try:
            fl = self.page.frame_locator("iframe[src*='recaptcha']")
            cb = fl.locator("[role='checkbox'], .recaptcha-checkbox-border, .recaptcha-checkbox, #recaptcha-anchor").first
            if not cb.is_visible(timeout=3000):
                return False
            self._human_click_element(cb, timeout=3000, pressure_min_ms=150, pressure_max_ms=300)
            self.page.wait_for_timeout(int(random.uniform(2000, 3500)))
            return True
        except Exception:
            return False

    def handle_captcha(self, max_attempts: int = 3) -> bool:
        """
        HEADLESS: si hay CAPTCHA se hace skip del test (no fail) para no bloquear la cuenta.
        Con navegador visible: se espera hasta 120s a que el usuario resuelva el CAPTCHA y se continúa.
        """
        if self.is_captcha_present():
            if HEADLESS:
                msg = (
                    "CAPTCHA en headless. Ejecute HEADLESS=false y vuelva a correr el test para resolver el CAPTCHA "
                    "y generar auth.json; luego los siguientes runs en headless usarán bypass sin CAPTCHA."
                )
                print(msg)
                if pytest is not None:
                    pytest.skip(msg)
                raise RuntimeError("CAPTCHA bloqueante. " + msg)
            # Navegador visible: esperar a que el usuario resuelva el CAPTCHA (hasta 120s)
            print("CAPTCHA detectado. Resuélvelo manualmente en el navegador (esperando hasta 120s).")
            for _ in range(24):
                self.page.wait_for_timeout(5000)
                if not self.is_captcha_present():
                    print("CAPTCHA resuelto; continuando.")
                    return True
            msg = "CAPTCHA no resuelto en 120s. Vuelva a ejecutar y resuélvelo a tiempo."
            print(msg)
            raise RuntimeError(msg)
        for attempt in range(1, max_attempts + 1):
            self._human_delay(2, 5)
            self._recognition_phase_login_screen(num_moves=random.randint(2, 4))
            self._human_delay(1, 3)
            if not self.page.locator("iframe[src*='recaptcha']").first.is_visible(timeout=2000):
                if not self.is_captcha_present():
                    return True
            if self._try_click_recaptcha_checkbox():
                self.page.wait_for_timeout(int(random.uniform(2000, 4000)))
                if not self.is_captcha_present():
                    return True
            self.page.wait_for_timeout(int(random.uniform(1500, 3000)))
        if not self.is_captcha_present():
            return True
        msg = (
            "CAPTCHA detectado. Si estás en modo HEADLESS=false, resuélvelo manualmente. "
            "En HEADLESS, intenta reiniciar la IP o esperar 5 minutos."
        )
        print(msg)
        raise RuntimeError("CAPTCHA bloqueante tras intentos automáticos. " + msg)
    
    def is_captcha_error(self) -> bool:
        """
        Detecta si hay un mensaje de error relacionado con CAPTCHA
        
        Returns:
            True si hay error de CAPTCHA, False en caso contrario
        """
        try:
            for selector in self.CAPTCHA_ERROR_SELECTORS:
                try:
                    element = self.page.locator(selector).first
                    if element.is_visible(timeout=1000):
                        return True
                except Exception:
                    continue
            return False
        except Exception:
            return False
    
    def _type_like_human(self, locator, text: str):
        """Simula escritura humana: focus, clear, type con delay aleatorio (evasión de bots)."""
        try:
            locator.click()
            self.page.wait_for_timeout(random.randint(100, 300))
            locator.clear()
            self.page.wait_for_timeout(random.randint(50, 150))
            self.page.keyboard.type(text, delay=random.randint(50, 150))
        except Exception:
            locator.fill(text)

    def enter_username(self, username: str):
        """
        Ingresa el nombre de usuario con manejo robusto de errores.
        Espera aleatoria previa y escritura tipo humano (keyboard.type con delay) para evasión de bots.
        """
        time.sleep(random.uniform(1, 3))
        # Esperar a que la página esté lista (Identity es SPA y puede tardar en renderizar)
        try:
            if "identity" in (self.page.url or ""):
                self.page.wait_for_load_state("domcontentloaded", timeout=15000)
                self.page.wait_for_timeout(2000)  # Dar tiempo al JS del identity server
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    self.page.wait_for_load_state("networkidle", timeout=10000)
                    break
                except Exception:
                    try:
                        self.page.wait_for_load_state("domcontentloaded", timeout=5000)
                        break
                    except Exception:
                        if attempt == max_retries - 1:
                            try:
                                self.page.wait_for_timeout(MEDIUM_WAIT)
                            except Exception:
                                pass
        except BaseException:
            pass  # No bloquear si la página está cerrada o hay timeout; intentar rellenar igual
        
        # Identity (identity.im-prove.co) y Platform: placeholder/label primero, luego IDs y names
        placeholders = ["Nombre de usuario", "Username", "Usuario", "Email", "Correo electrónico", "User name"]
        for ph in placeholders:
            try:
                loc = self.page.get_by_placeholder(ph).first
                if loc.is_visible(timeout=2000):
                    self._type_like_human(loc, username)
                    if loc.input_value() == username:
                        return
            except Exception:
                continue
        for label_text in ["Nombre de usuario", "Username", "Usuario", "Email"]:
            try:
                loc = self.page.get_by_label(label_text).first
                if loc.is_visible(timeout=2000):
                    self._type_like_human(loc, username)
                    if loc.input_value() == username:
                        return
            except Exception:
                continue
        # IdentityServer / OAuth suele usar name="Username" (U mayúscula) o Input.Username
        selectors = [
            "input[name='Username']",
            "input[name='username']",
            "#Username",
            "#username",
            "input[id='Username']",
            "#id_username",
            "input[name='Input.Username']",
            "input[type='email']",
            "input[type='text'][name='username']",
            "input.mdc-text-field__input[name='username']",
            "input[autocomplete='username']",
            "input[autocomplete='email']",
            "#root input[type='text']",
            "#root input[type='email']",
        ]
        for selector in selectors:
            try:
                element = self.page.locator(selector).first
                element.wait_for(state="visible", timeout=8000)
                if element.is_visible() and element.is_enabled():
                    self._type_like_human(element, username)
                    if element.input_value() == username:
                        return
            except Exception:
                continue

        # Fallback: primer textbox (Identity/SPA dentro de #root)
        try:
            if "identity" in (self.page.url or ""):
                self.page.wait_for_selector("#root input, form input[type='text'], form input[type='email']", timeout=8000, state="visible")
            textbox = self.page.get_by_role("textbox").first
            if textbox.is_visible(timeout=3000):
                self._type_like_human(textbox, username)
                if textbox.input_value() == username:
                    return
        except Exception:
            pass
        
        try:
            self.take_screenshot("error_campo_usuario_no_encontrado")
            if _VERBOSE:
                page_content = self.page.content()
                print("DEBUG: URL={} id_username in content={}".format(self.page.url, "id_username" in page_content))
        except Exception:
            pass
        
        raise Exception(f"No se pudo encontrar el campo de usuario. URL: {self.page.url}")
    
    def enter_password(self, password: str):
        """
        Ingresa la contraseña. Espera aleatoria y escritura tipo humano (evasión de bots).
        """
        time.sleep(random.uniform(1, 3))
        try:
            loc = self.page.get_by_placeholder("Contraseña").or_(self.page.get_by_placeholder("Password")).first
            if loc.is_visible(timeout=3000):
                self._type_like_human(loc, password)
                return
        except Exception:
            pass
        try:
            loc = self.page.get_by_label("Contraseña").or_(self.page.get_by_label("Password")).first
            if loc.is_visible(timeout=2000):
                self._type_like_human(loc, password)
                return
        except Exception:
            pass
        selectors = [
            "#id_password",
            "input[name='password']",
            "input[type='password']",
        ]
        for selector in selectors:
            try:
                self.page.wait_for_selector(selector, timeout=10000, state="visible")
                loc = self.page.locator(selector).first
                if loc.is_visible(timeout=2000):
                    self._type_like_human(loc, password)
                    return
            except Exception:
                continue
        
        # Si llegamos aquí, tomar screenshot para debugging
        self.take_screenshot("error_campo_password_no_encontrado")
        raise Exception(f"No se pudo encontrar el campo de contraseña. URL actual: {self.page.url}")
    
    def click_login(self):
        """
        Hace click en el botón de login
        """
        # Identity (identity.im-prove.co) y Platform: Conectarme, Login, etc.
        try:
            btn = self.page.get_by_role("button", name="Conectarme").or_(self.page.get_by_role("button", name="Login")).first
            if btn.is_visible(timeout=3000):
                self._human_click_element(btn, timeout=5000)
                return
        except Exception:
            pass
        selectors = [
            "button.mdc-button[type='submit']",
            "button.mdc-button",
            "button[type='submit']",
            "button:has-text('Conectarme')",
            "button:has-text('Iniciar')",
            "button:has-text('Login')",
            "button:has-text('Entrar')",
            "button:has-text('Ingresar')",
        ]
        
        for selector in selectors:
            try:
                btn = self.page.locator(selector).first
                if btn.is_visible(timeout=5000):
                    self._human_click_element(btn, timeout=5000)
                    return
            except Exception:
                continue
        raise Exception("No se pudo encontrar el botón de login")
    
    def take_screenshot_with_user(self, base_name: str, username: str, user_key: str = None):
        """
        Toma un screenshot en [base] / [usuario] / sistema / [base_name]_[usuario].png.
        Si el test fijó _evidence_base_override (ej. IMPR-1057), no sobrescribe el contexto
        para que todo quede en profesor/sistema.

        Args:
            base_name: Nombre base del screenshot (ej. "login", "pagina_login").
            username: Usuario que está haciendo login (ej. "cristian.profesor").
            user_key: Opcional. Clave de usuario para la carpeta (ej. "cristian").
        """
        user_clean = username.replace("@", "_").replace(".", "_").replace(" ", "_")[:30]
        filename = f"{base_name}_{user_clean}"
        if not getattr(self, "_evidence_base_override", None):
            self.set_screenshot_context(user_key or user_clean, "sistema")
        return self.take_screenshot(filename, force_sistema_dir=True)
    
    def login(self, username: str, password: str, login_url: str = None, handle_captcha: bool = True, take_screenshot_on_login: bool = True, user_key: str = None, dashboard_url: str = None, expected_session_text: str = None, skip_initial_navigation: bool = False):
        """
        Inicia sesión en la plataforma. Bypass prioridad 1: si auth.json existe, ir directo al
        dashboard y verificar sesión con expected_session_text (ej. nombre del docente); solo si
        falla se redirige al login.

        Args:
            expected_session_text: Texto visible en el dashboard que confirma sesión (ej. nombre del docente).
                Si no se pasa, se deriva de username (parte antes de . o @).
        """
        platform_base_url = (login_url or LOGIN_URL).split("/login")[0].rstrip("/") if login_url or LOGIN_URL else ""
        session_text = (expected_session_text or "").strip() or (username.split(".")[0] if "." in username else username.split("@")[0])
        # Bypass: ir directo al dashboard y verificar con selector de texto real; solo si falla, login
        if platform_base_url and self.try_start_at_dashboard(dashboard_url or platform_base_url, expected_text=session_text):
            print("[IMPR-1057] Bypass exitoso: Sesión válida detectada para {}. Saltando login.".format(session_text))
            try:
                self.take_screenshot("dashboard_bypass_ok")
            except Exception:
                pass
            return
        if platform_base_url and self.try_login_with_storage_state(platform_base_url, expected_text=session_text):
            print("[IMPR-1057] Bypass exitoso: Sesión válida detectada para {}. Saltando login.".format(session_text))
            try:
                self.take_screenshot("dashboard_bypass_ok")
            except Exception:
                pass
            return

        login_url_used = login_url or LOGIN_URL
        last_error = None
        login_was_successful = False

        for identity_attempt in range(3):
            try:
                if identity_attempt > 0:
                    _err = str(last_error or "").lower()
                    if last_error and ("closed" in _err or "cerrado" in _err or "target" in _err):
                        raise last_error
                    # Validación de estado: no intentar clear_cookies ni goto si el target ya está cerrado
                    if not self._is_target_usable():
                        raise last_error or RuntimeError(
                            "Contexto o página del navegador cerrados; no se puede reintentar el login."
                        )
                    try:
                        self.page.context.clear_cookies()
                        self.page.goto(login_url_used, wait_until="domcontentloaded", timeout=20000)
                    except Exception as retry_exc:
                        _retry = str(retry_exc).lower()
                        if "closed" in _retry or "cerrado" in _retry or "target" in _retry:
                            raise last_error or retry_exc
                        raise
                    try:
                        self.page.wait_for_load_state("networkidle", timeout=15000)
                    except Exception:
                        try:
                            self.page.wait_for_load_state("load", timeout=10000)
                        except Exception:
                            pass
                    try:
                        self.take_screenshot_with_user("pagina_login", username, user_key=user_key)
                    except Exception:
                        pass
                else:
                    if not self._is_target_usable():
                        raise RuntimeError(
                            "La página o el contexto del navegador están cerrados; no se puede continuar el login."
                        )
                    try:
                        current_url = (self.page.url or "")
                    except Exception:
                        current_url = ""
                    need_nav = not skip_initial_navigation or "/login" not in current_url
                    if need_nav:
                        if login_url:
                            self.navigate_to(login_url, take_screenshot=False)
                            self._wait_for_page_load(timeout_networkidle=12000, timeout_load=10000, timeout_dom=6000)
                        else:
                            self.navigate()
                        try:
                            self.page.wait_for_load_state("networkidle", timeout=15000)
                        except Exception:
                            self.page.wait_for_load_state("load", timeout=10000)
                    try:
                        self.take_screenshot_with_user("pagina_login", username, user_key=user_key)
                    except Exception:
                        pass

                self.enter_username(username)
                self.enter_password(password)
                if take_screenshot_on_login:
                    try:
                        self.take_screenshot_with_user("login_form", username, user_key=user_key)
                    except Exception:
                        pass
                self._human_delay(2, 4)
                self._random_mouse_move()
                if handle_captcha:
                    try:
                        self.page.wait_for_load_state("networkidle", timeout=15000)
                    except Exception:
                        pass
                    self.handle_captcha(max_attempts=3)
                self._human_delay(1, 3)
                self.click_login()
                try:
                    self.page.wait_for_load_state("networkidle", timeout=20000)
                except Exception:
                    self.page.wait_for_load_state("load", timeout=15000)
                if self._wait_for_dashboard_visible(timeout_sec=20):
                    login_was_successful = True
                    break
            except Exception as e:
                last_error = e
                try:
                    self.take_screenshot_with_user("error_durante_login", username, user_key=user_key)
                except Exception:
                    pass
                # No reintentar si fue CAPTCHA: detener tras primer avistamiento para preservar la cuenta QA
                err_str = str(last_error or "").lower()
                if "captcha" in err_str or "CAPTCHA" in str(last_error or ""):
                    raise last_error
                if identity_attempt < 2:
                    try:
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass

        if not login_was_successful:
            self._write_debug_login_failure_report(login_url_used, username)
            raise last_error or RuntimeError("Login falló tras 3 intentos automáticos.")

        if login_was_successful:
            # Validación obligatoria: dashboard (o elemento interno) visible antes de guardar auth.json
            if not self._wait_for_dashboard_visible(timeout_sec=self.DASHBOARD_VALIDATION_RETRY_SEC):
                raise RuntimeError(
                    "Sesión post-login no validada: el dashboard no fue visible en {}s. "
                    "No se guardará auth.json.".format(self.DASHBOARD_VALIDATION_RETRY_SEC)
                )
            try:
                self.save_storage_state()
            except Exception:
                pass
            _log("Login exitoso - Tomando screenshots...")
            try:
                # Esperar a que la página cargue completamente después del login
                try:
                    # Esperar a que la página esté completamente cargada
                    self.page.wait_for_load_state("networkidle", timeout=20000)
                except Exception:
                    try:
                        self.page.wait_for_load_state("load", timeout=15000)
                    except Exception:
                        try:
                            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
                        except Exception:
                            pass
                
                # Esperar un momento para que cualquier redirección o carga dinámica termine
                self.page.wait_for_timeout(MEDIUM_WAIT)
                
                # Verificar que realmente estamos dentro de la aplicación (no en login)
                # Esperar a que elementos de contenido de la aplicación estén visibles
                content_selectors = [
                    "nav",  # Navegación (menú)
                    "main",  # Contenido principal
                    ".main-content",  # Clase común de contenido
                    "[role='main']",  # ARIA role
                    "table",  # Tablas (si hay datos)
                    ".sidebar",  # Sidebar de navegación
                    "[class*='menu']",  # Menús
                    "[class*='dashboard']",  # Dashboard
                    "[class*='header']",  # Header
                    "body > *:not(script):not(style)"  # Cualquier elemento visible
                ]
                
                page_loaded = False
                for selector in content_selectors:
                    try:
                        element = self.page.locator(selector).first
                        if element.count() > 0:
                            element.wait_for(state="visible", timeout=10000)
                            page_loaded = True
                            break
                    except Exception:
                        continue
                
                # Si no encontramos elementos específicos, esperar un poco más y tomar screenshot de todas formas
                if not page_loaded:
                    self.page.wait_for_timeout(LONG_WAIT)
                
                # Esperar un momento adicional para contenido dinámico
                self.page.wait_for_timeout(LONG_WAIT)
                
                # Screenshot 1: Capturar inmediatamente después del login (dentro de la aplicación)
                self.take_screenshot_with_user("despues_login_dentro_app", username, user_key=user_key)
                _log("Screenshot después del login guardado")
                
                # Esperar un momento adicional para que la plataforma cargue completamente
                self.page.wait_for_timeout(LONG_WAIT)
                
                # Screenshot 2: Capturar la plataforma completamente cargada
                self.take_screenshot_with_user("plataforma_cargada", username, user_key=user_key)
                _log("Screenshot plataforma cargada guardado")
                
            except Exception as e:
                # Si falla, intentar tomar screenshot de todas formas (aunque sea básico)
                _log("Error al tomar screenshots después del login:", str(e))
                try:
                    # Intentar screenshot básico sin esperas adicionales
                    self.page.wait_for_timeout(MEDIUM_WAIT)
                    self.take_screenshot_with_user("despues_login_dentro_app", username, user_key=user_key)
                    _log("Screenshot básico después del login guardado")
                except Exception:
                    _log("No se pudo tomar screenshot después del login")
                    pass  # No fallar si no se puede tomar screenshot

        # Verificar si después del login hay un error de CAPTCHA
        # NO bloquear - solo documentar y continuar
        if handle_captcha and self.is_captcha_error():
            self.take_screenshot_with_user("error_captcha", username, user_key=user_key)
            _log("Error de CAPTCHA detectado después del login")
            # NO hacer skip ni raise - continuar para tomar screenshots de módulos
    
    def is_error_message_displayed(self) -> bool:
        """
        Verifica si hay un mensaje de error visible
        
        Returns:
            True si hay error, False en caso contrario
        """
        return self.is_visible(self.ERROR_MESSAGE, timeout=5000)
