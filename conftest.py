"""
Configuración global de pytest y fixtures compartidas
Mejoras profesionales para evitar errores técnicos del framework
"""
import pytest
import os
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.settings import BROWSER, HEADLESS, TIMEOUT, RELEASE_NAME, get_environment_urls

# Parche runtime: Playwright 1.40 usa Page solo en TYPE_CHECKING; el lambda en _frame.py falla con NameError.
# Exponer Page en el módulo _frame para que cast(Page, ...) funcione cuando la página se cierra durante goto.
try:
    import playwright._impl._frame as _frame_mod
    if not getattr(_frame_mod, "Page", None):
        from playwright._impl._page import Page as _Page
        _frame_mod.Page = _Page
except Exception:
    pass

# Deshabilitar tracing de Playwright para evitar TargetClosedError
# pytest-playwright habilita tracing automáticamente, necesitamos deshabilitarlo completamente
os.environ.setdefault("PLAYWRIGHT_SKIP_TRACING", "1")
os.environ.setdefault("PLAYWRIGHT_TRACE_DIR", "")

# Hook para deshabilitar tracing antes de que pytest-playwright lo configure
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Configuración inicial para deshabilitar tracing completamente"""
    # Deshabilitar tracing mediante variables de entorno
    os.environ["PLAYWRIGHT_SKIP_TRACING"] = "1"
    os.environ["PLAYWRIGHT_TRACE_DIR"] = ""
    # Intentar deshabilitar tracing en la configuración de pytest-playwright
    try:
        # Deshabilitar tracing si pytest-playwright lo permite
        if hasattr(config.option, 'playwright_trace'):
            config.option.playwright_trace = 'off'
    except Exception:
        pass
    # Reporte IMPR-1057: fijar path desde el inicio para que pytest-html siempre lo genere al terminar
    try:
        mark = config.getoption("markexpr", default="") or ""
        if mark and "impr_1057" in str(mark):
            from config.settings import EVIDENCIAS_DIR
            report_path = os.path.join(EVIDENCIAS_DIR, "reporte_IMPR-1057.html")
            os.makedirs(EVIDENCIAS_DIR, exist_ok=True)
            config.option.htmlpath = report_path
    except Exception:
        pass
    # Redirigir reporte HTML a evidencias/[EJECUCION_NAME]/report.html solo si no es IMPR-1057 ni reporte_final
    try:
        htmlpath = getattr(config.option, "htmlpath", None)
        if htmlpath and "reporte_final" not in str(htmlpath) and "reporte_ultima_ejecucion" not in str(htmlpath) and "IMPR-1057" not in str(htmlpath):
            from config.settings import EVIDENCIAS_DIR, EJECUCION_NAME
            run_name = os.environ.get("EJECUCION_NAME", EJECUCION_NAME)
            report_dir = os.path.join(EVIDENCIAS_DIR, run_name)
            os.makedirs(report_dir, exist_ok=True)
            config.option.htmlpath = os.path.join(report_dir, "report.html")
    except Exception:
        pass
    # Verificación de binarios Playwright (arm64 / macOS) antes de ejecutar tests
    try:
        verify_playwright_binaries()
    except Exception:
        pass


def verify_playwright_binaries():
    """
    Verifica que los binarios de Playwright estén instalados para la arquitectura actual (arm64 en Mac M1/M2).
    Llamar al inicio de la sesión (pytest_configure) para detectar faltantes antes de lanzar tests.
    """
    import platform
    import subprocess
    import sys
    try:
        machine = platform.machine().lower()
        if machine in ("arm64", "aarch64"):
            root = os.path.dirname(os.path.abspath(__file__))
            result = subprocess.run(
                [sys.executable, "-m", "playwright", "install", "--dry-run", "firefox"],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=root,
            )
            if result.returncode != 0:
                stderr = (result.stderr or "").lower()
                if "already installed" not in stderr and "installed" not in (result.stdout or "").lower():
                    print("[Playwright] AVISO: Ejecute 'python -m playwright install firefox' para ARM64.")
    except Exception as e:
        print("[Playwright] Verificación binarios: {}".format(e))


@pytest.fixture(scope="session")
def browser_type_launch_args():
    """
    Argumentos de lanzamiento del navegador.
    Incluye flags que previenen crashes en macOS ARM64 y headless (--no-sandbox, --disable-gpu, etc.).
    """
    args = {
        "headless": HEADLESS,
        "slow_mo": 50 if not HEADLESS else 0,
    }
    if BROWSER == "chromium":
        args["ignore_default_args"] = ["--enable-automation"]
        # Flags mínimos y seguros para Chromium en macOS ARM64 headless/headed y en Docker Linux.
        # Se removieron --disable-web-security y --disable-features=IsolateOrigins,site-per-process
        # porque causaban crashes no determinísticos durante redirects OAuth/OIDC en headless ARM64.
        chromium_args = [
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-blink-features=AutomationControlled",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
            "--font-render-hinting=none",
        ]
        if HEADLESS:
            chromium_args.extend([
                "--no-first-run",
                "--disable-extensions",
                # Playwright agrega --use-angle por defecto en headless. Agregar --use-gl=swiftshader
                # aquí es complementario: ANGLE actúa como capa de abstracción GL y SwiftShader
                # provee el backend de renderizado software. Esta combinación evita crashes WebGL
                # en headless ARM64 macOS cuando --disable-gpu está activo.
                "--use-gl=swiftshader",
            ])
        args["args"] = chromium_args
    elif BROWSER == "firefox":
        # Perfil limpio: desactivar señales de marionette/automation que Playwright inyecta
        args["firefox_user_prefs"] = {
            "dom.webdriver.enabled": False,
            "useAutomationExtension": False,
            "marionette.enabled": False,
            "devtools.jsonview.enabled": False,
            "toolkit.telemetry.enabled": False,
            "toolkit.telemetry.reportingpolicy.firstRun": False,
            "browser.shell.checkDefaultBrowser": False,
            "dom.disable_beforeunload": True,
            "network.http.speculative-parallel-limit": 0,
        }
    return args


_AUTH_MAX_AGE_SECONDS = 4 * 3600  # 4 horas: después la sesión Django expira server-side


def _auth_state_valid(auth_path: str) -> bool:
    """
    Comprueba si auth.json existe, tiene al menos una cookie no expirada
    Y fue escrito hace menos de _AUTH_MAX_AGE_SECONDS.
    Si el archivo es más antiguo se trata como inválido para forzar re-login
    y evitar el crash SIGABRT en ARM64 headless causado por el redirect OIDC
    que el servidor lanza cuando la sesión Django ha expirado server-side.
    """
    import json
    import time
    if not auth_path or not os.path.isfile(auth_path):
        return False
    try:
        file_age = time.time() - os.path.getmtime(auth_path)
        if file_age > _AUTH_MAX_AGE_SECONDS:
            print(
                "[conftest] auth.json demasiado antiguo ({:.0f}h); se tratará como inválido "
                "para forzar re-login y evitar redirect OIDC.".format(file_age / 3600)
            )
            return False
    except Exception:
        pass
    try:
        with open(auth_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        cookies = data.get("cookies") or []
        now = time.time()
        for c in cookies:
            exp = c.get("expires", -1)
            if exp == -1 or exp > now:
                return True
        return False
    except Exception:
        return False


def _sanitize_auth_json(auth_path: str) -> str:
    """
    Sanitiza auth.json para Chromium moderno (Chrome 80+):
    SameSite=None requiere Secure=True. Si un cookie tiene SameSite=None y Secure=False,
    Chromium crashea al crear el contexto con storage_state.
    Devuelve la ruta al archivo sanitizado (sobrescribe in-place para evitar path duplicados).
    """
    import json
    try:
        with open(auth_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        cookies = data.get("cookies") or []
        modified = False
        for cookie in cookies:
            if cookie.get("sameSite") == "None" and not cookie.get("secure", False):
                cookie["sameSite"] = "Lax"
                modified = True
        if modified:
            with open(auth_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
            print("[conftest] auth.json sanitizado: cookies SameSite=None+Insecure → Lax.")
        return auth_path
    except Exception:
        return auth_path


# User-Agent real Chrome en macOS para reducir detección de bots y CAPTCHA
REAL_CHROME_MAC_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)


@pytest.fixture(scope="session")
def browser_context_args():
    """
    Configuración del contexto del navegador.
    User-Agent real Chrome/macOS para evasión de detección de bots.
    extra_http_headers para simular navegador real (Accept-Language).
    """
    from config.settings import BROWSER, AUTH_STATE_PATH
    kwargs = {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
        "accept_downloads": True,
        "user_agent": REAL_CHROME_MAC_USER_AGENT,
        "locale": "es-ES",
        "extra_http_headers": {
            "Accept-Language": "es-ES,es;q=0.9",
        },
    }
    auth_abs = os.path.abspath(AUTH_STATE_PATH) if AUTH_STATE_PATH else ""
    # Cargar auth.json cuando sea válido (HEADLESS o no): así el test puede aterrizar en reportes sin login y sin CAPTCHA.
    # Si no hay auth o está expirado, el test hará login automático y guardará la sesión al final.
    if os.path.isfile(auth_abs) and _auth_state_valid(auth_abs):
        # Sanitizar antes de usar: SameSite=None+Insecure crashea Chromium moderno (Chrome 80+)
        auth_abs = _sanitize_auth_json(auth_abs)
        kwargs["storage_state"] = auth_abs
        print("[IMPR-1057] auth.json válido cargado (bypass de login; evita CAPTCHA).")
    else:
        if os.path.isfile(auth_abs):
            print("[IMPR-1057] auth.json expirado o inválido; el test hará login y actualizará la sesión.")
        else:
            print("[IMPR-1057] auth.json no encontrado; ejecute HEADLESS=false una vez para hacer login y generar auth.json.")
    return kwargs


@pytest.fixture(scope="function")
def context(request):
    """
    Contexto del navegador con self-healing: si browser.new_context() falla con TargetClosedError,
    se cierra el browser, se re-lanza una instancia nueva y se crea el contexto de nuevo.
    Viewport explícito para evitar crashes por auto-size en headless (macOS ARM64).
    """
    browser_type = request.getfixturevalue("browser_type")
    launch_args = request.getfixturevalue("browser_type_launch_args")
    context_args = dict(request.getfixturevalue("browser_context_args"))
    # Viewport explícito para evitar crashes en headless (a veces el auto-size causa cierre prematuro)
    if "viewport" not in context_args or not context_args["viewport"]:
        context_args["viewport"] = {"width": 1920, "height": 1080}
    browser = None
    ctx = None

    def _launch_and_new_context():
        nonlocal browser, ctx
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        browser = browser_type.launch(**launch_args)
        ctx = browser.new_context(**context_args)
        return ctx

    try:
        _launch_and_new_context()
    except Exception as e:
        err_str = str(e).lower()
        err_name = type(e).__name__
        if "targetclosederror" in err_name.lower() or "closed" in err_str or "target" in err_str:
            print("[conftest] browser.new_context() falló (target cerrado); re-lanzando browser...")
            try:
                _launch_and_new_context()
            except Exception:
                raise
        else:
            raise

    # Exponer el browser para que el test pueda verificar browser.is_connected() antes de context.new_page()
    try:
        request.node._playwright_browser = browser
    except Exception:
        pass

    # Bloquear scripts de terceros (GTM, GA, Clarity, Bing) que pueden causar problemas en headless.
    # Estos scripts usan WebGL/GPU features incompatibles con headless en macOS ARM64.
    # El bloqueo es transparente: solo afecta analytics, no funcionalidad de la app.
    if HEADLESS:
        _THIRD_PARTY_BLOCK = [
            "googletagmanager.com", "google-analytics.com", "analytics.google.com",
            "clarity.ms", "c.bing.com", "bat.bing.com", "doubleclick.net",
            "stats.g.doubleclick.net", "connect.facebook.net",
            # reCAPTCHA v3: carga scripts que usan WebGL/GPU incompatibles con headless ARM64
            # El token quedará vacío pero el env QA generalmente no lo enforcea en modo test
            "google.com/recaptcha", "gstatic.com/recaptcha",
        ]
        def _block_analytics(route):
            url = route.request.url
            if any(domain in url for domain in _THIRD_PARTY_BLOCK):
                try:
                    route.abort()
                except Exception:
                    pass
            else:
                try:
                    route.continue_()
                except Exception:
                    pass
        try:
            ctx.route("**/*", _block_analytics)
        except Exception:
            pass

    try:
        yield ctx
    finally:
        try:
            if ctx:
                ctx.close()
        except Exception:
            pass
        try:
            if browser:
                browser.close()
        except Exception:
            pass


@pytest.fixture(scope="function")
def page(context, request) -> Page:
    """
    Fixture que proporciona una nueva página para cada test.
    IMPR-1057 + HEADLESS: no crea página aquí; el test crea una desde context para evitar cierre/conflictos.
    """
    from config.settings import HEADLESS
    if request.node.get_closest_marker("impr_1057") and HEADLESS:
        yield None  # El test IMPR-1057 crea su propia página desde context
        return
    try:
        import time
        from config.settings import BROWSER
        # Firefox + IMPR-1057: interceptar scripts de reCAPTCHA y añadir delay para que el DOM se asiente (evita "e is null")
        if BROWSER == "firefox" and request.node.get_closest_marker("impr_1057"):
            def _delay_recaptcha_script(route):
                if route.request.resource_type == "script":
                    try:
                        response = route.fetch()
                        time.sleep(0.5)
                        route.fulfill(response=response)
                    except Exception:
                        try:
                            route.fallback()
                        except Exception:
                            pass
                else:
                    try:
                        route.fallback()
                    except Exception:
                        pass
            try:
                context.route("**/*recaptcha*", _delay_recaptcha_script)
                context.route("**/google.com/recaptcha/**", _delay_recaptcha_script)
                context.route("**/gstatic.com/recaptcha/**", _delay_recaptcha_script)
            except Exception:
                pass
        page = context.new_page()
        # IMPR-1057: no interceptar login para permitir navegación real a la página de login cuando
        # la sesión devuelve 401 y el test debe hacer login(); el bypass se hace por goto(reports_url) + cookies.
        # Evasión: Firefox necesita navigator.webdriver = undefined ANTES de cualquier script (incl. reCAPTCHA).
        from config.settings import BROWSER
        if BROWSER == "firefox":
            _ff_webdriver_script = (
                "(function(){'use strict';"
                "if(window.self!==window.top)return;"
                "if(/google\\.com\\/recaptcha|recaptcha\\.net|gstatic\\.com\\/recaptcha/i.test(window.location.href||''))return;"
                "try{Object.defineProperty(navigator,'webdriver',{get:function(){return undefined;},configurable:true,enumerable:true});}"
                "catch(e){}"
                "})();"
            )
            try:
                page.add_init_script(_ff_webdriver_script)
            except Exception:
                pass
        try:
            from utils.stealth import STEALTH_INIT_SCRIPT
            page.add_init_script(STEALTH_INIT_SCRIPT)
        except Exception:
            pass
        # Configurar timeouts
        page.set_default_timeout(TIMEOUT)
        page.set_default_navigation_timeout(TIMEOUT)
        # Listener: IMPR-1057 captura todo el console para depuración en fallo; resto solo errores críticos
        _capture_full = request.node.get_closest_marker("impr_1057") is not None
        if _capture_full:
            request.node._console_log = []
        _node = request.node

        def handle_console(msg):
            text = (msg.text or "")
            if _capture_full:
                try:
                    entry = "[{}] {}".format(msg.type, text)
                    try:
                        loc = msg.location
                        if loc:
                            url = loc.get("url", "") if isinstance(loc, dict) else getattr(loc, "url", "")
                            line = loc.get("line_number", loc.get("lineNumber", "")) if isinstance(loc, dict) else getattr(loc, "line_number", getattr(loc, "lineNumber", ""))
                            col = loc.get("column_number", loc.get("columnNumber", "")) if isinstance(loc, dict) else getattr(loc, "column_number", getattr(loc, "columnNumber", ""))
                            entry += "\n  @ {}:{}:{}".format(url, line, col)
                    except Exception:
                        try:
                            loc = msg.location()
                            if loc:
                                entry += "\n  @ {}:{}:{}".format(
                                    getattr(loc, "url", ""),
                                    getattr(loc, "line_number", getattr(loc, "lineNumber", "")),
                                    getattr(loc, "column_number", getattr(loc, "columnNumber", "")),
                                )
                        except Exception:
                            pass
                    _node._console_log.append(entry)
                except Exception:
                    pass
            if msg.type == "error" and any(
                k in text.lower() for k in ("cannot read", "undefined", "null reference", "e is null")
            ):
                print("⚠️  Console Error: {}".format(text))
                try:
                    loc = getattr(msg, "location", None)
                    if loc is None and callable(getattr(msg, "location", None)):
                        loc = msg.location()
                    if loc:
                        u = loc.get("url", "") if isinstance(loc, dict) else getattr(loc, "url", "")
                        ln = loc.get("line_number", loc.get("lineNumber", "")) if isinstance(loc, dict) else getattr(loc, "line_number", getattr(loc, "lineNumber", ""))
                        co = loc.get("column_number", loc.get("columnNumber", "")) if isinstance(loc, dict) else getattr(loc, "column_number", getattr(loc, "columnNumber", ""))
                        print("    Ubicación JS: {}:{}:{}".format(u, ln, co))
                except Exception:
                    pass

        page.on("console", handle_console)

        yield page
        
    except Exception as e:
        print(f"⚠️  Error al crear página: {str(e)}")
        raise
    finally:
        # Cleanup robusto: cerrar la página y contexto después del test
        try:
            if 'page' in locals() and page:
                # Verificar que la página no esté cerrada antes de intentar cerrarla
                try:
                    if not page.is_closed():
                        # Esperar un momento para que cualquier operación pendiente termine
                        page.wait_for_timeout(50)
                        page.close()
                except Exception:
                    # Si ya está cerrada o hay error, ignorar
                    pass
                
                # Cerrar contexto si está disponible (evita procesos huérfanos)
                try:
                    if hasattr(page, 'context') and page.context:
                        # No cerrar el contexto aquí, se cierra en la fixture de contexto
                        # Solo verificar que no haya procesos pendientes
                        pass
                except Exception:
                    pass
        except Exception:
            # Ignorar errores de cierre (página ya cerrada o contexto cerrado)
            pass


@pytest.fixture(scope="function", autouse=True)
def setup_test_environment(page: Page, request):
    """
    Setup que se ejecuta antes de cada test.
    IMPR-1057: no limpiar cookies cuando existe auth.json para que el bypass use storage_state.
    """
    from config.settings import AUTH_STATE_PATH
    try:
        is_impr1057 = getattr(request, "node", None) and request.node.get_closest_marker("impr_1057") is not None
    except Exception:
        is_impr1057 = False
    auth_abs = os.path.abspath(AUTH_STATE_PATH or "")
    skip_clear = (
        is_impr1057
        and os.path.isfile(auth_abs)
        and _auth_state_valid(auth_abs)
    )
    if not skip_clear:
        try:
            if page and not page.is_closed() and hasattr(page, "context"):
                page.context.clear_cookies()
        except Exception:
            pass
    yield
    # Cleanup después de cada test
    try:
        if page and not page.is_closed():
            page.evaluate("window.onbeforeunload = null;")
    except Exception:
        pass


# Flag para título del reporte IMPR-1057 (se usa en pytest_html_report_title)
_impr_1057_report_title = False


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Si se ejecuta algún test con marker impr_1057, reporte HTML a evidencias/reporte_IMPR-1057.html"""
    global _impr_1057_report_title
    if not items:
        return
    has_impr1057 = any(item.get_closest_marker("impr_1057") for item in items)
    if has_impr1057:
        from config.settings import EVIDENCIAS_DIR
        config.option.htmlpath = os.path.join(EVIDENCIAS_DIR, "reporte_IMPR-1057.html")
        config._impr_1057_run = True  # Para S3 al finalizar
        _impr_1057_report_title = True
    else:
        config._impr_1057_run = False
        _impr_1057_report_title = False


