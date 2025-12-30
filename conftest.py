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
        # Cleanup robusto: cerrar la página después del test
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
                os.makedirs("reports/screenshots", exist_ok=True)
                
                # Generar nombre corto y claro
                short_name = get_short_test_name(item)
                
                # Formato: FAIL_platform_login_cristian_profesor.png
                screenshot_path = f"reports/screenshots/FAIL_{short_name}.png"
                
                # Verificar que la página esté disponible y no cerrada
                if page and not page.is_closed():
                    page.screenshot(path=screenshot_path, full_page=True, timeout=5000)
                    print(f"❌ Screenshot de error guardado: FAIL_{short_name}.png")
            except PlaywrightTimeoutError:
                print(f"⚠️  Timeout al tomar screenshot de error para {item.name}")
            except Exception as e:
                # No imprimir errores de screenshot para evitar ruido
                pass


@pytest.hookimpl(trylast=True)
def pytest_html_report_title(report):
    """Personalizar el título del reporte HTML"""
    report.title = f"iM-PROVE - Reporte de Pruebas Automatizadas - {RELEASE_NAME}"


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
    
    # CSS personalizado con colores de Improve
    prefix.extend([
        '<style>',
        '  /* Estilos de Improve - Colores de marca */',
        '  :root {',
        '    --improve-blue-dark: #1E3A8A;',
        '    --improve-blue: #3B82F6;',
        '    --improve-blue-light: #60A5FA;',
        '    --improve-green: #10B981;',
        '    --improve-green-lime: #84CC16;',
        '    --improve-orange: #F59E0B;',
        '    --improve-orange-light: #FB923C;',
        '    --improve-magenta: #EC4899;',
        '    --improve-gray-dark: #1F2937;',
        '    --improve-black: #000000;',
        '    --improve-white: #FFFFFF;',
        '    --improve-gray-light: #E5E7EB;',
        '  }',
        '  ',
        '  body {',
        '    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;',
        '    background-color: #F9FAFB;',
        '  }',
        '  ',
        '  .header-logo {',
        '    text-align: center;',
        '    padding: 30px 20px;',
        '    background: linear-gradient(135deg, var(--improve-black) 0%, #1F2937 50%, var(--improve-blue-dark) 100%);',
        '    color: var(--improve-white);',
        '    margin-bottom: 30px;',
        '    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);',
        '    border-bottom: 3px solid var(--improve-blue-light);',
        '  }',
        '  ',
        '  .header-logo img {',
        '    max-height: 80px;',
        '    max-width: 300px;',
        '    margin-bottom: 15px;',
        '    filter: drop-shadow(0 2px 4px rgba(255, 255, 255, 0.2));',
        '    object-fit: contain;',
        '  }',
        '  ',
        '  .header-logo h1 {',
        '    margin: 0;',
        '    font-size: 32px;',
        '    font-weight: 700;',
        '    letter-spacing: -0.5px;',
        '  }',
        '  ',
        '  .header-logo p {',
        '    margin: 8px 0 0 0;',
        '    font-size: 16px;',
        '    opacity: 0.95;',
        '    font-weight: 300;',
        '  }',
        '  ',
        '  /* Colores para badges de resultados - usando colores del logo */',
        '  .passed {',
        '    background-color: var(--improve-green-lime) !important;',
        '    color: var(--improve-black) !important;',
        '    font-weight: 600;',
        '  }',
        '  ',
        '  .failed {',
        '    background-color: #EF4444 !important;',
        '    color: white !important;',
        '    font-weight: 600;',
        '  }',
        '  ',
        '  .skipped {',
        '    background-color: var(--improve-orange-light) !important;',
        '    color: var(--improve-black) !important;',
        '    font-weight: 600;',
        '  }',
        '  ',
        '  /* Mejorar tabla de resultados */',
        '  table {',
        '    border-collapse: collapse;',
        '    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);',
        '  }',
        '  ',
        '  thead {',
        '    background-color: var(--improve-blue-dark);',
        '    color: white;',
        '  }',
        '  ',
        '  th {',
        '    padding: 12px;',
        '    font-weight: 600;',
        '  }',
        '  ',
        '  td {',
        '    padding: 10px 12px;',
        '    border-bottom: 1px solid #E5E7EB;',
        '  }',
        '  ',
        '  tr:hover {',
        '    background-color: #F3F4F6;',
        '  }',
        '  ',
        '  /* Botones y enlaces */',
        '  a {',
        '    color: var(--improve-blue) !important;',
        '  }',
        '  ',
        '  a:hover {',
        '    color: var(--improve-blue-dark) !important;',
        '  }',
        '  ',
        '  /* Resumen de resultados */',
        '  .summary {',
        '    background-color: white;',
        '    padding: 20px;',
        '    border-radius: 8px;',
        '    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);',
        '    margin-bottom: 20px;',
        '  }',
        '</style>',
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
