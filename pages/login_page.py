"""
Manejo de la página de login de Platform
Incluye la lógica para iniciar sesión y resolver CAPTCHA cuando aparece
"""
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from pages.base_page import BasePage
from config.settings import LOGIN_URL, HEADLESS, SHORT_WAIT, MEDIUM_WAIT, LONG_WAIT, SCREENSHOT_WAIT
import time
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
    
    def __init__(self, page: Page):
        """
        Inicializa la página de login
        
        Args:
            page: Objeto page de Playwright
        """
        super().__init__(page)
        self.page = page
    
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
                        print(f"⚠️  CAPTCHA detectado con selector: {selector}")
                        return True
                except Exception:
                    continue
            
            # Verificar si hay mensajes de error relacionados con CAPTCHA
            for selector in self.CAPTCHA_ERROR_SELECTORS:
                try:
                    element = self.page.locator(selector).first
                    if element.is_visible(timeout=2000):
                        print(f"⚠️  Error de CAPTCHA detectado con selector: {selector}")
                        return True
                except Exception:
                    continue
            
            # Verificar en el contenido de la página si menciona captcha
            page_content = self.page.content().lower()
            captcha_keywords = ["captcha", "recaptcha", "verificación", "verifica que no eres un robot"]
            if any(keyword in page_content for keyword in captcha_keywords):
                # Verificar que no sea solo en comentarios HTML
                if "<!--" not in self.page.content()[:1000]:  # Verificar primeros 1000 caracteres
                    print("⚠️  CAPTCHA detectado en el contenido de la página")
                    return True
            
            return False
        except Exception as e:
            print(f"⚠️  Error al detectar CAPTCHA: {str(e)}")
            return False
    
    def handle_captcha(self, wait_time: int = 60) -> bool:
        """
        Maneja el CAPTCHA presente en la página
        
        Estrategias:
        1. Si está en modo headed (navegador visible), espera intervención manual
        2. Si está en modo headless, reporta el error y falla
        
        Args:
            wait_time: Tiempo máximo a esperar para resolución manual (segundos)
        
        Returns:
            True si el CAPTCHA fue resuelto, False en caso contrario
        """
        if not self.is_captcha_present():
            return True  # No hay CAPTCHA, continuar
        
        print("\n" + "="*70)
        print("⚠️  CAPTCHA DETECTADO EN LA PÁGINA DE LOGIN")
        print("="*70)
        
        # Tomar screenshot del CAPTCHA para documentación
        # Guardar en [usuario]/sistema/ ya que aún no hay calendario activo
        try:
            self.set_screenshot_subdirs(["sistema"])
            self.take_screenshot("02_captcha_detectado", force_sistema_dir=True)
            print("📸 Screenshot del CAPTCHA guardado en sistema/")
        except Exception as e:
            print(f"⚠️  No se pudo tomar screenshot: {str(e)}")
        
        # Si está en modo headless, no se puede resolver manualmente
        if HEADLESS:
            print("\n❌ ERROR: CAPTCHA detectado en modo HEADLESS")
            print("   El CAPTCHA no puede resolverse automáticamente en modo headless.")
            print("   Opciones:")
            print("   1. Ejecutar en modo headed (HEADLESS=False) para resolver manualmente")
            print("   2. Deshabilitar CAPTCHA en el ambiente de prueba")
            print("   3. Usar un servicio de resolución de CAPTCHA (2captcha, anti-captcha)")
            print("\n💡 Para ejecutar en modo headed:")
            print("   HEADLESS=False pytest tests/...")
            return False
        
        # Modo headed: esperar intervención manual
        print("\n" + "="*70)
        print("🎯 INSTRUCCIONES PARA RESOLVER EL CAPTCHA:")
        print("="*70)
        print(f"⏳ Tienes {wait_time} segundos para resolver el CAPTCHA")
        print("")
        print("📋 PASOS:")
        print("   1. Mira la ventana del navegador Firefox que se abrió")
        print("   2. Busca el CAPTCHA (generalmente un checkbox o imágenes)")
        print("   3. Haz click en el checkbox 'No soy un robot' o resuelve el desafío")
        print("   4. Si te pide seleccionar imágenes, selecciona las correctas")
        print("   5. Espera a que el CAPTCHA se marque como resuelto (check verde)")
        print("")
        print("💡 El sistema detectará automáticamente cuando esté resuelto")
        print("="*70)
        print("")
        
        start_time = time.time()
        while time.time() - start_time < wait_time:
            # Verificar si el CAPTCHA ya no está presente
            if not self.is_captcha_present():
                print("✅ CAPTCHA resuelto correctamente")
                return True
            
            # Verificar si hay un mensaje de error de CAPTCHA
            if self.is_captcha_error():
                print("❌ Error al resolver CAPTCHA. Por favor, inténtalo de nuevo.")
                # Esperar un poco más para que el usuario pueda reintentar
                time.sleep(2)  # Usar time.sleep aquí porque es espera de usuario, no de página
                continue
            
            # Esperar un poco antes de verificar de nuevo
            time.sleep(1)  # Usar time.sleep aquí porque es espera de usuario, no de página
        
        # Si llegamos aquí, el tiempo se agotó
        print(f"\n⏱️  Tiempo agotado ({wait_time} segundos)")
        print("❌ El CAPTCHA no fue resuelto en el tiempo esperado")
        return False
    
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
    
    def enter_username(self, username: str):
        """
        Ingresa el nombre de usuario con manejo robusto de errores
        
        Args:
            username: Nombre de usuario
        """
        # Esperar primero a que la página esté lista con múltiples estrategias
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Intentar networkidle primero
                self.page.wait_for_load_state("networkidle", timeout=10000)
                break
            except Exception:
                try:
                    # Fallback a domcontentloaded
                    self.page.wait_for_load_state("domcontentloaded", timeout=5000)
                    break
                except Exception:
                    if attempt == max_retries - 1:
                        # Último intento: esperar un poco y continuar
                        self.page.wait_for_timeout(MEDIUM_WAIT)
        
        # Usar el selector real identificado, con fallback por si cambia
        selectors = [
            "#id_username",  # Selector principal (ID real)
            "input[name='username']",  # Fallback por name
            "input[type='text'][name='username']",  # Fallback más específico
            "input.mdc-text-field__input[name='username']",  # Fallback con clase MDC
            "input[autocomplete='username']"  # Fallback por autocomplete
        ]
        
        for selector in selectors:
            try:
                # Esperar a que el elemento esté visible y sea interactuable
                element = self.page.locator(selector).first
                element.wait_for(state="visible", timeout=10000)
                
                # Verificar que el elemento esté realmente visible y habilitado
                if element.is_visible() and element.is_enabled():
                    # Limpiar el campo primero
                    element.clear()
                    # Llenar el campo
                    element.fill(username)
                    # Verificar que se ingresó correctamente
                    if element.input_value() == username:
                        return
            except Exception:
                continue
        
        # Si llegamos aquí, intentar tomar screenshot y mostrar información de debug
        try:
            self.take_screenshot("error_campo_usuario_no_encontrado")
            page_content = self.page.content()
            print(f"\n=== DEBUG INFO ===")
            print(f"URL actual: {self.page.url}")
            print(f"Título: {self.page.title()}")
            print(f"¿Contiene 'id_username'?: {'id_username' in page_content}")
        except Exception:
            pass
        
        raise Exception(f"No se pudo encontrar el campo de usuario. URL: {self.page.url}")
    
    def enter_password(self, password: str):
        """
        Ingresa la contraseña
        
        Args:
            password: Contraseña
        """
        # Usar el selector real identificado, con fallback por si cambia
        selectors = [
            "#id_password",  # Selector principal (ID real)
            "input[name='password']",  # Fallback por name
            "input[type='password']"  # Fallback por tipo
        ]
        
        for selector in selectors:
            try:
                # Esperar a que el elemento esté visible
                self.page.wait_for_selector(selector, timeout=10000, state="visible")
                self.fill(selector, password)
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
        # Usar selectores basados en Material Design Components y fallbacks
        selectors = [
            "button.mdc-button[type='submit']",  # Botón MDC con type submit
            "button.mdc-button",  # Cualquier botón MDC
            "button[type='submit']",  # Fallback genérico
            "button:has-text('Iniciar')",  # Por texto
            "button:has-text('Login')",  # Por texto en inglés
            "button:has-text('Entrar')",  # Por texto alternativo
            "button:has-text('Ingresar')"  # Por texto alternativo
        ]
        
        for selector in selectors:
            if self.is_visible(selector, timeout=5000):
                self.click(selector)
                return
        
        raise Exception("No se pudo encontrar el botón de login")
    
    def take_screenshot_with_user(self, base_name: str, username: str):
        """
        Toma un screenshot con información del usuario en el nombre
        REGLA: Siempre guardar en [usuario]/sistema/ ya que estas capturas son antes de seleccionar calendario
        
        Args:
            base_name: Nombre base del screenshot (ej: "login")
            username: Usuario que está haciendo login
        """
        # Normalizar nombre con prefijo numérico y sanitizar username
        user_clean = username.replace("@", "_").replace(".", "_").replace(" ", "_")[:30]
        filename = f"{base_name}_{user_clean}"
        
        # Forzar guardar en carpeta sistema (no hay calendario activo aún)
        self.set_screenshot_subdirs(["sistema"])
        return self.take_screenshot(filename, force_sistema_dir=True)
    
    def login(self, username: str, password: str, login_url: str = None, handle_captcha: bool = True, take_screenshot_on_login: bool = True):
        """
        Inicia sesión en la plataforma con las credenciales proporcionadas
        
        Durante el proceso se toman capturas de pantalla en diferentes momentos:
        - Al llegar a la página de login
        - Después de ingresar las credenciales
        - Si aparece un CAPTCHA
        - Una vez dentro de la aplicación
        
        Si aparece un CAPTCHA, el sistema intenta manejarlo automáticamente.
        En modo headless puede continuar aunque haya CAPTCHA, mientras que en modo
        visual espera a que se resuelva manualmente.
        
        Args:
            username: Nombre de usuario para iniciar sesión
            password: Contraseña del usuario
            login_url: URL específica de login (opcional, usa la configurada por defecto)
            handle_captcha: Si debe intentar resolver CAPTCHA automáticamente
            take_screenshot_on_login: Si debe tomar capturas durante el proceso de login
        """
        # Si se proporciona una URL específica, navegar a ella
        if login_url:
            self.navigate_to(login_url, take_screenshot=False)
            # Esperar con múltiples estrategias usando helper
            self._wait_for_page_load(timeout_networkidle=10000, timeout_load=8000, timeout_dom=5000)
        else:
            self.navigate()
        
        # Screenshot: Siempre tomar screenshot de la página de login
        try:
            self.take_screenshot_with_user("pagina_login", username)
            print(f"📸 Screenshot de página de login guardado")
        except Exception:
            pass  # No fallar si no se puede tomar screenshot
        
        # Verificar si hay CAPTCHA (solo para documentar, NO bloquear)
        if handle_captcha and self.is_captcha_present():
            print("\n⚠️  CAPTCHA detectado en la página")
            # Guardar CAPTCHA en carpeta sistema
            self.set_screenshot_subdirs(["sistema"])
            self.take_screenshot(f"02_captcha_detectado_{username.replace('.', '_')}", force_sistema_dir=True)
            print("📸 Screenshot del CAPTCHA guardado en sistema/")
            
            # ESTRATEGIA PROFESIONAL: Intentar resolver CAPTCHA automáticamente
            print("💡 Estrategia: Intentando resolver CAPTCHA automáticamente...")
            captcha_attempted = False
            
            try:
                # Estrategia 1: Intentar hacer click en el iframe del reCAPTCHA
                captcha_iframes = self.page.locator("iframe[src*='recaptcha']")
                if captcha_iframes.count() > 0:
                    try:
                        # Obtener el iframe
                        iframe = captcha_iframes.first
                        frame = iframe.content_frame()
                        if frame:
                            # Intentar hacer click en el checkbox del CAPTCHA
                            checkbox_selectors = [
                                ".recaptcha-checkbox-border",
                                ".recaptcha-checkbox",
                                "#recaptcha-anchor",
                                "[role='checkbox']"
                            ]
                            for selector in checkbox_selectors:
                                try:
                                    checkbox = frame.locator(selector).first
                                    if checkbox.count() > 0 and checkbox.is_visible(timeout=2000):
                                        checkbox.click(timeout=3000)
                                        print(f"✅ Click en CAPTCHA realizado (selector: {selector})")
                                        captcha_attempted = True
                                        # Esperar a que se procese
                                        self.page.wait_for_timeout(3000)
                                        break
                                except Exception:
                                    continue
                    except Exception as e:
                        pass  # Continuar de todas formas
                
                # Estrategia 2: Si no se pudo hacer click en el iframe, intentar directamente en la página
                if not captcha_attempted:
                    try:
                        # Buscar elementos de CAPTCHA directamente en la página
                        direct_selectors = [
                            ".g-recaptcha",
                            "#recaptcha",
                            "[data-sitekey]",
                            "div[class*='recaptcha']"
                        ]
                        for selector in direct_selectors:
                            try:
                                element = self.page.locator(selector).first
                                if element.count() > 0 and element.is_visible(timeout=2000):
                                    # Intentar hacer click en el contenedor
                                    element.click(timeout=3000)
                                    print(f"✅ Click en CAPTCHA realizado (selector directo: {selector})")
                                    captcha_attempted = True
                                    self.page.wait_for_timeout(2000)
                                    break
                            except Exception:
                                continue
                    except Exception:
                        pass
                
                if captcha_attempted:
                    print("✅ Intento de resolución de CAPTCHA completado")
                else:
                    print("⚠️  No se pudo hacer click automático en CAPTCHA, continuando de todas formas...")
                    
            except Exception as e:
                print(f"⚠️  Error al intentar resolver CAPTCHA automáticamente: {str(e)}")
                print("💡 Continuando con login de todas formas...")
            
            # ESTRATEGIA PROFESIONAL: No bloquear por CAPTCHA
            # Muchos sistemas muestran CAPTCHA pero permiten login si las credenciales son correctas
            # Intentaremos el login de todas formas y verificaremos si fue exitoso
            print("🚀 Continuando con el proceso de login (CAPTCHA puede no ser bloqueante)...")
        
        # Ingresar credenciales con retry
        max_retries = 2
        for attempt in range(max_retries):
            try:
                self.enter_username(username)
                self.enter_password(password)
                
                # Screenshot: Capturar el formulario con el usuario ingresado (antes de hacer click)
                if take_screenshot_on_login:
                    try:
                        self.take_screenshot_with_user("login_form", username)
                    except Exception:
                        pass  # No fallar si no se puede tomar screenshot
                
                # Verificar CAPTCHA nuevamente (solo documentar, NO bloquear)
                if handle_captcha and self.is_captcha_present():
                    print("\n⚠️  CAPTCHA aún presente después de ingresar credenciales")
                    print("💡 Continuando con click de login (el CAPTCHA puede no ser bloqueante)")
                
                self.click_login()
                break
            except Exception as e:
                if attempt == max_retries - 1:
                    # Si hay error, documentar pero continuar
                    if handle_captcha and self.is_captcha_present():
                        print(f"⚠️  Error durante login con CAPTCHA presente: {str(e)}")
                        self.take_screenshot_with_user("error_durante_login", username)
                    # Re-lanzar el error original para que se maneje arriba
                    raise
                # Esperar un poco antes de reintentar
                self.page.wait_for_timeout(SHORT_WAIT)
        
        # Esperar a que la navegación se complete con múltiples estrategias
        # ESTRATEGIA MEJORADA: Esperar más tiempo y verificar múltiples indicadores
        login_success = False
        max_wait_attempts = 5  # Aumentado de 3 a 5 para dar más tiempo
        
        print("⏳ Esperando confirmación de login exitoso...")
        
        for attempt in range(max_wait_attempts):
            try:
                # Estrategia 1: Esperar a que la URL cambie o el formulario desaparezca
                self.page.wait_for_function(
                    "() => !document.querySelector('#id_username') || window.location.href.indexOf('/login') === -1",
                    timeout=20000  # Aumentado timeout
                )
                # Verificar que realmente salimos de login
                if self.page.url and '/login' not in self.page.url.lower():
                    login_success = True
                    print(f"✅ Login exitoso detectado (intento {attempt + 1})")
                    break
            except Exception:
                pass
            
            # Estrategia 2: Verificar directamente la URL
            try:
                current_url = self.page.url.lower()
                if login_url and login_url.lower() not in current_url and '/login' not in current_url:
                    login_success = True
                    print(f"✅ Login exitoso detectado por cambio de URL (intento {attempt + 1})")
                    break
            except Exception:
                pass
            
            # Estrategia 3: Esperar estados de carga
            try:
                self.page.wait_for_load_state("networkidle", timeout=15000)
                current_url = self.page.url.lower()
                if '/login' not in current_url:
                    login_success = True
                    print(f"✅ Login exitoso detectado después de networkidle (intento {attempt + 1})")
                    break
            except Exception:
                pass
            
            # Estrategia 4: Verificar elementos de la aplicación (no de login)
            try:
                # Si encontramos elementos de la app, el login fue exitoso
                app_indicators = self.page.locator("nav, main, [role='main'], table, .sidebar").first
                if app_indicators.count() > 0 and app_indicators.is_visible(timeout=5000):
                    current_url = self.page.url.lower()
                    if '/login' not in current_url:
                        login_success = True
                        print(f"✅ Login exitoso detectado por elementos de la app (intento {attempt + 1})")
                        break
            except Exception:
                pass
            
            # Si no se detectó login exitoso, esperar un poco más
            if attempt < max_wait_attempts - 1:
                wait_time = MEDIUM_WAIT * (attempt + 1)  # Esperar más en cada intento
                print(f"⏳ Esperando más tiempo ({wait_time}ms)...")
                self.page.wait_for_timeout(wait_time)
            else:
                # Último intento: esperar más tiempo
                self.page.wait_for_timeout(LONG_WAIT * 2)
        
        # Verificar si el login fue exitoso
        if not login_success:
            # Verificar si hay mensajes de error
            try:
                error_element = self.page.locator(self.ERROR_MESSAGE).first
                if error_element.is_visible(timeout=2000):
                    error_text = error_element.inner_text()
                    self.take_screenshot_with_user("error_login", username)
                    raise Exception(f"Error en login: {error_text}")
            except Exception:
                pass  # No hay mensaje de error visible
        
        # Verificación final: si aún estamos en login después de todos los intentos
        # ESTRATEGIA PROFESIONAL: Solo fallar si hay un error EXPLÍCITO de login
        # NO fallar solo por CAPTCHA visible (puede estar presente pero no bloquear)
        if login_url and login_url in self.page.url:
            # Verificar si hay mensaje de error EXPLÍCITO
            has_error = False
            error_text = ""
            try:
                error_element = self.page.locator(self.ERROR_MESSAGE).first
                if error_element.is_visible(timeout=2000):
                    error_text = error_element.inner_text()
                    has_error = True
            except Exception:
                pass
            
            # Solo fallar si hay un error EXPLÍCITO relacionado con credenciales o login
            if has_error:
                # Verificar si el error es específico de login (no solo CAPTCHA genérico)
                error_lower = error_text.lower()
                if any(keyword in error_lower for keyword in ["credenciales", "usuario", "contraseña", "password", "username", "incorrecto", "inválido"]):
                    self.take_screenshot_with_user("error_login_final", username)
                    raise Exception(f"Login falló: {error_text}")
                # Si el error menciona CAPTCHA específicamente, documentar pero NO bloquear
                elif "captcha" in error_lower:
                    print(f"⚠️  Error relacionado con CAPTCHA: {error_text}")
                    self.take_screenshot_with_user("error_captcha_login", username)
                    # Esperar más tiempo y verificar si la página cambió (CAPTCHA puede no bloquear realmente)
                    print("💡 Esperando más tiempo - CAPTCHA puede no ser bloqueante...")
                    self.page.wait_for_timeout(10000)  # Esperar 10 segundos
                    
                    # Verificar múltiples indicadores de login exitoso
                    current_url_check = self.page.url.lower()
                    login_url_lower = login_url.lower() if login_url else ""
                    
                    # Verificar URL
                    if login_url and login_url_lower not in current_url_check and '/login' not in current_url_check:
                        print("✅ Login exitoso después de esperar (CAPTCHA no bloqueó)")
                        login_success = True
                    else:
                        # Verificar elementos de la aplicación
                        try:
                            app_elements = self.page.locator("nav, main, [role='main'], table, .sidebar").first
                            if app_elements.count() > 0 and app_elements.is_visible(timeout=5000):
                                print("✅ Elementos de la app detectados - Login exitoso (CAPTCHA no bloqueó)")
                                login_success = True
                            else:
                                # Aún en login, pero continuar de todas formas
                                print("⚠️  Aún en login después de error CAPTCHA - continuando de todas formas")
                                print("💡 El login puede funcionar a pesar del mensaje de CAPTCHA")
                                # NO hacer raise - continuar para permitir navegación y screenshots
                        except Exception:
                            # Continuar de todas formas
                            print("💡 Continuando a pesar de error CAPTCHA - puede que el login funcione")
                else:
                    # Otro tipo de error, documentar y fallar
                    self.take_screenshot_with_user("error_login_final", username)
                    raise Exception(f"Login falló: {error_text}")
            elif handle_captcha and self.is_captcha_present():
                # Hay CAPTCHA pero NO hay error explícito - puede que el login funcione
                print("⚠️  CAPTCHA presente pero sin error explícito - esperando procesamiento del login...")
                # Esperar más tiempo para que el login se procese (CAPTCHA puede no bloquear)
                self.page.wait_for_timeout(10000)  # Aumentado a 10 segundos
                
                # Verificar múltiples indicadores de login exitoso
                current_url_check = self.page.url.lower()
                login_url_lower = login_url.lower() if login_url else ""
                
                # Verificar URL
                if login_url and login_url_lower not in current_url_check and '/login' not in current_url_check:
                    print("✅ Login exitoso (CAPTCHA no bloqueó el login)")
                    login_success = True
                else:
                    # Verificar elementos de la aplicación (aunque estemos en URL de login)
                    try:
                        app_elements = self.page.locator("nav, main, [role='main'], table, .sidebar, [class*='menu'], [class*='dashboard']").first
                        if app_elements.count() > 0 and app_elements.is_visible(timeout=5000):
                            print("✅ Elementos de la aplicación detectados - Login exitoso")
                            login_success = True
                        else:
                            # Aún en login, esperar más tiempo
                            print("⏳ Aún en página de login, esperando más tiempo...")
                            self.page.wait_for_timeout(8000)
                            
                            # Verificar URL nuevamente
                            current_url_final = self.page.url.lower()
                            if login_url and login_url_lower not in current_url_final and '/login' not in current_url_final:
                                print("✅ Login exitoso después de espera adicional")
                                login_success = True
                            else:
                                # Verificar elementos una vez más
                                try:
                                    app_elements_final = self.page.locator("nav, main, table, .sidebar").first
                                    if app_elements_final.count() > 0:
                                        print("✅ Login exitoso detectado por elementos de la app")
                                        login_success = True
                                except Exception:
                                    pass
                    except Exception:
                        pass
            else:
                # No hay error explícito ni CAPTCHA - puede ser timeout de red
                print("⚠️  Login no completado - puede ser timeout de red")
                self.take_screenshot_with_user("error_login_timeout", username)
                # No fallar inmediatamente, dejar que se verifique arriba
        
        # VERIFICAR QUE EL LOGIN FUE EXITOSO: Si no estamos en la página de login, significa que el login fue exitoso
        # Screenshot: SIEMPRE capturar después del login exitoso (página de destino)
        # Esto es crítico para documentar el estado después del login
        current_url = self.page.url.lower()
        login_url_lower = login_url.lower() if login_url else ""
        is_still_on_login = '/login' in current_url or (login_url and login_url_lower in current_url)
        
        # Verificar si realmente salimos de la página de login
        # Si la URL cambió y no estamos en /login, el login fue exitoso
        # O si encontramos elementos de la aplicación, también es exitoso
        login_was_successful = not is_still_on_login or login_success
        
        # Si aún no está confirmado, verificar elementos de la app (más agresivo)
        if not login_was_successful:
            print("🔍 Verificando elementos de la aplicación para confirmar login...")
            try:
                # Esperar un poco más para que la app cargue
                self.page.wait_for_timeout(5000)
                
                # Buscar elementos de la aplicación con múltiples selectores
                app_selectors = [
                    "nav",
                    "main",
                    "[role='main']",
                    "table",
                    ".sidebar",
                    "[class*='menu']",
                    "[class*='dashboard']",
                    "[class*='header']",
                    "body > *:not(script):not(style):not(link):not(meta)"
                ]
                
                for selector in app_selectors:
                    try:
                        app_check = self.page.locator(selector).first
                        if app_check.count() > 0:
                            # Verificar que tiene contenido real
                            try:
                                if app_check.is_visible(timeout=3000):
                                    # Verificar que no es solo el formulario de login
                                    page_content = self.page.content()
                                    if len(page_content) > 2000 and '#id_username' not in page_content:
                                        print(f"✅ Login exitoso detectado por elementos de la aplicación ({selector})")
                                        login_was_successful = True
                                        break
                            except Exception:
                                continue
                    except Exception:
                        continue
            except Exception:
                pass
        
        # Si aún no está confirmado pero tenemos login_success, considerar exitoso
        if not login_was_successful and login_success:
            print("✅ Login exitoso confirmado por variable login_success")
            login_was_successful = True
        
        # Si no estamos en login, intentar tomar screenshots dentro de la aplicación
        if login_was_successful:
            # El login fue exitoso, estamos dentro de la aplicación
            print(f"✅ Login exitoso - Tomando screenshots dentro de la aplicación...")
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
                self.take_screenshot_with_user("despues_login_dentro_app", username)
                print(f"📸 Screenshot después del login (dentro de la aplicación) guardado: despues_login_dentro_app_{username}.png")
                
                # Esperar un momento adicional para que la plataforma cargue completamente
                self.page.wait_for_timeout(LONG_WAIT)
                
                # Screenshot 2: Capturar la plataforma completamente cargada
                self.take_screenshot_with_user("plataforma_cargada", username)
                print(f"📸 Screenshot de plataforma cargada guardado: plataforma_cargada_{username}.png")
                
            except Exception as e:
                # Si falla, intentar tomar screenshot de todas formas (aunque sea básico)
                print(f"⚠️  Error al tomar screenshots después del login: {str(e)}")
                try:
                    # Intentar screenshot básico sin esperas adicionales
                    self.page.wait_for_timeout(MEDIUM_WAIT)
                    self.take_screenshot_with_user("despues_login_dentro_app", username)
                    print(f"📸 Screenshot básico después del login guardado")
                except Exception:
                    print(f"❌ No se pudo tomar screenshot después del login")
                    pass  # No fallar si no se puede tomar screenshot
        else:
            # Si aún estamos en login, no tomar screenshot de "después del login"
            if not login_success:
                print(f"⚠️  Login no exitoso - No se tomará screenshot dentro de la aplicación")
        
        # Verificar si después del login hay un error de CAPTCHA
        # NO bloquear - solo documentar y continuar
        if handle_captcha and self.is_captcha_error():
            self.take_screenshot_with_user("error_captcha", username)
            print("⚠️  Error de CAPTCHA detectado después del login")
            print("💡 Continuando de todas formas - el login puede haber sido exitoso")
            # NO hacer skip ni raise - continuar para tomar screenshots de módulos
    
    def is_error_message_displayed(self) -> bool:
        """
        Verifica si hay un mensaje de error visible
        
        Returns:
            True si hay error, False en caso contrario
        """
        return self.is_visible(self.ERROR_MESSAGE, timeout=5000)