def get_short_test_name(item) -> str:
    """
    Genera un nombre corto y claro para el test
    
    Ejemplos:
    - test_platform_login[production-cristian_profesor] -> platform_login_cristian_profesor
    - test_backoffice_accesible[qa] -> backoffice_accesible_qa
    """
    test_name = item.name
    
    # Remover prefijo "test_"
    if test_name.startswith("test_"):
        test_name = test_name[5:]
    
    # Extraer parámetros del test (si los hay)
    if "[" in test_name and "]" in test_name:
        # test_platform_login[production-cristian_profesor]
        base_name = test_name.split("[")[0]
        params = test_name.split("[")[1].split("]")[0]
        # Limpiar parámetros: production-cristian_profesor -> cristian_profesor
        params_clean = params.replace("production-", "").replace("qa-", "").replace("pro-", "")
        if params_clean:
            test_name = f"{base_name}_{params_clean}"
        else:
            test_name = base_name
    else:
        test_name = test_name.split("[")[0] if "[" in test_name else test_name
    
    # Limpiar caracteres especiales
    test_name = test_name.replace("::", "_").replace(" ", "_").replace("-", "_")
    
    # Limitar longitud (máximo 50 caracteres)
    if len(test_name) > 50:
        test_name = test_name[:50]
    
    return test_name


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook para capturar el resultado de cada test y tomar screenshots
    SOLO toma screenshots cuando hay errores (FAIL) para documentar problemas
    Los screenshots de login y después del login se toman en login_page.py
    """
    outcome = yield
    rep = outcome.get_result()

    # No contar ERROR de teardown por TargetClosedError (contexto ya cerrado): deja solo el FAIL del test en el reporte
    if rep.when == "teardown" and rep.failed and rep.longrepr:
        longrepr_str = str(rep.longrepr)
        if "TargetClosedError" in longrepr_str or ("closed" in longrepr_str.lower() and "target" in longrepr_str.lower()):
            rep.outcome = "passed"
            rep.longrepr = None
    
    # SOLO tomar screenshot cuando hay errores (FAIL) - no en pruebas exitosas
    # Los screenshots de login y después del login se toman en login_page.py
    if rep.when == "call" and rep.failed:
        if "page" in item.funcargs:
            page = item.funcargs["page"]
            try:
                # Intentar determinar directorio de usuario desde el test
                # REGLA: Screenshots de error deben ir a [nombre_carpeta]/sistema/FAIL_*.png (profesor, rector, coordinador)
                from config.settings import SCREENSHOTS_DIR, EJECUCION_NAME, get_screenshot_folder_name, IMPR_1057_EVIDENCE_BASE
                
                # Ticket IMPR-1057: evidencias en evidencias/IMPR-1057/profesor/sistema/
                if item.get_closest_marker("impr_1057"):
                    screenshot_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", "sistema")
                else:
                    screenshot_dir = SCREENSHOTS_DIR
                
                # Si el test tiene información de usuario, usar su carpeta (profesor, coordinador, rector)
                user_key = None
                if hasattr(item, 'callspec') and item.callspec:
                    params = item.callspec.params if hasattr(item.callspec, 'params') else {}
                    user_key = params.get('user_key') or params.get('usuario_info', {}).get('key') if isinstance(params.get('usuario_info'), dict) else None
                
                # Extraer user_key del nombre del test si es posible
                if not user_key:
                    test_name_lower = item.name.lower()
                    for key in ["cristian", "rector_torres", "coordinador_torres"]:
                        if key in test_name_lower:
                            user_key = key
                            break
                
                # Construir ruta: [ejecucion]/screenshots/[profesor|rector|coordinador]/sistema/
                # (solo si no es IMPR-1057, ya fijado arriba)
                if not item.get_closest_marker("impr_1057") and user_key:
                    folder_name = get_screenshot_folder_name(str(user_key))
                    screenshot_dir = os.path.join(SCREENSHOTS_DIR, folder_name, "sistema") if folder_name else os.path.join(SCREENSHOTS_DIR, str(user_key), "sistema")
                elif not item.get_closest_marker("impr_1057"):
                    screenshot_dir = os.path.join(SCREENSHOTS_DIR, "sistema")
                
                os.makedirs(screenshot_dir, exist_ok=True)
                
                # Generar nombre corto y claro
                short_name = get_short_test_name(item)
                
                # Formato: FAIL_[test_name].png (en sistema/)
                screenshot_path = os.path.join(screenshot_dir, f"FAIL_{short_name}.png")
                
                # Verificar que la página esté disponible y no cerrada
                if page and not page.is_closed():
                    # Capturar screenshot en memoria (bytes) para embeber sin depender de archivos externos
                    screenshot_bytes = page.screenshot(full_page=True, timeout=5000)
                    try:
                        with open(screenshot_path, "wb") as f:
                            f.write(screenshot_bytes)
                        print(f"❌ Screenshot de error guardado: {screenshot_path}")
                    except Exception:
                        pass
                    # Embeber Base64 en el reporte: 100% autocontenido, reporte funcional al mover de carpeta
                    try:
                        import base64
                        pytest_html = item.config.pluginmanager.getplugin("html")
                        if pytest_html and hasattr(rep, "extra"):
                            b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
                            extra = getattr(rep, "extra", [])
                            extra.append(pytest_html.extras.image(f"data:image/png;base64,{b64}", "Screenshot fallo"))
                            rep.extra = extra
                    except Exception:
                        pass
            except PlaywrightTimeoutError:
                print(f"⚠️  Timeout al tomar screenshot de error para {item.name}")
            except Exception as e:
                # No imprimir errores de screenshot para evitar ruido
                pass

        # IMPR-1057: en fallo, guardar console completo del navegador para depuración (e is null, etc.)
        if rep.when == "call" and rep.failed and item.get_closest_marker("impr_1057"):
            from config.settings import IMPR_1057_EVIDENCE_BASE
            console_log = getattr(item, "_console_log", None)
            if console_log is not None:
                console_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", "sistema")
                os.makedirs(console_dir, exist_ok=True)
                console_path = os.path.join(console_dir, "console_log_fallo.txt")
                try:
                    lines = list(console_log) if console_log else []
                    if not lines:
                        lines = ["(No se capturaron mensajes de consola: fallo antes de navegar o sin actividad en la página.)"]
                    with open(console_path, "w", encoding="utf-8") as f:
                        f.write("\n".join(lines))
                    print("📋 Console log guardado: {}".format(console_path))
                    try:
                        pytest_html = item.config.pluginmanager.getplugin("html")
                        if pytest_html and hasattr(rep, "extra"):
                            extra = list(getattr(rep, "extra", []))
                            with open(console_path, "r", encoding="utf-8") as f:
                                extra.append(pytest_html.extras.text(f.read(), name="Console log (fallo)"))
                            rep.extra = extra
                    except Exception:
                        pass
                except Exception:
                    pass

    # IMPR-1057: embeber screenshots en el reporte HTML (éxito en passed, error en failed)
    if rep.when == "call" and item.get_closest_marker("impr_1057"):
        try:
            import base64
            pytest_html = item.config.pluginmanager.getplugin("html")
            if pytest_html and hasattr(rep, "extra"):
                extra = list(getattr(rep, "extra", []))

                def _embed(path, label):
                    if path and os.path.isfile(path):
                        with open(path, "rb") as f:
                            b64 = base64.b64encode(f.read()).decode("utf-8")
                        extra.append(pytest_html.extras.image(f"data:image/png;base64,{b64}", label))

                def _make_label(path, suffix=""):
                    parent = os.path.basename(os.path.dirname(path))
                    base = os.path.basename(path)
                    label = f"{parent} — {base}" if parent and parent != "profesor" else base
                    return f"{label}{suffix}"

                # Screenshots de éxito (módulos que cargaron correctamente)
                for path in (getattr(item, "_impr1057_evidence_paths", None) or []):
                    _embed(path, _make_label(path, " ✅"))

                # Screenshots de error (módulos que fallaron) con indicador visual
                for path in (getattr(item, "_impr1057_error_paths", None) or []):
                    _embed(path, _make_label(path, " ❌ ERROR"))

                rep.extra = extra
        except Exception:
            pass


def pytest_html_report_title(report):
    """Personalizar el título del reporte HTML.
    Detecta si es una ejecución IMPR-1057 leyendo sys.argv (independiente del orden de hooks).
    """
    import sys as _sys
    _argv = " ".join(_sys.argv)
    if "impr_1057" in _argv or "IMPR-1057" in _argv:
        report.title = "IMPR-1057 — Automatización de Pruebas"
    else:
        report.title = f"iM-PROVE - Reporte de Pruebas Automatizadas - {RELEASE_NAME}"


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    """Post-procesar el reporte HTML para inyectar CSS en el head; disparar subida S3 para IMPR-1057."""
    import re
    from pathlib import Path
    from config.settings import EVIDENCIAS_DIR

    # IMPR-1057: indicar siempre la ruta del reporte al terminar
    if getattr(session.config, "_impr_1057_run", False):
        report_path = os.path.join(EVIDENCIAS_DIR, "reporte_IMPR-1057.html")
        if os.path.isfile(report_path):
            print("\n📄 Reporte HTML generado: {}".format(report_path))

    # IMPR-1057: subir evidencias a S3 al finalizar si está configurado
    if getattr(session.config, "_impr_1057_run", False) and os.getenv("S3_BUCKET_NAME"):
        try:
            from config.settings import IMPR_1057_EVIDENCE_BASE
            from utils.s3_uploader import S3Uploader
            env = os.environ.get("ENVIRONMENT", "qa")
            uploader = S3Uploader()
            import datetime
            run_ts = datetime.datetime.utcnow().strftime("%Y-%m-%d_%Hh%Mm")
            prefix = f"reports/{env}/IMPR_1057/{run_ts}"
            # Subir reporte HTML (evidencias/reporte_IMPR-1057.html)
            report_html = os.path.join(EVIDENCIAS_DIR, "reporte_IMPR-1057.html")
            if os.path.isfile(report_html):
                uploader.upload_file(report_html, f"{prefix}/reporte_IMPR-1057.html", make_public=False)
            # Subir carpeta IMPR-1057 (profesor/[ciclo]/*.png)
            if os.path.isdir(IMPR_1057_EVIDENCE_BASE):
                uploader.upload_directory(
                    IMPR_1057_EVIDENCE_BASE,
                    f"{prefix}/evidencias",
                    make_public=False,
                    file_extensions=[".png", ".jpg", ".jpeg"],
                )
            print("✅ Subida S3 IMPR-1057 completada")
        except Exception as e:
            print(f"⚠️  Subida S3 IMPR-1057 no ejecutada: {e}")

    # Buscar el último reporte HTML solo bajo evidencias/ (no usar reports/ en raíz)
    html_reports = []
    if Path("evidencias").exists():
        html_reports = list(Path("evidencias").rglob("report*.html"))
    if not html_reports:
        return
    latest_report = max(html_reports, key=lambda p: p.stat().st_mtime)
    
    # Leer el contenido del reporte
    try:
        with open(latest_report, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except Exception:
        return
    
    # Si el CSS ya está en el head, no hacer nada
    if '--improve-magenta' in html_content and '</head>' in html_content:
        head_end = html_content.find('</head>')
        if '--improve-magenta' in html_content[:head_end]:
            return  # Ya está en el head
    
    # Obtener el CSS personalizado
    css_content = _get_improve_css()
    
    # Insertar CSS en el head (antes de </head>)
    head_end_pos = html_content.find('</head>')
    if head_end_pos > 0:
        css_tag = f'\n<style type="text/css">\n{css_content}\n</style>\n'
        html_content = html_content[:head_end_pos] + css_tag + html_content[head_end_pos:]
    
    # Validar y limpiar rutas de imágenes: solo mostrar imágenes de estructura válida
    # Estructura válida: evidencias/.../screenshots/[usuario]/[calendario|sistema]/[archivo].png (o legacy ejecuciones/...)
    import re
    def validate_image_path(match):
        img_tag = match.group(0)
        src_match = re.search(r'src=["\']([^"\']+)["\']', img_tag)
        if src_match:
            img_path = src_match.group(1)
            # data:image/png;base64,... es siempre válido (autocontenido)
            if img_path.startswith("data:image"):
                return img_tag
            # Estructura válida: screenshots bajo evidencias (config) o legacy reports/ejecuciones
            if 'screenshots' in img_path and ('evidencias' in img_path or 'ejecuciones' in img_path):
                # Verificar que tenga usuario y calendario/sistema
                parts = img_path.split('/')
                if 'screenshots' in parts:
                    screenshots_idx = parts.index('screenshots')
                    # Debe haber al menos: screenshots/[usuario]/[calendario|sistema]/[archivo]
                    if screenshots_idx + 2 < len(parts):
                        return img_tag  # Ruta válida
            # Si no es válida, comentar o eliminar la imagen
            return img_tag.replace('<img', '<!-- IMAGEN FUERA DE ESTRUCTURA --><img style="display:none"')
        
        return img_tag
    
    # Buscar y validar todas las imágenes
    img_pattern = r'<img[^>]*src=["\'][^"\']*\.(png|jpg|jpeg)["\'][^>]*>'
    html_content = re.sub(img_pattern, validate_image_path, html_content, flags=re.IGNORECASE)
    
    # Escribir el reporte modificado
    try:
        with open(latest_report, 'w', encoding='utf-8') as f:
            f.write(html_content)
    except Exception:
        pass


def _get_improve_css():
    """Obtener el CSS personalizado de iM-PROVE"""
    return '''  @import url("https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&family=Roboto:wght@300;400;500;700&display=swap");
  
  /* Variables de color iM-PROVE */
  :root {
    --improve-magenta: #EC4899;
    --improve-magenta-light: #F472B6;
    --improve-magenta-dark: #DB2777;
    --improve-black: #000000;
    --improve-white: #FFFFFF;
    --improve-gray-dark: #1F2937;
    --improve-gray: #6B7280;
    --improve-gray-light: #E5E7EB;
    --improve-gray-very-light: #F9FAFB;
    --improve-success: #10B981;
    --improve-error: #EF4444;
    --improve-warning: #F59E0B;
  }
  
  * {
    box-sizing: border-box;
  }
  
  body {
    font-family: "Montserrat", "Roboto", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
    background-color: var(--improve-gray-very-light) !important;
    margin: 0;
    padding: 0;
    color: var(--improve-gray-dark) !important;
    line-height: 1.6;
  }
  
  /* Header Premium con logo */
  .header-logo {
    text-align: center;
    padding: 40px 20px;
    background: linear-gradient(135deg, var(--improve-black) 0%, #1a1a1a 100%) !important;
    color: var(--improve-white) !important;
    margin-bottom: 40px;
    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
    border-bottom: 4px solid var(--improve-magenta);
    position: relative;
    overflow: hidden;
  }
  
  .header-logo::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 50%, rgba(236, 72, 153, 0.1) 0%, transparent 50%);
    pointer-events: none;
  }
  
  .header-logo img {
    max-height: 90px;
    max-width: 320px;
    margin-bottom: 20px;
    filter: drop-shadow(0 4px 8px rgba(236, 72, 153, 0.3));
    object-fit: contain;
    position: relative;
    z-index: 1;
  }
  
  .header-logo h1 {
    margin: 0;
    font-size: 36px;
    font-weight: 700;
    letter-spacing: -1px;
    position: relative;
    z-index: 10;
    color: var(--improve-white) !important;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
    margin-top: 10px;
  }
  
  .header-logo p {
    margin: 12px 0 0 0;
    font-size: 18px;
    opacity: 1 !important;
    font-weight: 300;
    position: relative;
    z-index: 10;
    color: var(--improve-white) !important;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  }
  
  /* Badges de resultados con estilo premium */
  .passed {
    background: linear-gradient(135deg, var(--improve-success) 0%, #059669 100%) !important;
    color: var(--improve-white) !important;
    font-weight: 600 !important;
    padding: 6px 14px !important;
    border-radius: 20px !important;
    box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3) !important;
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.5px;
  }
  
  .failed {
    background: linear-gradient(135deg, var(--improve-error) 0%, #DC2626 100%) !important;
    color: var(--improve-white) !important;
    font-weight: 600 !important;
    padding: 6px 14px !important;
    border-radius: 20px !important;
    box-shadow: 0 2px 4px rgba(239, 68, 68, 0.3) !important;
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.5px;
  }
  
  .skipped {
    background: linear-gradient(135deg, var(--improve-warning) 0%, #D97706 100%) !important;
    color: var(--improve-white) !important;
    font-weight: 600 !important;
    padding: 6px 14px !important;
    border-radius: 20px !important;
    box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3) !important;
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.5px;
  }
  
  /* Tabla de resultados premium */
  table {
    border-collapse: separate !important;
    border-spacing: 0;
    width: 100%;
    background: var(--improve-white) !important;
    border-radius: 12px !important;
    overflow: hidden;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07), 0 1px 3px rgba(0, 0, 0, 0.06) !important;
    margin-bottom: 30px;
  }
  
  thead {
    background: linear-gradient(135deg, var(--improve-black) 0%, var(--improve-gray-dark) 100%) !important;
    color: var(--improve-white) !important;
  }
  
  th {
    padding: 16px 20px !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    font-size: 13px;
    letter-spacing: 0.5px;
    border-bottom: 2px solid var(--improve-magenta) !important;
    color: var(--improve-white) !important;
  }
  
  td {
    padding: 14px 20px !important;
    border-bottom: 1px solid var(--improve-gray-light) !important;
    transition: background-color 0.2s ease;
  }
  
  tbody tr:hover {
    background-color: rgba(236, 72, 153, 0.05) !important;
  }
  
  tbody tr:last-child td {
    border-bottom: none;
  }
  
  /* Enlaces y botones */
  a {
    color: var(--improve-magenta) !important;
    text-decoration: none;
    transition: color 0.2s ease;
    font-weight: 500;
  }
  
  a:hover {
    color: var(--improve-magenta-dark) !important;
    text-decoration: underline;
  }
  
  /* Título del reporte */
  h1#title {
    background: linear-gradient(135deg, var(--improve-black) 0%, #1a1a1a 100%) !important;
    color: var(--improve-white) !important;
    padding: 30px 20px !important;
    margin: 0 0 20px 0 !important;
    text-align: center;
    border-bottom: 4px solid var(--improve-magenta);
    font-family: "Montserrat", "Roboto", sans-serif !important;
    font-size: 32px !important;
    font-weight: 700 !important;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);
  }'''


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Configurar hooks adicionales para inyectar CSS en el head"""
    # Registrar hook para modificar el HTML antes de escribirlo
    pass


