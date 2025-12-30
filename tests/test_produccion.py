"""
Pruebas de humo para producción y QA
Verificaciones básicas de que los sistemas están funcionando
Estas pruebas se ejecutan como apoyo a las pruebas manuales en cada release
Parametrizadas para ejecutarse en PRO y QA
"""
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.critical
class TestProduccion:
    """
    Suite de pruebas de humo para producción y QA
    Parametrizadas para ejecutarse en ambos ambientes
    """
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    def test_platform_accesible(self, page: Page, env_marker, environment, env_urls):
        """
        Smoke Test: Verificar que Platform es accesible
        Ejecuta en PRO y QA según el marcador
        """
        platform_url = env_urls["platform_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        print(f"\n🔍 Verificando accesibilidad de Platform en {env_name}...")
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        
        # Verificar que la página carga
        assert page.url is not None, f"Platform en {env_name} no es accesible"
        assert len(page.content()) > 0, f"Platform en {env_name} no cargó contenido"
        assert "platform" in page.url.lower() or "qa-platform" in page.url.lower(), \
            f"URL incorrecta en {env_name}: {page.url}"
        print(f"✅ Platform accesible en {env_name}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    def test_backoffice_accesible(self, page: Page, env_marker, environment, env_urls):
        """
        Smoke Test: Verificar que Backoffice es accesible
        Ejecuta en PRO y QA según el marcador
        """
        backoffice_url = env_urls["backoffice_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        print(f"\n🔍 Verificando accesibilidad de Backoffice en {env_name}...")
        page.goto(backoffice_url, wait_until="domcontentloaded", timeout=30000)
        
        # Verificar que la página carga
        assert page.url is not None, f"Backoffice en {env_name} no es accesible"
        assert len(page.content()) > 0, f"Backoffice en {env_name} no cargó contenido"
        assert "backoffice" in page.url.lower() or "qa-backoffice" in page.url.lower(), \
            f"URL incorrecta en {env_name}: {page.url}"
        print(f"✅ Backoffice accesible en {env_name}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_platform_login(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Smoke Test: Verificar que el login en Platform funciona
        Ejecuta en PRO y QA según el marcador
        """
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        print(f"\n🔐 Verificando login en Platform ({env_name}) para {user_key}...")
        
        # Navegar a Platform y hacer login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        
        # Verificar que después del login, no estamos en la página de login
        # El login ya verificó que fue exitoso y tomó screenshots dentro de la app
        # Solo verificamos que no estamos en login (más tolerante con networkidle)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            # Si networkidle no se alcanza, intentar con load o domcontentloaded
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except Exception:
                    pass  # Continuar de todas formas si el login fue exitoso
        
        # Verificar que no estamos en la página de login (el login ya lo verificó)
        assert platform_login_url not in page.url and page.url != platform_login_url, \
            f"El login en Platform ({env_name}) no fue exitoso para {user_key}, aún estamos en la página de login"
        print(f"✅ Login exitoso en Platform ({env_name}) para {user_key}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_backoffice_login(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Smoke Test: Verificar que el login en Backoffice funciona
        Ejecuta en PRO y QA según el marcador
        """
        user = env_users["backoffice"][user_key]
        login_page = LoginPage(page)
        backoffice_url = env_urls["backoffice_url"]
        backoffice_login_url = env_urls["backoffice_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        print(f"\n🔐 Verificando login en Backoffice ({env_name}) para {user_key}...")
        
        # Navegar a Backoffice y hacer login
        page.goto(backoffice_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=backoffice_login_url)
        
        # Verificar que después del login, no estamos en la página de login
        # El login ya verificó que fue exitoso y tomó screenshots dentro de la app
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except Exception:
                    pass
        
        assert backoffice_login_url not in page.url and page.url != backoffice_login_url, \
            f"El login en Backoffice ({env_name}) no fue exitoso para {user_key}, aún estamos en la página de login"
        print(f"✅ Login exitoso en Backoffice ({env_name}) para {user_key}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_no_critical_errors_platform(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Smoke Test: Verificar que no hay errores críticos en Platform
        Valida tanto errores JavaScript como status codes HTTP del servidor
        Ejecuta en PRO y QA según el marcador
        """
        from utils.network_validator import NetworkValidator
        from utils.error_handler import ErrorHandler
        
        user = env_users["platform"][user_key]
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        # Inicializar validador de red (captura status codes HTTP)
        network_validator = NetworkValidator(page)
        
        # Inicializar manejador de errores
        error_handler = ErrorHandler(page)
        error_handler.start_capturing()
        
        # Navegar a Platform y hacer login
        login_page = LoginPage(page)
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        # Esperar a que la página cargue (más tolerante)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except Exception:
                    pass
        
        # Verificar que no hay errores críticos de JavaScript
        try:
            critical_errors = error_handler.get_critical_errors()
            assert len(critical_errors) == 0, \
                f"Se encontraron errores críticos de JavaScript en Platform ({env_name}) para {user_key}: {critical_errors}"
        finally:
            error_handler.stop_capturing()
        
        # Verificar que no hay errores críticos del servidor (status codes 500+)
        ignore_urls = ["fonts.gstatic.com", "googleapis.com", "analytics", "googletagmanager"]
        try:
            network_validator.assert_no_critical_errors(ignore_urls=ignore_urls)
        except AssertionError as e:
            pytest.fail(f"Se encontraron errores críticos del servidor (HTTP) en Platform ({env_name}) para {user_key}: {str(e)}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_no_critical_errors_backoffice(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Smoke Test: Verificar que no hay errores críticos en Backoffice
        Valida tanto errores JavaScript como status codes HTTP del servidor
        Ejecuta en PRO y QA según el marcador
        """
        from utils.network_validator import NetworkValidator
        from utils.error_handler import ErrorHandler
        
        user = env_users["backoffice"][user_key]
        backoffice_url = env_urls["backoffice_url"]
        backoffice_login_url = env_urls["backoffice_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        # Inicializar validador de red (captura status codes HTTP)
        network_validator = NetworkValidator(page)
        
        # Inicializar manejador de errores
        error_handler = ErrorHandler(page)
        error_handler.start_capturing()
        
        # Navegar a Backoffice y hacer login
        login_page = LoginPage(page)
        page.goto(backoffice_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=backoffice_login_url)
        # Esperar a que la página cargue (más tolerante)
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except Exception:
                    pass
        
        # Verificar que no hay errores críticos de JavaScript
        try:
            critical_errors = error_handler.get_critical_errors()
            assert len(critical_errors) == 0, \
                f"Se encontraron errores críticos de JavaScript en Backoffice ({env_name}) para {user_key}: {critical_errors}"
        finally:
            error_handler.stop_capturing()
        
        # Verificar que no hay errores críticos del servidor (status codes 500+)
        ignore_urls = ["fonts.gstatic.com", "googleapis.com", "analytics", "googletagmanager"]
        try:
            network_validator.assert_no_critical_errors(ignore_urls=ignore_urls)
        except AssertionError as e:
            pytest.fail(f"Se encontraron errores críticos del servidor (HTTP) en Backoffice ({env_name}) para {user_key}: {str(e)}")

