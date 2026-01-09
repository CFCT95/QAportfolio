"""
Configuración global de pytest y fixtures compartidas
Mejoras profesionales para evitar errores técnicos del framework
"""
import pytest
import os
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.settings import BROWSER, HEADLESS, TIMEOUT, RELEASE_NAME, get_environment_urls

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


@pytest.fixture(scope="session")
def browser_type_launch_args():
    """
    Configuración de argumentos para el lanzamiento del navegador
    Optimizado para estabilidad y rendimiento
    """
    args = {
        "headless": HEADLESS,
        "slow_mo": 50 if not HEADLESS else 0,  # Ralentizar ligeramente para estabilidad
    }
    
    # Argumentos adicionales para estabilizar Chromium en macOS
    if BROWSER == "chromium":
        args["args"] = [
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-web-security",
            "--disable-features=IsolateOrigins,site-per-process",
            "--disable-background-timer-throttling",
            "--disable-backgrounding-occluded-windows",
            "--disable-renderer-backgrounding",
        ]
    # Firefox es más estable en macOS y no requiere argumentos especiales
    elif BROWSER == "firefox":
        # Firefox funciona mejor sin argumentos adicionales en macOS
        pass
    
    return args


@pytest.fixture(scope="session")
def browser_context_args():
    """
    Configuración del contexto del navegador
    Optimizado para estabilidad
    IMPORTANTE: No incluir 'record_trace' para evitar tracing automático
    """
    return {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
        "accept_downloads": True,
        # NO incluir record_trace para evitar tracing automático
    }


@pytest.fixture(scope="function")
def page(context) -> Page:
    """
    Fixture que proporciona una nueva página para cada test
    Mejorado para manejar errores técnicos del framework
    """
    try:
        page = context.new_page()
        
        # Configurar timeouts
        page.set_default_timeout(TIMEOUT)
        page.set_default_navigation_timeout(TIMEOUT)
        
        # Listener para capturar errores de consola (solo errores críticos)
        def handle_console(msg):
            if msg.type == "error" and any(keyword in msg.text.lower() 
                                          for keyword in ["cannot read", "undefined", "null reference"]):
                print(f"⚠️  Console Error: {msg.text}")
        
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
def setup_test_environment(page: Page):
    """
    Setup que se ejecuta antes de cada test
    Limpia el estado entre tests
    """
    # Limpiar cookies y storage antes de cada test para evitar problemas de sesión
    try:
        if page and not page.is_closed() and hasattr(page, 'context'):
            page.context.clear_cookies()
    except Exception:
        pass
    
    yield
    
    # Cleanup después de cada test
    try:
        # Limpiar cualquier diálogo abierto
        if page and not page.is_closed():
            page.evaluate("window.onbeforeunload = null;")
    except Exception:
        pass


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
    
    # SOLO tomar screenshot cuando hay errores (FAIL) - no en pruebas exitosas
    # Los screenshots de login y después del login se toman en login_page.py
    if rep.when == "call" and rep.failed:
        if "page" in item.funcargs:
            page = item.funcargs["page"]
            try:
                # Intentar determinar directorio de usuario desde el test
                # REGLA: Screenshots de error deben ir a [usuario]/sistema/FAIL_*.png
                from config.settings import SCREENSHOTS_DIR, EJECUCION_NAME
                
                screenshot_dir = SCREENSHOTS_DIR
                
                # Si el test tiene información de usuario, usar su carpeta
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
                
                # Construir ruta: [ejecucion]/screenshots/[usuario]/sistema/
                if user_key:
                    screenshot_dir = os.path.join(SCREENSHOTS_DIR, str(user_key), "sistema")
                else:
                    # Fallback: usar carpeta sistema genérica
                    screenshot_dir = os.path.join(SCREENSHOTS_DIR, "sistema")
                
                os.makedirs(screenshot_dir, exist_ok=True)
                
                # Generar nombre corto y claro
                short_name = get_short_test_name(item)
                
                # Formato: FAIL_[test_name].png (en sistema/)
                screenshot_path = os.path.join(screenshot_dir, f"FAIL_{short_name}.png")
                
                # Verificar que la página esté disponible y no cerrada
                if page and not page.is_closed():
                    page.screenshot(path=screenshot_path, full_page=True, timeout=5000)
                    print(f"❌ Screenshot de error guardado: {screenshot_path}")
            except PlaywrightTimeoutError:
                print(f"⚠️  Timeout al tomar screenshot de error para {item.name}")
            except Exception as e:
                # No imprimir errores de screenshot para evitar ruido
                pass


@pytest.hookimpl(trylast=True)
def pytest_html_report_title(report):
    """Personalizar el título del reporte HTML"""
    report.title = f"iM-PROVE - Reporte de Pruebas Automatizadas - {RELEASE_NAME}"


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    """Post-procesar el reporte HTML para inyectar CSS en el head"""
    import re
    from pathlib import Path
    
    # Buscar el último reporte HTML generado
    html_reports = list(Path("reports").rglob("report*.html"))
    if not html_reports:
        return
    
    # Obtener el reporte más reciente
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
    # Estructura válida: ejecuciones/[prueba]/screenshots/[usuario]/[calendario|sistema]/[archivo].png
    import re
    def validate_image_path(match):
        img_tag = match.group(0)
        src_match = re.search(r'src=["\']([^"\']+)["\']', img_tag)
        if src_match:
            img_path = src_match.group(1)
            # Verificar que la ruta esté en estructura válida
            if 'ejecuciones' in img_path and 'screenshots' in img_path:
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
    
    prefix.extend([
        f'  <h1>Reporte de Pruebas Automatizadas</h1>',
        f'  <p>{RELEASE_NAME}</p>',
        '</div>'
    ])