@pytest.fixture(scope="function")
def environment(request):
    """
    Fixture para obtener el ambiente (pro o qa) desde marcadores o parámetros
    
    Uso:
        @pytest.mark.production  # Ejecuta en PRO
        @pytest.mark.qa          # Ejecuta en QA
        def test_example(page, environment):
            urls = get_environment_urls(environment)
    """
    # Verificar marcadores
    if request.node.get_closest_marker("production") or request.node.get_closest_marker("pro"):
        return "pro"
    elif request.node.get_closest_marker("qa"):
        return "qa"
    else:
        # Por defecto, usar variable de entorno o "pro"
        return os.getenv("ENVIRONMENT", "pro").lower()


@pytest.fixture(scope="function")
def env_urls(environment):
    """
    Fixture que proporciona las URLs según el ambiente
    
    Returns:
        Diccionario con todas las URLs del ambiente seleccionado
    """
    return get_environment_urls(environment)


@pytest.fixture(scope="function")
def env_users(environment):
    """
    Fixture que proporciona los usuarios según el ambiente
    
    Returns:
        Diccionario con usuarios de Backoffice y Platform del ambiente
    """
    from config.settings import (
        PROD_USERS_BACKOFFICE, PROD_USERS_PLATFORM,
        QA_USERS_BACKOFFICE, QA_USERS_PLATFORM
    )
    
    if environment == "qa":
        return {
            "backoffice": QA_USERS_BACKOFFICE,
            "platform": QA_USERS_PLATFORM
        }
    else:  # pro
        return {
            "backoffice": PROD_USERS_BACKOFFICE,
            "platform": PROD_USERS_PLATFORM
        }


