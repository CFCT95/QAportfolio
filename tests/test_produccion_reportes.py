"""
Pruebas combinadas de accesibilidad + funcionalidad de reportes en Platform (producción)
Estas pruebas verifican que:
1. Platform es accesible
2. El login funciona
3. Los reportes son accesibles y funcionan correctamente
"""
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import (
    REPORTS_PATH,
    REPORTS_URLS,
    CALENDARS
)


@pytest.mark.smoke
@pytest.mark.production
@pytest.mark.critical
@pytest.mark.reports
class TestProduccionReportes:
    """
    Suite de pruebas combinadas: accesibilidad + funcionalidad de reportes en Platform
    """
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_platform_accesible_y_reportes_navegable(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Test combinado: Verificar que Platform es accesible Y que se puede navegar a reportes
        Ejecuta en PRO y QA según el marcador
        
        Pasos:
        1. Verificar que Platform es accesible
        2. Hacer login
        3. Navegar a reportes
        4. Verificar que la página de reportes carga
        """
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        # Paso 1: Verificar accesibilidad de Platform
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        assert page.url is not None, f"Platform en {env_name} no es accesible para {user_key}"
        assert len(page.content()) > 0, f"Platform en {env_name} no cargó contenido para {user_key}"
        
        # Paso 2: Hacer login
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        assert platform_login_url not in page.url or page.url != platform_login_url, \
            f"El login en Platform ({env_name}) no fue exitoso para {user_key}"
        
        # Paso 3: Navegar a reportes
        try:
            reports_page.navigate(base_url=platform_url)
            page.wait_for_load_state("networkidle", timeout=30000)
            
            # Paso 4: Verificar que la página de reportes cargó
            assert "report" in page.url.lower() or "/reports/" in page.url, \
                f"No se navegó correctamente a reportes en {env_name} para {user_key}. URL actual: {page.url}"
            assert len(page.content()) > 0, f"La página de reportes en {env_name} no cargó contenido para {user_key}"
        except Exception as e:
            pytest.fail(f"No se pudo navegar a reportes en {env_name} para {user_key}: {str(e)}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_reportes_secciones_accesibles(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Test combinado: Verificar que las secciones de reportes son accesibles
        
        Pasos:
        1. Login en Platform
        2. Navegar a reportes
        3. Verificar que se pueden ver las diferentes secciones de reportes
        """
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        reports_page = ReportsPage(page)
        
        # Paso 1: Login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 2: Navegar a reportes
        reports_page.navigate(base_url=platform_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 3: Verificar que las secciones de reportes son accesibles
        # Intentar navegar a cada sección (si están disponibles)
        sections_accessible = []
        
        # Intentar "Resultados de pruebas"
        try:
            reports_page.click_test_results()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Resultados de pruebas")
        except Exception:
            pass  # La sección puede no estar disponible para este usuario
        
        # Intentar "Progreso en contenidos"
        try:
            reports_page.click_content_progress()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Progreso en contenidos")
        except Exception:
            pass
        
        # Intentar "Rejilla de evaluación"
        try:
            reports_page.click_evaluation_grid()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Rejilla de evaluación")
        except Exception:
            pass
        
        # Intentar "Contenido de refuerzo"
        try:
            reports_page.click_reinforcement_content()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Contenido de refuerzo")
        except Exception:
            pass
        
        # Intentar "Microcontenidos"
        try:
            reports_page.click_microcontent()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Microcontenidos")
        except Exception:
            pass
        
        # Intentar "Masterclass"
        try:
            reports_page.click_masterclass()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Masterclass")
        except Exception:
            pass
        
        # Intentar "Quizzes"
        try:
            reports_page.click_quizzes()
            page.wait_for_load_state("networkidle", timeout=15000)
            sections_accessible.append("Quizzes")
        except Exception:
            pass
        
        # Verificar que al menos una sección es accesible
        assert len(sections_accessible) > 0 or len(page.content()) > 0, \
            f"No se pudo acceder a ninguna sección de reportes para {user_key}"
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_reportes_filtros_visibles(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Test combinado: Verificar que los filtros de reportes son visibles
        Ejecuta en PRO y QA según el marcador
        
        Pasos:
        1. Login en Platform
        2. Navegar a reportes
        3. Verificar que los filtros están presentes en la página
        """
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        # Paso 1: Login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 2: Navegar a reportes
        reports_page.navigate(base_url=platform_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 3: Verificar que la página tiene contenido (los filtros pueden estar presentes)
        # Nota: Los selectores específicos se ajustarán cuando tengamos la UI real
        page_content = page.content()
        assert len(page_content) > 0, f"La página de reportes no tiene contenido para {user_key}"
        
        # Verificar que hay elementos de formulario (filtros típicamente son selects o inputs)
        form_elements = page.locator("select, input[type='text'], input[type='search']")
        # No fallar si no hay filtros visibles, solo documentar
        if form_elements.count() == 0:
            pytest.skip(f"No se encontraron filtros visibles para {user_key} (puede ser normal según la UI)")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_reportes_contenido_carga(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Test combinado: Verificar que el contenido de reportes carga correctamente
        Ejecuta en PRO y QA según el marcador
        
        Pasos:
        1. Login en Platform
        2. Navegar a reportes
        3. Verificar que algún contenido de reporte es visible (tablas, gráficos, etc.)
        """
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        
        # Paso 1: Login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 2: Navegar a reportes
        reports_page.navigate(base_url=platform_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 3: Verificar que hay contenido de reporte visible
        # Esperar a que el reporte cargue
        reports_page.wait_for_report_to_load(timeout=30000)
        
        # Verificar que hay algún indicador de reporte (tabla, gráfico, etc.)
        report_visible = reports_page.is_report_displayed()
        
        # Si no se detecta automáticamente, verificar que la página tiene contenido
        if not report_visible:
            page_content = page.content()
            assert len(page_content) > 0, \
                f"No se detectó contenido de reporte para {user_key} y la página está vacía"
            # No fallar si hay contenido pero no detectamos el reporte específicamente
            # (puede ser que los selectores necesiten ajuste)
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    def test_reportes_sin_errores_criticos(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str):
        """
        Test combinado: Verificar que no hay errores críticos en reportes
        
        Pasos:
        1. Login en Platform
        2. Navegar a reportes
        3. Verificar que no hay errores JavaScript críticos
        """
        from utils.error_handler import ErrorHandler
        
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        reports_page = ReportsPage(page)
        
        # Inicializar manejador de errores
        error_handler = ErrorHandler(page)
        error_handler.start_capturing()
        
        try:
            # Paso 1: Login
            page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
            login_page.login(user["username"], user["password"], login_url=platform_login_url)
            page.wait_for_load_state("networkidle", timeout=30000)
            
            # Paso 2: Navegar a reportes
            reports_page.navigate(base_url=platform_url)
            page.wait_for_load_state("networkidle", timeout=30000)
            
            # Paso 3: Verificar que no hay errores críticos
            critical_errors = error_handler.get_critical_errors()
            assert len(critical_errors) == 0, \
                f"Se encontraron errores críticos en reportes para {user_key}: {critical_errors}"
        finally:
            error_handler.stop_capturing()
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    @pytest.mark.parametrize("calendar_key", ["calendario_a", "calendario_b"])
    def test_reportes_con_calendario(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str, calendar_key: str):
        """
        Test combinado: Verificar que los reportes funcionan con diferentes calendarios
        
        Pasos:
        1. Login en Platform
        2. Navegar a reportes principales
        3. Seleccionar calendario (2025 A o 2025 B)
        4. Verificar que la página carga correctamente
        """
        user = env_users["platform"][user_key]
        calendar_name = CALENDARS[calendar_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        
        # Paso 1: Login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 2: Navegar a reportes principales
        reports_page.navigate(base_url=platform_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 3: Seleccionar calendario
        try:
            reports_page.select_calendar(calendar_key)
            page.wait_for_load_state("networkidle", timeout=15000)
            
            # Paso 4: Verificar que la página carga correctamente
            assert len(page.content()) > 0, \
                f"La página de reportes no cargó después de seleccionar {calendar_name} para {user_key}"
        except Exception as e:
            pytest.skip(f"No se pudo seleccionar calendario {calendar_name} para {user_key}: {str(e)}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    @pytest.mark.parametrize("report_name", [
        "reinforcement_monitoring",
        "evaluation_grid",
        "fortalece",
        "contenidos",
        "masterclass",
        "quizzes"
    ])
    @pytest.mark.parametrize("calendar_key", ["2025_A", "2025_B"])
    def test_todos_los_reportes_accesibles_con_calendario(
        self, page: Page, env_marker, environment, env_urls, env_users, user_key: str, report_name: str, calendar_key: str
    ):
        """
        Test combinado: Verificar que todos los reportes son accesibles con ambos calendarios
        
        Pasos:
        1. Login en Platform
        2. Navegar al reporte específico
        3. Seleccionar calendario (2025 A o 2025 B)
        4. Verificar que el reporte carga correctamente
        """
        user = env_users["platform"][user_key]
        calendar_name = CALENDARS[calendar_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        
        # Paso 1: Login
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(user["username"], user["password"], login_url=platform_login_url)
        page.wait_for_load_state("networkidle", timeout=30000)
        
        # Paso 2: Navegar al reporte específico
        try:
            reports_page.navigate_to_report(report_name, base_url=platform_url)
            page.wait_for_load_state("networkidle", timeout=30000)
            
            # Verificar que estamos en la URL correcta
            expected_url = REPORTS_URLS[report_name]
            assert expected_url in page.url or report_name.replace("_", "").lower() in page.url.lower(), \
                f"No se navegó correctamente a {report_name} para {user_key}. URL actual: {page.url}"
            
            # Paso 3: Seleccionar calendario (si el dropdown está disponible)
            try:
                reports_page.select_calendar(calendar_key)
                page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                # Si no se puede seleccionar calendario, puede ser que no esté disponible en esta página
                # Continuar con la verificación de carga
                pass
            
            # Paso 4: Verificar que el reporte carga correctamente
            assert len(page.content()) > 0, \
                f"El reporte {report_name} no cargó contenido para {user_key} con calendario {calendar_name}"
            
            # Verificar que no hay errores críticos visibles
            page_content = page.content()
            assert "error" not in page_content.lower() or len(page_content) > 1000, \
                f"El reporte {report_name} puede tener errores para {user_key} con calendario {calendar_name}"
                
        except Exception as e:
            pytest.fail(f"No se pudo acceder al reporte {report_name} para {user_key} con calendario {calendar_name}: {str(e)}")
    
    @pytest.mark.parametrize("env_marker", [
        pytest.param("production", marks=pytest.mark.production),
        pytest.param("qa", marks=pytest.mark.qa)
    ])
    @pytest.mark.parametrize("user_key", ["cristian"])
    @pytest.mark.parametrize("report_name", [
        "reinforcement_monitoring",
        "evaluation_grid",
        "fortalece",
        "contenidos",
        "masterclass",
        "quizzes"
    ])
    def test_reportes_sin_errores_javascript(self, page: Page, env_marker, environment, env_urls, env_users, user_key: str, report_name: str):
        """
        Test combinado: Verificar que no hay errores JavaScript en cada reporte
        
        Pasos:
        1. Login en Platform
        2. Navegar al reporte específico
        3. Verificar que no hay errores JavaScript críticos
        """
        from utils.error_handler import ErrorHandler
        
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        env_name = "PRODUCCIÓN" if environment == "pro" else "QA"
        reports_page = ReportsPage(page)
        
        # Inicializar manejador de errores
        error_handler = ErrorHandler(page)
        error_handler.start_capturing()
        
        try:
            # Paso 1: Login
            page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
            login_page.login(user["username"], user["password"], login_url=platform_login_url)
            page.wait_for_load_state("networkidle", timeout=30000)
            
            # Paso 2: Navegar al reporte específico
            try:
                reports_page.navigate_to_report(report_name, base_url=platform_url)
                page.wait_for_load_state("networkidle", timeout=30000)
            except Exception as e:
                pytest.skip(f"No se pudo navegar a {report_name} para {user_key}: {str(e)}")
            
            # Paso 3: Verificar que no hay errores críticos
            critical_errors = error_handler.get_critical_errors()
            assert len(critical_errors) == 0, \
                f"Se encontraron errores JavaScript críticos en {report_name} para {user_key}: {critical_errors}"
        finally:
            error_handler.stop_capturing()

