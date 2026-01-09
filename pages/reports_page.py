"""
Manejo de los módulos de reportes de Platform
Permite navegar entre los diferentes reportes disponibles y tomar capturas de pantalla
"""
from playwright.sync_api import Page
from pages.base_page import BasePage
from config.settings import BASE_URL, PLATFORM_URL, REPORTS_PATH, REPORTS_URLS, CALENDARS, SCREENSHOT_WAIT, LONG_WAIT, MEDIUM_WAIT
from utils.helpers import wait_for_network_idle
from utils.calendar_helper import get_available_calendars, select_calendar, validate_calendar_change, sanitize_calendar_name


class ReportsPage(BasePage):
    """
    Página de reportes de la plataforma iM-PROVE
    """
    
    # Selectores basados en la estructura real de la UI
    # Sidebar
    SIDEBAR = ".sidebar, [class*='sidebar'], nav, aside"
    REPORTS_SECTION = "text=REPORTES, [class*='report'], [data-testid*='report']"
    
    # Menú de reportes - Selectores actualizados con la UI real
    TEST_RESULTS_LINK = "span.menu-item:has-text('Resultados de pruebas'), text=Resultados de pruebas"
    CONTENT_PROGRESS_LINK = "span.menu-item:has-text('Progreso en contenidos'), text=Progreso en contenidos"
    EVALUATION_GRID_LINK = "span.menu-item:has-text('Rejilla de evaluación'), text=Rejilla de evaluación"
    REINFORCEMENT_CONTENT_LINK = "span.menu-item:has-text('Contenido de refuerzo'), text=Contenido de refuerzo"
    MICROCONTENT_LINK = "span.menu-item:has-text('Microcontenidos'), text=Microcontenidos"
    MASTERCLASS_LINK = "span.menu-item:has-text('Masterclass'), text=Masterclass"
    QUIZZES_LINK = "a[href='/quizzes'] span.menu-item:has-text('Quizzes'), a[href='/quizzes'], text=Quizzes"
    
    # Filtros
    GRADE_FILTER = "select[name='grado'], select[id*='grado'], [placeholder*='Grado'], [data-testid*='grade']"
    COURSE_FILTER = "select[name='curso'], select[id*='curso'], [placeholder*='Curso'], [data-testid*='course']"
    EVALUATION_FILTER = "select[name='evaluacion'], select[id*='evaluacion'], [placeholder*='Evaluación'], [data-testid*='evaluation']"
    STUDENT_NAME_FILTER = "input[name='estudiante'], input[id*='estudiante'], input[placeholder*='Nombre del Estudiante'], [data-testid*='student']"
    
    # Mensajes y contenido
    MANDATORY_FIELD_MESSAGE = "text=*Campo obligatorio, text=Campo obligatorio"
    REPORT_CONTENT = ".report-content, [class*='report'], [class*='chart'], [class*='graph']"
    
    # Dropdown de calendario
    CALENDAR_DROPDOWN = "select:has-text('Calendario'), [class*='calendar'], [data-testid*='calendar'], select option:has-text('2025')"
    CALENDAR_OPTION_2025_A = "option:has-text('2025 calendario A'), option:has-text('2025 Calendario A')"
    CALENDAR_OPTION_2025_B = "option:has-text('2025 Calendario B'), option:has-text('2025 calendario B')"
    
    def __init__(self, page: Page):
        """
        Inicializa la página de reportes
        
        Args:
            page: Objeto page de Playwright
        """
        super().__init__(page)
        self.page = page
    
    def navigate(self, base_url: str = None, take_screenshot: bool = True):
        """
        Navega a la página de reportes
        
        Args:
            base_url: URL base a usar (opcional, por defecto usa BASE_URL o PLATFORM_URL)
            take_screenshot: Si True, toma screenshot después de navegar
        """
        if base_url is None:
            # Intentar usar PLATFORM_URL si está disponible, sino BASE_URL
            base_url = PLATFORM_URL if PLATFORM_URL else BASE_URL
        
        url = f"{base_url}{REPORTS_PATH}"
        self.navigate_to(url, take_screenshot=take_screenshot, screenshot_name="reportes_principal")
        # Esperar a que la página cargue completamente
        wait_for_network_idle(self.page)
        
        # Screenshot adicional después de que el contenido esté cargado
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
                
                # Esperar a que elementos de contenido estén visibles
                content_selectors = [
                    "table tbody tr",  # Filas de tabla (datos del reporte)
                    "table tbody td",  # Celdas de tabla
                    ".report-content table tr",  # Filas en contenido de reporte
                    ".report-content",  # Contenido del reporte
                    "table",  # Tabla en general
                    "[class*='chart']",  # Gráficos
                    "main",  # Contenido principal
                ]
                
                for selector in content_selectors:
                    try:
                        element = self.page.locator(selector).first
                        if element.count() > 0:
                            element.wait_for(state="visible", timeout=10000)
                            break
                    except Exception:
                        continue
                
                # Esperar un momento adicional para que cualquier animación termine
                self.page.wait_for_timeout(LONG_WAIT)
                
                # Tomar screenshot del módulo completamente cargado
                self.take_screenshot("modulo_reportes_principal_cargado")
            except Exception:
                pass  # No fallar si no se puede tomar screenshot
    
    def select_grade(self, grade: str):
        """
        Selecciona un grado en el filtro
        
        Args:
            grade: Grado a seleccionar (ej: "All", "1", "2", etc.)
        """
        # Intentar con diferentes métodos
        selectors = [
            "select[name='grado']",
            "select[id*='grado']",
            "[data-testid*='grade']",
            "[placeholder*='Grado']"
        ]
        
        for selector in selectors:
            if self.is_visible(selector, timeout=5000):
                if grade.lower() == "all":
                    self.select_option(selector, "")
                else:
                    self.select_option(selector, grade)
                return
        
        # Si no encontramos un select, intentar con un dropdown custom
        self._select_from_dropdown("Grado", grade)
    
    def select_course(self, course: str):
        """
        Selecciona un curso en el filtro
        
        Args:
            course: Curso a seleccionar
        """
        selectors = [
            "select[name='curso']",
            "select[id*='curso']",
            "[data-testid*='course']",
            "[placeholder*='Curso']"
        ]
        
        for selector in selectors:
            if self.is_visible(selector, timeout=5000):
                if course.lower() == "all":
                    self.select_option(selector, "")
                else:
                    self.select_option(selector, course)
                return
        
        self._select_from_dropdown("Curso", course)
    
    def select_evaluation(self, evaluation: str):
        """
        Selecciona una evaluación en el filtro (campo obligatorio)
        
        Args:
            evaluation: Evaluación a seleccionar
        """
        selectors = [
            "select[name='evaluacion']",
            "select[id*='evaluacion']",
            "[data-testid*='evaluation']",
            "[placeholder*='Evaluación']"
        ]
        
        for selector in selectors:
            if self.is_visible(selector, timeout=5000):
                self.select_option(selector, evaluation)
                # Esperar a que se carguen los datos después de seleccionar
                wait_for_network_idle(self.page, timeout=10000)
                return
        
        self._select_from_dropdown("Evaluación", evaluation)
        wait_for_network_idle(self.page, timeout=10000)
    
    def enter_student_name(self, student_name: str):
        """
        Ingresa el nombre de un estudiante en el filtro
        
        Args:
            student_name: Nombre del estudiante
        """
        selectors = [
            "input[name='estudiante']",
            "input[id*='estudiante']",
            "input[placeholder*='Nombre del Estudiante']",
            "[data-testid*='student']"
        ]
        
        for selector in selectors:
            if self.is_visible(selector, timeout=5000):
                self.fill(selector, student_name)
                # Esperar a que se filtre
                wait_for_network_idle(self.page, timeout=5000)
                return
        
        raise Exception("No se pudo encontrar el campo de nombre de estudiante")
    
    def _select_from_dropdown(self, label: str, value: str):
        """
        Método auxiliar para seleccionar de un dropdown custom
        
        Args:
            label: Etiqueta del dropdown
            value: Valor a seleccionar
        """
        # Buscar el label y luego el dropdown asociado
        label_element = self.page.locator(f"text={label}").first
        if label_element.is_visible(timeout=5000):
            # Intentar encontrar el dropdown cercano
            dropdown = label_element.locator("..").locator("select, [role='combobox']").first
            if dropdown.is_visible(timeout=2000):
                dropdown.select_option(value)
                return
        
        # Si no funciona, intentar click en el dropdown y luego seleccionar
        dropdown_trigger = self.page.locator(f"[aria-label*='{label}'], [title*='{label}']").first
        if dropdown_trigger.is_visible(timeout=5000):
            dropdown_trigger.click()
            option = self.page.locator(f"text={value}").first
            if option.is_visible(timeout=5000):
                option.click()
                return
    
    def _click_report_item(self, selectors: list, screenshot_name: str = None, take_screenshot: bool = True):
        """
        Método helper para hacer click en elementos de reportes con manejo robusto
        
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
        
        # Intentar múltiples estrategias
        clicked = False
        
        # Estrategia 1: Buscar por selectores directos
        for selector in selectors:
            try:
                element = self.page.locator(selector).first
                if element.count() > 0:
                    # Esperar a que sea visible
                    try:
                        element.wait_for(state="visible", timeout=5000)
                    except Exception:
                        pass
                    
                    if element.is_visible(timeout=3000):
                        # Si es un span, buscar el elemento padre clickeable
                        if "span" in selector or "menu-item" in selector:
                            # Buscar el elemento padre clickeable (a, button, o div con onclick)
                            try:
                                parent = element.locator("..")
                                if parent.count() > 0:
                                    # Verificar si el padre es clickeable
                                    parent_tag = parent.evaluate("el => el.tagName.toLowerCase()")
                                    if parent_tag in ['a', 'button'] or parent.get_attribute('onclick'):
                                        parent.click()
                                        clicked = True
                                    else:
                                        # Buscar un ancestro clickeable
                                        ancestor = element.locator("xpath=ancestor::a | ancestor::button | ancestor::*[@onclick]").first
                                        if ancestor.count() > 0:
                                            ancestor.click()
                                            clicked = True
                                else:
                                    element.click()
                                    clicked = True
                            except Exception:
                                element.click()
                                clicked = True
                        else:
                            element.click()
                            clicked = True
                    else:
                        element.click()
                        clicked = True
                    
                    if clicked:
                        # Esperar a que la navegación ocurra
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
                                    # TOMAR SCREENSHOT DENTRO DEL MÓDULO - SIEMPRE
                                    screenshot_name_final = screenshot_name or "modulo_navegado"
                                    print(f"📸 Tomando screenshot DENTRO del módulo: {screenshot_name_final}")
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
                                    self.take_screenshot(screenshot_name_final or "modulo_contenido_limite")
                            except Exception as e:
                                print(f"⚠️  Error al tomar screenshot en navegación: {str(e)}")
                                # Intentar screenshot de emergencia
                                try:
                                    self.take_screenshot(f"{screenshot_name or 'error'}_emergencia")
                                except Exception:
                                    pass
                        break  # Salir del loop si se hizo click exitosamente
            except Exception:
                continue
                            
        # Estrategia 2: Buscar por texto extraído de los selectores
        if not clicked:
            for selector in selectors:
                try:
                    # Extraer texto si el selector tiene has-text
                    if "has-text" in selector:
                        import re
                        text_match = re.search(r"has-text\('([^']+)'\)", selector)
                        if text_match:
                            text = text_match.group(1)
                            # Buscar por texto en toda la página
                            text_element = self.page.locator(f"text={text}").first
                            if text_element.count() > 0:
                                try:
                                    text_element.wait_for(state="visible", timeout=5000)
                                except Exception:
                                    pass
                                
                                if text_element.is_visible(timeout=3000):
                                    try:
                                        # Buscar el elemento clickeable padre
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
                                                    screenshot_name_final = screenshot_name or "modulo_navegado"
                                                    print(f"📸 Tomando screenshot DENTRO del módulo (estrategia 2): {screenshot_name_final}")
                                                    screenshot_path = self.take_screenshot(screenshot_name_final)
                                                    
                                                    if screenshot_path:
                                                        print(f"✅ Screenshot guardado: {screenshot_name_final}.png")
                                                    
                                                    self.page.wait_for_timeout(3000)
                                                    screenshot_path_2 = self.take_screenshot(f"{screenshot_name_final}_dentro")
                                                    
                                                    if screenshot_path_2:
                                                        print(f"✅ Screenshot adicional guardado: {screenshot_name_final}_dentro.png")
                                                else:
                                                    print(f"⚠️  Contenido limitado, tomando screenshot de todas formas...")
                                                    self.take_screenshot(screenshot_name_final or "modulo_contenido_limite")
                                            except Exception as e:
                                                print(f"⚠️  Error al tomar screenshot: {str(e)}")
                                                try:
                                                    self.take_screenshot(f"{screenshot_name or 'error'}_emergencia")
                                                except Exception:
                                                    pass
                                        break  # Salir del loop si se hizo click exitosamente
                                    except Exception:
                                        continue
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
    
    def click_test_results(self, take_screenshot: bool = True):
        """
        Navega a "Resultados de pruebas" usando navegación directa por URL
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        print(f"🔍 Navegando a: Resultados de pruebas")
        
        try:
            # Obtener URL base actual
            current_url = self.page.url
            base_url = current_url.split('/reports')[0] if '/reports' in current_url else current_url.split('/login')[0] if '/login' in current_url else current_url.rsplit('/', 1)[0]
            
            # URLs posibles para el módulo de resultados de pruebas
            # Usar /misc/ para QA según la estructura real
            posibles_urls = [
                f"{base_url}/misc/reports/teacher/factor/profesor/test-results",
                f"{base_url}/reports/teacher/factor/profesor/test-results",
                f"{base_url}/reports/teacher/factor/profesor/test_results",
                f"{base_url}/reports/test-results",
                f"{base_url}/reports/test_results",
                f"{base_url}/reports/results",
                f"{base_url}/reports/resultados"
            ]
            
            navegado = False
            url_final = None
            
            # Intentar navegar a cada URL posible
            for url_intento in posibles_urls:
                try:
                    print(f"   🔄 Intentando URL: {url_intento}")
                    self.page.goto(url_intento, wait_until="domcontentloaded", timeout=15000)
                    self.page.wait_for_timeout(5000)
                    
                    # Verificar que realmente navegamos y NO estamos en página de error
                    page_content_check = self.page.content().lower()
                    es_pagina_error = (
                        'página no encontrada' in page_content_check or
                        'page not found' in page_content_check or
                        '404' in page_content_check or
                        'not found' in page_content_check or
                        'error 404' in page_content_check
                    )
                    
                    if not es_pagina_error and (url_intento in self.page.url or '/test' in self.page.url.lower() or '/result' in self.page.url.lower()):
                        # Verificar que hay contenido del módulo
                        try:
                            tiene_tabla = self.page.locator("table, [role='table'], [class*='table']").count() > 0
                            tiene_contenido = len(self.page.content()) > 2000
                            
                            if tiene_tabla or tiene_contenido:
                                print(f"   ✅ Navegación exitosa a: {url_intento}")
                                navegado = True
                                url_final = url_intento
                                break
                            else:
                                print(f"   ⚠️  URL válida pero contenido insuficiente")
                        except Exception:
                            pass
                    elif es_pagina_error:
                        print(f"   ❌ Página de error detectada, intentando siguiente URL...")
                        continue
                except Exception as e:
                    print(f"   ⚠️  Error con URL {url_intento}: {str(e)}")
                    continue
            
            if not navegado:
                print(f"⚠️  No se pudo navegar por URL directa, intentando por menú...")
                # Fallback: intentar por menú
                selectors = [
                    "span.menu-item:has-text('Resultados de pruebas')",
                    "text=Resultados de pruebas",
                    "a:has-text('Resultados de pruebas')"
                ]
                self._click_report_item(selectors, "modulo_test_results", take_screenshot=False)
                self.page.wait_for_timeout(5000)
            
            # GARANTIZAR screenshot DENTRO del módulo - SIEMPRE
            if take_screenshot:
                try:
                    # Esperar a que el módulo cargue completamente
                    print(f"   ⏳ Esperando carga completa del módulo...")
                    
                    # Esperar múltiples estados de carga
                    try:
                        self.page.wait_for_load_state("networkidle", timeout=40000)
                    except Exception:
                        try:
                            self.page.wait_for_load_state("load", timeout=30000)
                        except Exception:
                            self.page.wait_for_load_state("domcontentloaded", timeout=20000)
                    
                    # Esperar a que iframes carguen (Power BI puede estar en iframe)
                    try:
                        frames = self.page.frames
                        if len(frames) > 1:  # Hay iframes
                            print(f"   🔄 Detectados {len(frames)} frames, esperando carga...")
                            for i, frame in enumerate(frames):
                                try:
                                    print(f"      Frame {i+1}: Esperando networkidle...")
                                    frame.wait_for_load_state("networkidle", timeout=30000)
                                    print(f"      Frame {i+1}: networkidle completado")
                                except Exception:
                                    try:
                                        print(f"      Frame {i+1}: Esperando load...")
                                        frame.wait_for_load_state("load", timeout=25000)
                                        print(f"      Frame {i+1}: load completado")
                                    except Exception:
                                        try:
                                            print(f"      Frame {i+1}: Esperando domcontentloaded...")
                                            frame.wait_for_load_state("domcontentloaded", timeout=20000)
                                            print(f"      Frame {i+1}: domcontentloaded completado")
                                        except Exception:
                                            print(f"      Frame {i+1}: Timeout, continuando...")
                                            pass
                    except Exception as e:
                        print(f"   ⚠️  Error esperando frames: {str(e)}")
                    
                    # Hacer scroll para activar lazy loading y cargar contenido
                    print(f"   📜 Haciendo scroll para activar carga de contenido...")
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Esperar a elementos específicos del módulo antes de screenshot
                    print(f"   🔍 Buscando elementos específicos del módulo...")
                    selectores_esperar = [
                        "select[name*='Grado'], select[name*='grado'], select[id*='Grado'], select[id*='grado']",
                        "select[name*='Curso'], select[name*='curso'], select[id*='Curso'], select[id*='curso']",
                        "select[name*='Evaluación'], select[name*='evaluacion'], select[id*='Evaluación'], select[id*='evaluacion']",
                        "[class*='filter'], [class*='Filter'], [id*='filter'], [id*='Filter']",
                        "[class*='resultado'], [class*='Resultado'], [id*='resultado']",
                        "table, [role='table'], [class*='table'], [class*='Table']",
                        "[class*='powerbi'], iframe[src*='powerbi'], iframe[src*='PowerBI']",
                        "button:has-text('Descargar'), [class*='download'], [class*='Download']"
                    ]
                    
                    elementos_cargados = False
                    for selector in selectores_esperar:
                        try:
                            element = self.page.locator(selector).first
                            if element.count() > 0:
                                element.wait_for(state="visible", timeout=20000)
                                elementos_cargados = True
                                print(f"   ✅ Elemento detectado: {selector}")
                                # Si encontramos un elemento, esperar un poco más para que cargue completamente
                                self.page.wait_for_timeout(3000)
                                break
                        except Exception:
                            continue
                    
                    # Esperar adicional para contenido dinámico y Power BI (dinámico basado en iframes)
                    try:
                        frames_count = len(self.page.frames)
                        if frames_count > 1:
                            # Si hay iframes (Power BI), esperar más tiempo
                            wait_time = 10000  # 10 segundos para Power BI
                            print(f"   ⏳ Esperando contenido dinámico y Power BI ({wait_time/1000}s - {frames_count} frames detectados)...")
                        else:
                            # Si no hay iframes, esperar menos tiempo
                            wait_time = 3000  # 3 segundos
                            print(f"   ⏳ Esperando contenido dinámico ({wait_time/1000}s)...")
                        self.page.wait_for_timeout(wait_time)
                    except Exception:
                        # Fallback: espera mínima
                        self.page.wait_for_timeout(5000)
                    
                    # Hacer scroll nuevamente para asegurar que todo está visible
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Verificar contenido antes de screenshot
                    page_content = self.page.content()
                    page_content_lower = page_content.lower()
                    
                    # Verificar que NO estamos en página de error
                    es_pagina_error = (
                        'página no encontrada' in page_content_lower or
                        'page not found' in page_content_lower or
                        '404' in page_content_lower or
                        'not found' in page_content_lower or
                        'error 404' in page_content_lower
                    )
                    
                    if es_pagina_error:
                        print(f"   ❌ ERROR: Página de error detectada, no se tomará screenshot")
                        print(f"   🔄 Intentando navegar de nuevo...")
                        raise Exception("Página de error detectada - 404")
                    
                    tiene_tabla = self.page.locator("table, [role='table'], [class*='table'], [class*='grid']").count() > 0
                    tiene_filtros = self.page.locator("select, [class*='filter'], [class*='Filter']").count() > 0
                    tiene_contenido = len(page_content) > 5000  # Aumentado a 5000
                    
                    # Verificar URL actual
                    url_actual = self.page.url
                    print(f"   📍 URL actual: {url_actual}")
                    print(f"   📊 Contenido: {len(page_content)} caracteres, Tablas: {tiene_tabla}, Filtros: {tiene_filtros}")
                    
                    if tiene_contenido or tiene_tabla or tiene_filtros:
                        print(f"   📸 Tomando screenshot DENTRO de Resultados de pruebas...")
                        screenshot_path = self.take_screenshot("modulo_test_results_dentro")
                        if screenshot_path:
                            print(f"   ✅ Screenshot DENTRO guardado: modulo_test_results_dentro.png")
                        
                        # Esperar más para asegurar que todo el contenido dinámico cargó
                        self.page.wait_for_timeout(10000)  # 10 segundos adicionales
                        screenshot_path_2 = self.take_screenshot("modulo_test_results_dentro_final")
                        if screenshot_path_2:
                            print(f"   ✅ Screenshot adicional guardado: modulo_test_results_dentro_final.png")
                    else:
                        print(f"   ⚠️  Contenido limitado, tomando screenshot de todas formas...")
                        self.take_screenshot("modulo_test_results_dentro_contenido_limite")
                except Exception as e:
                    print(f"   ❌ Error al tomar screenshot dentro del módulo: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    # Screenshot de emergencia
                    try:
                        self.take_screenshot("modulo_test_results_dentro_emergencia")
                    except Exception:
                        pass
        except Exception as e:
            print(f"❌ Error en click_test_results: {str(e)}")
            import traceback
            traceback.print_exc()
            if take_screenshot:
                try:
                    self.take_screenshot("modulo_test_results_error")
                except Exception:
                    pass
    
    def click_content_progress(self, take_screenshot: bool = True):
        """
        Navega a "Progreso en contenidos" usando navegación directa por URL
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        print(f"🔍 Navegando a: Progreso en contenidos")
        
        try:
            # Obtener URL base actual
            current_url = self.page.url
            base_url = current_url.split('/reports')[0] if '/reports' in current_url else current_url.split('/login')[0] if '/login' in current_url else current_url.rsplit('/', 1)[0]
            
            # URLs posibles para el módulo de progreso en contenidos
            # Usar /misc/ para QA según la estructura real
            posibles_urls = [
                f"{base_url}/misc/reports/teacher/factor/profesor/content-progress",
                f"{base_url}/reports/teacher/factor/profesor/content-progress",
                f"{base_url}/reports/teacher/factor/profesor/content_progress",
                f"{base_url}/reports/content-progress",
                f"{base_url}/reports/content_progress",
                f"{base_url}/reports/progress",
                f"{base_url}/reports/progreso"
            ]
            
            navegado = False
            url_final = None
            
            # Intentar navegar a cada URL posible
            for url_intento in posibles_urls:
                try:
                    print(f"   🔄 Intentando URL: {url_intento}")
                    self.page.goto(url_intento, wait_until="domcontentloaded", timeout=15000)
                    self.page.wait_for_timeout(5000)
                    
                    # Verificar que realmente navegamos y NO estamos en página de error
                    page_content_check = self.page.content().lower()
                    es_pagina_error = (
                        'página no encontrada' in page_content_check or
                        'page not found' in page_content_check or
                        '404' in page_content_check or
                        'not found' in page_content_check or
                        'error 404' in page_content_check
                    )
                    
                    if not es_pagina_error and (url_intento in self.page.url or '/progress' in self.page.url.lower() or '/progreso' in self.page.url.lower() or '/content' in self.page.url.lower()):
                        # Verificar que hay contenido del módulo
                        try:
                            tiene_tabla = self.page.locator("table, [role='table'], [class*='table']").count() > 0
                            tiene_contenido = len(self.page.content()) > 2000
                            
                            if tiene_tabla or tiene_contenido:
                                print(f"   ✅ Navegación exitosa a: {url_intento}")
                                navegado = True
                                url_final = url_intento
                                break
                            else:
                                print(f"   ⚠️  URL válida pero contenido insuficiente")
                        except Exception:
                            pass
                    elif es_pagina_error:
                        print(f"   ❌ Página de error detectada, intentando siguiente URL...")
                        continue
                except Exception as e:
                    print(f"   ⚠️  Error con URL {url_intento}: {str(e)}")
                    continue
            
            if not navegado:
                print(f"⚠️  No se pudo navegar por URL directa, intentando por menú...")
                # Fallback: intentar por menú
                selectors = [
                    "span.menu-item:has-text('Progreso en contenidos')",
                    "text=Progreso en contenidos",
                    "a:has-text('Progreso en contenidos')"
                ]
                self._click_report_item(selectors, "modulo_content_progress", take_screenshot=False)
                self.page.wait_for_timeout(5000)
            
            # GARANTIZAR screenshot DENTRO del módulo - SIEMPRE
            if take_screenshot:
                try:
                    # Esperar a que el módulo cargue completamente
                    print(f"   ⏳ Esperando carga completa del módulo...")
                    
                    # Esperar múltiples estados de carga
                    try:
                        self.page.wait_for_load_state("networkidle", timeout=40000)
                    except Exception:
                        try:
                            self.page.wait_for_load_state("load", timeout=30000)
                        except Exception:
                            self.page.wait_for_load_state("domcontentloaded", timeout=20000)
                    
                    # Esperar a que iframes carguen (Power BI puede estar en iframe)
                    try:
                        frames = self.page.frames
                        if len(frames) > 1:  # Hay iframes
                            print(f"   🔄 Detectados {len(frames)} frames, esperando carga...")
                            for i, frame in enumerate(frames):
                                try:
                                    print(f"      Frame {i+1}: Esperando networkidle...")
                                    frame.wait_for_load_state("networkidle", timeout=30000)
                                    print(f"      Frame {i+1}: networkidle completado")
                                except Exception:
                                    try:
                                        print(f"      Frame {i+1}: Esperando load...")
                                        frame.wait_for_load_state("load", timeout=25000)
                                        print(f"      Frame {i+1}: load completado")
                                    except Exception:
                                        try:
                                            print(f"      Frame {i+1}: Esperando domcontentloaded...")
                                            frame.wait_for_load_state("domcontentloaded", timeout=20000)
                                            print(f"      Frame {i+1}: domcontentloaded completado")
                                        except Exception:
                                            print(f"      Frame {i+1}: Timeout, continuando...")
                                            pass
                    except Exception as e:
                        print(f"   ⚠️  Error esperando frames: {str(e)}")
                    
                    # Hacer scroll para activar lazy loading y cargar contenido
                    print(f"   📜 Haciendo scroll para activar carga de contenido...")
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Esperar a elementos específicos del módulo antes de screenshot
                    print(f"   🔍 Buscando elementos específicos del módulo...")
                    selectores_esperar = [
                        "select[name*='Grado'], select[name*='grado'], select[id*='Grado'], select[id*='grado']",
                        "select[name*='Curso'], select[name*='curso'], select[id*='Curso'], select[id*='curso']",
                        "[class*='filter'], [class*='Filter'], [id*='filter'], [id*='Filter']",
                        "[class*='progress'], [class*='Progress'], [id*='progress']",
                        "table, [role='table'], [class*='table'], [class*='Table']",
                        "[class*='powerbi'], iframe[src*='powerbi'], iframe[src*='PowerBI']",
                        "button:has-text('Descargar'), [class*='download'], [class*='Download']"
                    ]
                    
                    elementos_cargados = False
                    for selector in selectores_esperar:
                        try:
                            element = self.page.locator(selector).first
                            if element.count() > 0:
                                element.wait_for(state="visible", timeout=20000)
                                elementos_cargados = True
                                print(f"   ✅ Elemento detectado: {selector}")
                                # Si encontramos un elemento, esperar un poco más para que cargue completamente
                                self.page.wait_for_timeout(3000)
                                break
                        except Exception:
                            continue
                    
                    # Esperar adicional para contenido dinámico y Power BI (dinámico basado en iframes)
                    try:
                        frames_count = len(self.page.frames)
                        if frames_count > 1:
                            # Si hay iframes (Power BI), esperar más tiempo
                            wait_time = 10000  # 10 segundos para Power BI
                            print(f"   ⏳ Esperando contenido dinámico y Power BI ({wait_time/1000}s - {frames_count} frames detectados)...")
                        else:
                            # Si no hay iframes, esperar menos tiempo
                            wait_time = 3000  # 3 segundos
                            print(f"   ⏳ Esperando contenido dinámico ({wait_time/1000}s)...")
                        self.page.wait_for_timeout(wait_time)
                    except Exception:
                        # Fallback: espera mínima
                        self.page.wait_for_timeout(5000)
                    
                    # Hacer scroll nuevamente para asegurar que todo está visible
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Verificar contenido antes de screenshot
                    page_content = self.page.content()
                    page_content_lower = page_content.lower()
                    
                    # Verificar que NO estamos en página de error
                    es_pagina_error = (
                        'página no encontrada' in page_content_lower or
                        'page not found' in page_content_lower or
                        '404' in page_content_lower or
                        'not found' in page_content_lower or
                        'error 404' in page_content_lower
                    )
                    
                    if es_pagina_error:
                        print(f"   ❌ ERROR: Página de error detectada, no se tomará screenshot")
                        print(f"   🔄 Intentando navegar de nuevo...")
                        raise Exception("Página de error detectada - 404")
                    
                    tiene_tabla = self.page.locator("table, [role='table'], [class*='table'], [class*='grid']").count() > 0
                    tiene_filtros = self.page.locator("select, [class*='filter'], [class*='Filter']").count() > 0
                    tiene_contenido = len(page_content) > 5000  # Aumentado a 5000
                    
                    # Verificar URL actual
                    url_actual = self.page.url
                    print(f"   📍 URL actual: {url_actual}")
                    print(f"   📊 Contenido: {len(page_content)} caracteres, Tablas: {tiene_tabla}, Filtros: {tiene_filtros}")
                    
                    if tiene_contenido or tiene_tabla or tiene_filtros:
                        print(f"   📸 Tomando screenshot DENTRO de Progreso en contenidos...")
                        screenshot_path = self.take_screenshot("modulo_content_progress_dentro")
                        if screenshot_path:
                            print(f"   ✅ Screenshot DENTRO guardado: modulo_content_progress_dentro.png")
                        
                        # Esperar más para asegurar que todo el contenido dinámico cargó
                        self.page.wait_for_timeout(10000)  # 10 segundos adicionales
                        screenshot_path_2 = self.take_screenshot("modulo_content_progress_dentro_final")
                        if screenshot_path_2:
                            print(f"   ✅ Screenshot adicional guardado: modulo_content_progress_dentro_final.png")
                    else:
                        print(f"   ⚠️  Contenido limitado, tomando screenshot de todas formas...")
                        self.take_screenshot("modulo_content_progress_dentro_contenido_limite")
                except Exception as e:
                    print(f"   ❌ Error al tomar screenshot dentro del módulo: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    # Screenshot de emergencia
                    try:
                        self.take_screenshot("modulo_content_progress_dentro_emergencia")
                    except Exception:
                        pass
        except Exception as e:
            print(f"❌ Error en click_content_progress: {str(e)}")
            import traceback
            traceback.print_exc()
            if take_screenshot:
                try:
                    self.take_screenshot("modulo_content_progress_error")
                except Exception:
                    pass
    
    def click_evaluation_grid(self, take_screenshot: bool = True):
        """
        Navega a "Rejilla de evaluación" usando navegación directa por URL
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        print(f"🔍 Navegando a: Rejilla de evaluación")
        
        try:
            # Obtener URL base actual
            current_url = self.page.url
            base_url = current_url.split('/reports')[0] if '/reports' in current_url else current_url.split('/login')[0] if '/login' in current_url else current_url.rsplit('/', 1)[0]
            
            # URLs posibles para el módulo de rejilla de evaluación
            # Usar /misc/ para QA según la estructura real
            posibles_urls = [
                f"{base_url}/misc/reportRejillaEvaluacion",
                f"{base_url}/reportRejillaEvaluacion",
                f"{base_url}/reports/teacher/factor/profesor/evaluation-grid",
                f"{base_url}/reports/teacher/factor/profesor/evaluation_grid",
                f"{base_url}/reports/evaluation-grid",
                f"{base_url}/reports/evaluation_grid",
                f"{base_url}/reports/grid",
                f"{base_url}/reports/rejilla"
            ]
            
            navegado = False
            url_final = None
            
            # Intentar navegar a cada URL posible
            for url_intento in posibles_urls:
                try:
                    print(f"   🔄 Intentando URL: {url_intento}")
                    self.page.goto(url_intento, wait_until="domcontentloaded", timeout=15000)
                    self.page.wait_for_timeout(5000)
                    
                    # Verificar que realmente navegamos y NO estamos en página de error
                    page_content_check = self.page.content().lower()
                    es_pagina_error = (
                        'página no encontrada' in page_content_check or
                        'page not found' in page_content_check or
                        '404' in page_content_check or
                        'not found' in page_content_check or
                        'error 404' in page_content_check
                    )
                    
                    if not es_pagina_error and (url_intento in self.page.url or '/evaluation' in self.page.url.lower() or '/grid' in self.page.url.lower() or '/rejilla' in self.page.url.lower()):
                        # Verificar que hay contenido del módulo
                        try:
                            tiene_tabla = self.page.locator("table, [role='table'], [class*='table'], [class*='grid']").count() > 0
                            tiene_contenido = len(self.page.content()) > 2000
                            
                            if tiene_tabla or tiene_contenido:
                                print(f"   ✅ Navegación exitosa a: {url_intento}")
                                navegado = True
                                url_final = url_intento
                                break
                            else:
                                print(f"   ⚠️  URL válida pero contenido insuficiente")
                        except Exception:
                            pass
                    elif es_pagina_error:
                        print(f"   ❌ Página de error detectada, intentando siguiente URL...")
                        continue
                except Exception as e:
                    print(f"   ⚠️  Error con URL {url_intento}: {str(e)}")
                    continue
            
            if not navegado:
                print(f"⚠️  No se pudo navegar por URL directa, intentando por menú...")
                # Fallback: intentar por menú
                selectors = [
                    "span.menu-item:has-text('Rejilla de evaluación')",
                    "text=Rejilla de evaluación",
                    "a:has-text('Rejilla de evaluación')"
                ]
                self._click_report_item(selectors, "modulo_evaluation_grid", take_screenshot=False)
                self.page.wait_for_timeout(5000)
            
            # GARANTIZAR screenshot DENTRO del módulo - SIEMPRE
            if take_screenshot:
                try:
                    # Esperar a que el módulo cargue completamente
                    print(f"   ⏳ Esperando carga completa del módulo...")
                    
                    # Esperar múltiples estados de carga
                    try:
                        self.page.wait_for_load_state("networkidle", timeout=40000)
                    except Exception:
                        try:
                            self.page.wait_for_load_state("load", timeout=30000)
                        except Exception:
                            self.page.wait_for_load_state("domcontentloaded", timeout=20000)
                    
                    # Esperar a que iframes carguen (Power BI puede estar en iframe)
                    try:
                        frames = self.page.frames
                        if len(frames) > 1:  # Hay iframes
                            print(f"   🔄 Detectados {len(frames)} frames, esperando carga...")
                            for i, frame in enumerate(frames):
                                try:
                                    print(f"      Frame {i+1}: Esperando networkidle...")
                                    frame.wait_for_load_state("networkidle", timeout=30000)
                                    print(f"      Frame {i+1}: networkidle completado")
                                except Exception:
                                    try:
                                        print(f"      Frame {i+1}: Esperando load...")
                                        frame.wait_for_load_state("load", timeout=25000)
                                        print(f"      Frame {i+1}: load completado")
                                    except Exception:
                                        try:
                                            print(f"      Frame {i+1}: Esperando domcontentloaded...")
                                            frame.wait_for_load_state("domcontentloaded", timeout=20000)
                                            print(f"      Frame {i+1}: domcontentloaded completado")
                                        except Exception:
                                            print(f"      Frame {i+1}: Timeout, continuando...")
                                            pass
                    except Exception as e:
                        print(f"   ⚠️  Error esperando frames: {str(e)}")
                    
                    # Hacer scroll para activar lazy loading y cargar contenido
                    print(f"   📜 Haciendo scroll para activar carga de contenido...")
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        self.page.wait_for_timeout(2000)
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Esperar a elementos específicos del módulo antes de screenshot
                    print(f"   🔍 Buscando elementos específicos del módulo...")
                    selectores_esperar = [
                        "select[name*='Grado'], select[name*='grado'], select[id*='Grado'], select[id*='grado']",
                        "select[name*='Curso'], select[name*='curso'], select[id*='Curso'], select[id*='curso']",
                        "select[name*='Evaluación'], select[name*='evaluacion'], select[id*='Evaluación'], select[id*='evaluacion']",
                        "[class*='filter'], [class*='Filter'], [id*='filter'], [id*='Filter']",
                        "[class*='grid'], [class*='Grid'], [id*='grid']",
                        "table, [role='table'], [class*='table'], [class*='Table']",
                        "[class*='powerbi'], iframe[src*='powerbi'], iframe[src*='PowerBI']",
                        "button:has-text('Descargar'), [class*='download'], [class*='Download']"
                    ]
                    
                    elementos_cargados = False
                    for selector in selectores_esperar:
                        try:
                            element = self.page.locator(selector).first
                            if element.count() > 0:
                                element.wait_for(state="visible", timeout=20000)
                                elementos_cargados = True
                                print(f"   ✅ Elemento detectado: {selector}")
                                # Si encontramos un elemento, esperar un poco más para que cargue completamente
                                self.page.wait_for_timeout(3000)
                                break
                        except Exception:
                            continue
                    
                    # Esperar adicional para contenido dinámico y Power BI (dinámico basado en iframes)
                    try:
                        frames_count = len(self.page.frames)
                        if frames_count > 1:
                            # Si hay iframes (Power BI), esperar más tiempo
                            wait_time = 10000  # 10 segundos para Power BI
                            print(f"   ⏳ Esperando contenido dinámico y Power BI ({wait_time/1000}s - {frames_count} frames detectados)...")
                        else:
                            # Si no hay iframes, esperar menos tiempo
                            wait_time = 3000  # 3 segundos
                            print(f"   ⏳ Esperando contenido dinámico ({wait_time/1000}s)...")
                        self.page.wait_for_timeout(wait_time)
                    except Exception:
                        # Fallback: espera mínima
                        self.page.wait_for_timeout(5000)
                    
                    # Hacer scroll nuevamente para asegurar que todo está visible
                    try:
                        self.page.evaluate("window.scrollTo(0, 0)")
                        self.page.wait_for_timeout(2000)
                    except Exception:
                        pass
                    
                    # Verificar contenido antes de screenshot
                    page_content = self.page.content()
                    page_content_lower = page_content.lower()
                    
                    # Verificar que NO estamos en página de error
                    es_pagina_error = (
                        'página no encontrada' in page_content_lower or
                        'page not found' in page_content_lower or
                        '404' in page_content_lower or
                        'not found' in page_content_lower or
                        'error 404' in page_content_lower
                    )
                    
                    if es_pagina_error:
                        print(f"   ❌ ERROR: Página de error detectada, no se tomará screenshot")
                        print(f"   🔄 Intentando navegar de nuevo...")
                        raise Exception("Página de error detectada - 404")
                    
                    tiene_tabla = self.page.locator("table, [role='table'], [class*='table'], [class*='grid']").count() > 0
                    tiene_filtros = self.page.locator("select, [class*='filter'], [class*='Filter']").count() > 0
                    tiene_contenido = len(page_content) > 5000  # Aumentado a 5000
                    
                    # Verificar URL actual
                    url_actual = self.page.url
                    print(f"   📍 URL actual: {url_actual}")
                    print(f"   📊 Contenido: {len(page_content)} caracteres, Tablas: {tiene_tabla}, Filtros: {tiene_filtros}")
                    
                    if tiene_contenido or tiene_tabla or tiene_filtros:
                        print(f"   📸 Tomando screenshot DENTRO de Rejilla de evaluación...")
                        screenshot_path = self.take_screenshot("modulo_evaluation_grid_dentro")
                        if screenshot_path:
                            print(f"   ✅ Screenshot DENTRO guardado: modulo_evaluation_grid_dentro.png")
                        
                        # Esperar más para asegurar que todo el contenido dinámico cargó
                        self.page.wait_for_timeout(10000)  # 10 segundos adicionales
                        screenshot_path_2 = self.take_screenshot("modulo_evaluation_grid_dentro_final")
                        if screenshot_path_2:
                            print(f"   ✅ Screenshot adicional guardado: modulo_evaluation_grid_dentro_final.png")
                    else:
                        print(f"   ⚠️  Contenido limitado, tomando screenshot de todas formas...")
                        self.take_screenshot("modulo_evaluation_grid_dentro_contenido_limite")
                except Exception as e:
                    print(f"   ❌ Error al tomar screenshot dentro del módulo: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    # Screenshot de emergencia
                    try:
                        self.take_screenshot("modulo_evaluation_grid_dentro_emergencia")
                    except Exception:
                        pass
        except Exception as e:
            print(f"❌ Error en click_evaluation_grid: {str(e)}")
            import traceback
            traceback.print_exc()
            if take_screenshot:
                try:
                    self.take_screenshot("modulo_evaluation_grid_error")
                except Exception:
                    pass
    
    def click_reinforcement_content(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Contenido de refuerzo"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Contenido de refuerzo')",
            "text=Contenido de refuerzo"
        ]
        self._click_report_item(selectors, "reporte_reinforcement_content", take_screenshot)
    
    def click_microcontent(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Microcontenidos"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Microcontenidos')",
            "text=Microcontenidos"
        ]
        self._click_report_item(selectors, "reporte_microcontent", take_screenshot)
    
    def click_masterclass(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Masterclass"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "span.menu-item:has-text('Masterclass')",
            "text=Masterclass"
        ]
        self._click_report_item(selectors, "reporte_masterclass", take_screenshot)
    
    def click_quizzes(self, take_screenshot: bool = True):
        """
        Hace click en el enlace de "Quizzes"
        
        Args:
            take_screenshot: Si True, toma screenshot después de navegar
        """
        selectors = [
            "a[href='/quizzes']",
            "a[href='/quizzes'] span.menu-item:has-text('Quizzes')",
            "text=Quizzes"
        ]
        self._click_report_item(selectors, "reporte_quizzes", take_screenshot)
    
    def is_report_displayed(self) -> bool:
        """
        Verifica si el reporte está siendo mostrado
        
        Returns:
            True si el reporte es visible, False en caso contrario
        """
        # Buscar elementos comunes de reportes (gráficos, tablas, etc.)
        report_indicators = [
            "[class*='chart']",
            "[class*='graph']",
            "[class*='report']",
            "canvas",
            "svg",
            "table",
            "[class*='table']"
        ]
        
        for indicator in report_indicators:
            if self.is_visible(indicator, timeout=5000):
                return True
        
        return False
    
    def is_mandatory_field_message_visible(self) -> bool:
        """
        Verifica si el mensaje de campo obligatorio es visible
        
        Returns:
            True si es visible, False en caso contrario
        """
        return self.is_visible(self.MANDATORY_FIELD_MESSAGE, timeout=5000)
    
    def wait_for_report_to_load(self, timeout: int = 30000):
        """
        Espera a que el reporte se cargue completamente
        
        Args:
            timeout: Timeout en milisegundos
        """
        # Esperar a que la red esté inactiva
        wait_for_network_idle(self.page, timeout=timeout)
        
        # Esperar a que aparezcan elementos de reporte
        self.wait_for_element(self.REPORT_CONTENT, timeout=timeout)
    
    def get_all_calendars(self) -> list:
        """
        Obtiene todos los calendarios disponibles para el usuario actual
        
        Returns:
            Lista de diccionarios con información de calendarios:
            [
                {"value": "2024_B", "label": "2024 Calendario B", "sanitized": "2024_Calendario_B"},
                ...
            ]
        """
        return get_available_calendars(self.page)
    
    def select_calendar(self, calendar: str):
        """
        Selecciona un calendario del dropdown
        
        Args:
            calendar: Calendario a seleccionar (puede ser "2025_A", "2025_B" o el texto completo "2025 Calendario A")
        """
        # Si es una clave de CALENDARS, obtener el texto
        calendar_text = CALENDARS.get(calendar, calendar)
        
        # Intentar seleccionar el calendario
        success = select_calendar(self.page, calendar_text)
        
        if not success:
            raise Exception(f"No se pudo seleccionar el calendario '{calendar_text}'")
        
        # Validar que el cambio se aplicó
        if not validate_calendar_change(self.page, calendar_text):
            print(f"⚠️  Advertencia: No se pudo validar el cambio de calendario a '{calendar_text}'")
        
        # Esperar a que la página se actualice completamente
        wait_for_network_idle(self.page, timeout=15000)
        self.page.wait_for_timeout(3000)  # Espera adicional para cambios visuales
    
    def navigate_to_report(self, report_name: str, base_url: str = None, take_screenshot: bool = True):
        """
        Navega a una URL de reporte específica
        
        Args:
            report_name: Nombre del reporte (key de REPORTS_URLS)
            base_url: URL base (opcional, por defecto usa PLATFORM_URL)
            take_screenshot: Si True, toma screenshot después de navegar
        """
        if report_name not in REPORTS_URLS:
            raise ValueError(f"Reporte '{report_name}' no existe. Opciones: {list(REPORTS_URLS.keys())}")
        
        url = REPORTS_URLS[report_name]
        if base_url:
            # Reemplazar la URL base si se proporciona
            url = url.replace(PLATFORM_URL, base_url)
        
        screenshot_name = f"reporte_{report_name}"[:40]  # Limitar a 40 caracteres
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
                
                # Esperar a que elementos de contenido del reporte estén visibles
                # Estos elementos indican que el reporte realmente cargó sus datos
                content_selectors = [
                    "table tbody tr",  # Filas de tabla (datos del reporte)
                    "table tbody td",  # Celdas de tabla
                    ".report-content table tr",  # Filas en contenido de reporte
                    ".report-content",  # Contenido del reporte
                    "[class*='report'] table tr",  # Tablas en reportes
                    "table",  # Tabla en general
                    "[class*='chart']",  # Gráficos
                    "[class*='graph']",  # Gráficos
                    "canvas",  # Canvas para gráficos
                ]
                
                content_loaded = False
                for selector in content_selectors:
                    try:
                        element = self.page.locator(selector).first
                        if element.count() > 0:
                            # Esperar a que el elemento esté visible y tenga contenido
                            element.wait_for(state="visible", timeout=10000)
                            # Verificar que realmente tiene contenido
                            if element.count() > 0:
                                content_loaded = True
                                break
                    except Exception:
                        continue
                
                # Si no encontramos contenido específico, esperar a elementos generales
                if not content_loaded:
                    fallback_selectors = [
                        "main",  # Contenido principal
                        "[role='main']",  # ARIA main
                        ".main-content",  # Contenido principal
                        "article",  # Artículo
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
                self.take_screenshot(f"modulo_{report_name}_cargado")
            except Exception:
                pass  # No fallar si no se puede tomar screenshot
    
    def navigate_to_reinforcement_monitoring(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de monitoreo de refuerzo"""
        self.navigate_to_report("reinforcement_monitoring", base_url, take_screenshot=take_screenshot)
    
    def navigate_to_evaluation_grid(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de rejilla de evaluación"""
        self.navigate_to_report("evaluation_grid", base_url, take_screenshot=take_screenshot)
    
    def navigate_to_fortalece(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de Fortalece"""
        self.navigate_to_report("fortalece", base_url, take_screenshot=take_screenshot)
    
    def navigate_to_contenidos(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de Contenidos"""
        self.navigate_to_report("contenidos", base_url, take_screenshot=take_screenshot)
    
    def navigate_to_masterclass(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de Masterclass"""
        self.navigate_to_report("masterclass", base_url, take_screenshot=take_screenshot)
    
    def navigate_to_quizzes(self, base_url: str = None, take_screenshot: bool = True):
        """Navega a la página de Quizzes"""
        self.navigate_to_report("quizzes", base_url, take_screenshot=take_screenshot)