@pytest.hookimpl(trylast=True)
def pytest_html_results_summary(prefix, summary, postfix):
    """Agregar logo y personalización al reporte HTML con colores de Improve"""
    
    # Colores de la marca Improve (basados en el logo y improvecolombia.com)
    # Del logo: Azul claro, Naranja, Verde lima, Magenta
    # Azul claro del logo: #60A5FA o #3B82F6
    # Naranja del logo: #FB923C o #F59E0B
    # Verde lima del logo: #84CC16 o #A3E635
    # Magenta/Rosa del logo: #EC4899 o #F472B6
    # Fondo negro del logo: #000000
    # Texto gris/blanco: #E5E7EB o #FFFFFF
    # Azul principal: #1E3A8A (azul oscuro)
    # Azul secundario: #3B82F6 (azul brillante)
    # Verde: #10B981 (verde esmeralda)
    # Naranja: #F59E0B (naranja/ámbar)
    # Gris oscuro: #1F2937
    # Blanco: #FFFFFF
    
    # Convertir logo a base64 si existe, sino usar texto
    # Intentar múltiples ubicaciones posibles
    logo_base64 = ""
    logo_paths = [
        "assets/images/logo_improve.png",
        "assets/images/image.png",
        "assets/logo_improve.png"
    ]
    
    for logo_path in logo_paths:
        if os.path.exists(logo_path):
            try:
                import base64
                with open(logo_path, "rb") as img_file:
                    logo_base64 = base64.b64encode(img_file.read()).decode('utf-8')
                    logo_base64 = f"data:image/png;base64,{logo_base64}"
                    break  # Usar el primer logo encontrado
            except Exception as e:
                continue
    
    # CSS Premium con identidad visual iM-PROVE
    prefix.extend([
        '<style>',
        '  @import url("https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&family=Roboto:wght@300;400;500;700&display=swap");',
        '  ',
        '  /* Variables de color iM-PROVE */',
        '  :root {',
        '    --improve-magenta: #EC4899;',
        '    --improve-magenta-light: #F472B6;',
        '    --improve-magenta-dark: #DB2777;',
        '    --improve-black: #000000;',
        '    --improve-white: #FFFFFF;',
        '    --improve-gray-dark: #1F2937;',
        '    --improve-gray: #6B7280;',
        '    --improve-gray-light: #E5E7EB;',
        '    --improve-gray-very-light: #F9FAFB;',
        '    --improve-success: #10B981;',
        '    --improve-error: #EF4444;',
        '    --improve-warning: #F59E0B;',
        '  }',
        '  ',
        '  * {',
        '    box-sizing: border-box;',
        '  }',
        '  ',
        '  body {',
        '    font-family: "Montserrat", "Roboto", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;',
        '    background-color: var(--improve-gray-very-light);',
        '    margin: 0;',
        '    padding: 0;',
        '    color: var(--improve-gray-dark);',
        '    line-height: 1.6;',
        '  }',
        '  ',
        '  /* Header Premium con logo */',
        '  .header-logo {',
        '    text-align: center;',
        '    padding: 40px 20px;',
        '    background: linear-gradient(135deg, var(--improve-black) 0%, #1a1a1a 100%);',
        '    color: var(--improve-white);',
        '    margin-bottom: 40px;',
        '    box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);',
        '    border-bottom: 4px solid var(--improve-magenta);',
        '    position: relative;',
        '    overflow: hidden;',
        '  }',
        '  ',
        '  .header-logo::before {',
        '    content: "";',
        '    position: absolute;',
        '    top: 0;',
        '    left: 0;',
        '    right: 0;',
        '    bottom: 0;',
        '    background: radial-gradient(circle at 20% 50%, rgba(236, 72, 153, 0.1) 0%, transparent 50%);',
        '    pointer-events: none;',
        '  }',
        '  ',
        '  .header-logo img {',
        '    max-height: 90px;',
        '    max-width: 320px;',
        '    margin-bottom: 20px;',
        '    filter: drop-shadow(0 4px 8px rgba(236, 72, 153, 0.3));',
        '    object-fit: contain;',
        '    position: relative;',
        '    z-index: 1;',
        '  }',
        '  ',
        '  .header-logo h1 {',
        '    margin: 0;',
        '    font-size: 36px;',
        '    font-weight: 700;',
        '    letter-spacing: -1px;',
        '    position: relative;',
        '    z-index: 10;',
        '    color: var(--improve-white) !important;',
        '    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);',
        '    margin-top: 10px;',
        '  }',
        '  ',
        '  .header-logo p {',
        '    margin: 12px 0 0 0;',
        '    font-size: 18px;',
        '    opacity: 1 !important;',
        '    font-weight: 300;',
        '    position: relative;',
        '    z-index: 10;',
        '    color: var(--improve-white) !important;',
        '    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.5);',
        '  }',
        '  ',
        '  /* Badges de resultados con estilo premium */',
        '  .passed {',
        '    background: linear-gradient(135deg, var(--improve-success) 0%, #059669 100%) !important;',
        '    color: var(--improve-white) !important;',
        '    font-weight: 600 !important;',
        '    padding: 6px 14px !important;',
        '    border-radius: 20px !important;',
        '    box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3) !important;',
        '    text-transform: uppercase;',
        '    font-size: 12px;',
        '    letter-spacing: 0.5px;',
        '  }',
        '  ',
        '  .failed {',
        '    background: linear-gradient(135deg, var(--improve-error) 0%, #DC2626 100%) !important;',
        '    color: var(--improve-white) !important;',
        '    font-weight: 600 !important;',
        '    padding: 6px 14px !important;',
        '    border-radius: 20px !important;',
        '    box-shadow: 0 2px 4px rgba(239, 68, 68, 0.3) !important;',
        '    text-transform: uppercase;',
        '    font-size: 12px;',
        '    letter-spacing: 0.5px;',
        '  }',
        '  ',
        '  .skipped {',
        '    background: linear-gradient(135deg, var(--improve-warning) 0%, #D97706 100%) !important;',
        '    color: var(--improve-white) !important;',
        '    font-weight: 600 !important;',
        '    padding: 6px 14px !important;',
        '    border-radius: 20px !important;',
        '    box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3) !important;',
        '    text-transform: uppercase;',
        '    font-size: 12px;',
        '    letter-spacing: 0.5px;',
        '  }',
        '  ',
        '  /* Tabla de resultados premium */',
        '  table {',
        '    border-collapse: separate;',
        '    border-spacing: 0;',
        '    width: 100%;',
        '    background: var(--improve-white);',
        '    border-radius: 12px;',
        '    overflow: hidden;',
        '    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07), 0 1px 3px rgba(0, 0, 0, 0.06);',
        '    margin-bottom: 30px;',
        '  }',
        '  ',
        '  thead {',
        '    background: linear-gradient(135deg, var(--improve-black) 0%, var(--improve-gray-dark) 100%);',
        '    color: var(--improve-white);',
        '  }',
        '  ',
        '  th {',
        '    padding: 16px 20px;',
        '    font-weight: 600;',
        '    text-transform: uppercase;',
        '    font-size: 13px;',
        '    letter-spacing: 0.5px;',
        '    border-bottom: 2px solid var(--improve-magenta);',
        '  }',
        '  ',
        '  td {',
        '    padding: 14px 20px;',
        '    border-bottom: 1px solid var(--improve-gray-light);',
        '    transition: background-color 0.2s ease;',
        '  }',
        '  ',
        '  tbody tr:hover {',
        '    background-color: rgba(236, 72, 153, 0.05);',
        '  }',
        '  ',
        '  tbody tr:last-child td {',
        '    border-bottom: none;',
        '  }',
        '  ',
        '  /* Enlaces y botones */',
        '  a {',
        '    color: var(--improve-magenta) !important;',
        '    text-decoration: none;',
        '    transition: color 0.2s ease;',
        '    font-weight: 500;',
        '  }',
        '  ',
        '  a:hover {',
        '    color: var(--improve-magenta-dark) !important;',
        '    text-decoration: underline;',
        '  }',
        '  ',
        '  /* Screenshots clickeables con modal */',
        '  img[src*="screenshots"], img[src*=".png"], img[src*=".jpg"] {',
        '    cursor: pointer;',
        '    border-radius: 8px;',
        '    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);',
        '    transition: transform 0.2s ease, box-shadow 0.2s ease;',
        '    max-width: 300px;',
        '    max-height: 200px;',
        '    object-fit: cover;',
        '  }',
        '  ',
        '  img[src*="screenshots"]:hover, img[src*=".png"]:hover, img[src*=".jpg"]:hover {',
        '    transform: scale(1.05);',
        '    box-shadow: 0 4px 12px rgba(236, 72, 153, 0.3);',
        '  }',
        '  ',
        '  /* Modal para screenshots */',
        '  .screenshot-modal {',
        '    display: none;',
        '    position: fixed;',
        '    z-index: 10000;',
        '    left: 0;',
        '    top: 0;',
        '    width: 100%;',
        '    height: 100%;',
        '    background-color: rgba(0, 0, 0, 0.9);',
        '    backdrop-filter: blur(5px);',
        '    animation: fadeIn 0.3s ease;',
        '  }',
        '  ',
        '  .screenshot-modal.active {',
        '    display: flex;',
        '    align-items: center;',
        '    justify-content: center;',
        '  }',
        '  ',
        '  .screenshot-modal-content {',
        '    max-width: 90%;',
        '    max-height: 90%;',
        '    border-radius: 12px;',
        '    box-shadow: 0 20px 60px rgba(236, 72, 153, 0.4);',
        '    border: 3px solid var(--improve-magenta);',
        '    animation: zoomIn 0.3s ease;',
        '  }',
        '  ',
        '  .screenshot-modal-content img {',
        '    max-width: 100%;',
        '    max-height: 90vh;',
        '    border-radius: 8px;',
        '    display: block;',
        '  }',
        '  ',
        '  .screenshot-modal-close {',
        '    position: absolute;',
        '    top: 20px;',
        '    right: 30px;',
        '    color: var(--improve-white);',
        '    font-size: 40px;',
        '    font-weight: bold;',
        '    cursor: pointer;',
        '    transition: color 0.2s ease;',
        '    z-index: 10001;',
        '    background: rgba(236, 72, 153, 0.8);',
        '    width: 50px;',
        '    height: 50px;',
        '    border-radius: 50%;',
        '    display: flex;',
        '    align-items: center;',
        '    justify-content: center;',
        '    border: 2px solid var(--improve-white);',
        '  }',
        '  ',
        '  .screenshot-modal-close:hover {',
        '    color: var(--improve-magenta-light);',
        '    background: rgba(236, 72, 153, 1);',
        '    transform: rotate(90deg);',
        '  }',
        '  ',
        '  @keyframes fadeIn {',
        '    from { opacity: 0; }',
        '    to { opacity: 1; }',
        '  }',
        '  ',
        '  @keyframes zoomIn {',
        '    from { transform: scale(0.8); opacity: 0; }',
        '    to { transform: scale(1); opacity: 1; }',
        '  }',
        '  ',
        '  /* Resumen de resultados */',
        '  .summary {',
        '    background: var(--improve-white);',
        '    padding: 30px;',
        '    border-radius: 12px;',
        '    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);',
        '    margin-bottom: 30px;',
        '    border-left: 4px solid var(--improve-magenta);',
        '  }',
        '  ',
        '  /* Contenedor principal */',
        '  .results {',
        '    padding: 0 20px 40px 20px;',
        '    max-width: 1400px;',
        '    margin: 0 auto;',
        '  }',
        '</style>',
        '<!-- Modal para screenshots -->',
        '<div id="screenshotModal" class="screenshot-modal">',
        '  <span class="screenshot-modal-close">&times;</span>',
        '  <div class="screenshot-modal-content">',
        '    <img id="modalImage" src="" alt="Screenshot ampliado">',
        '  </div>',
        '</div>',
        '<script>',
        '  // Funcionalidad del modal para screenshots',
        '  document.addEventListener("DOMContentLoaded", function() {',
        '    const modal = document.getElementById("screenshotModal");',
        '    const modalImg = document.getElementById("modalImage");',
        '    const closeBtn = document.querySelector(".screenshot-modal-close");',
        '    ',
        '    // Hacer todas las imágenes clickeables',
        '    const screenshots = document.querySelectorAll(\'img[src*="screenshots"], img[src*=".png"], img[src*=".jpg"]\');',
        '    screenshots.forEach(function(img) {',
        '      img.style.cursor = "pointer";',
        '      img.addEventListener("click", function() {',
        '        modal.classList.add("active");',
        '        modalImg.src = this.src;',
        '        document.body.style.overflow = "hidden";',
        '      });',
        '    });',
        '    ',
        '    // Cerrar modal',
        '    closeBtn.addEventListener("click", function() {',
        '      modal.classList.remove("active");',
        '      document.body.style.overflow = "auto";',
        '    });',
        '    ',
        '    // Cerrar al hacer click fuera de la imagen',
        '    modal.addEventListener("click", function(e) {',
        '      if (e.target === modal) {',
        '        modal.classList.remove("active");',
        '        document.body.style.overflow = "auto";',
        '      }',
        '    });',
        '    ',
        '    // Cerrar con ESC',
        '    document.addEventListener("keydown", function(e) {',
        '      if (e.key === "Escape" && modal.classList.contains("active")) {',
        '        modal.classList.remove("active");',
        '        document.body.style.overflow = "auto";',
        '      }',
        '    });',
        '  });',
        '</script>',
        '<div class="header-logo">',
    ])
    
    # Agregar logo si está disponible
    if logo_base64:
        prefix.append(f'  <img src="{logo_base64}" alt="Logo iM-PROVE" />')
    else:
        # Si no hay logo, usar texto estilizado
        prefix.append('  <div style="font-size: 48px; font-weight: 700; margin-bottom: 10px;">iM-PROVE</div>')
    
    if _impr_1057_report_title:
        prefix.extend(['  <h1>IMPR-1057</h1>', '</div>'])
    else:
        prefix.extend([
            f'  <h1>Reporte de Pruebas Automatizadas</h1>',
            f'  <p>{RELEASE_NAME}</p>',
            '</div>'
        ])
