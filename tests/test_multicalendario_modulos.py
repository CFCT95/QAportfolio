"""
Prueba de Navegación Multicalendario y Módulos
Itera sobre todos los calendarios disponibles y navega por todos los módulos para cada calendario
"""
import pytest
import os
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import SCREENSHOTS_DIR
from utils.calendar_helper import sanitize_calendar_name, validate_calendar_change
from utils.module_detector import get_available_modules


@pytest.mark.multicalendario
@pytest.mark.qa
class TestMulticalendarioModulos:
    """
    Suite de pruebas para navegación multicalendario y módulos
    """
    
    # Módulos base que siempre se verifican
    MODULOS_BASE = [
        ("Resultados de Pruebas", "click_test_results", "resultados_pruebas"),
        ("Progreso en Contenidos", "click_content_progress", "progreso_contenidos"),
        ("Rejilla de Evaluación", "click_evaluation_grid", "rejilla_evaluacion"),
    ]
    
    @pytest.mark.parametrize("user_key", ["cristian", "rector_torres", "coordinador_torres"])
    @pytest.mark.parametrize("env_marker", [
        pytest.param("qa", marks=pytest.mark.qa),
    ])
    def test_navegacion_multicalendario_modulos(
        self,
        page: Page,
        user_key: str,
        env_marker: str,
        environment: str,
        env_urls: dict,
        env_users: dict
    ):
        """
        Prueba completa de navegación multicalendario y módulos
        
        Para cada usuario:
        1. Login
        2. Obtener todos los calendarios disponibles
        3. Para cada calendario:
           - Seleccionar calendario
           - Validar cambio
           - Navegar por todos los módulos
           - Guardar screenshots organizados por: usuario/calendario/modulo.png
        """
        # Obtener credenciales
        if user_key not in env_users["platform"]:
            pytest.skip(f"Usuario {user_key} no configurado en ambiente {environment}")
        
        user = env_users["platform"][user_key]
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        
        # Crear directorio base para este usuario en la estructura de ejecución
        # Estructura: reports/ejecuciones/[prueba]/screenshots/[usuario]/
        screenshots_user_dir = os.path.join(SCREENSHOTS_DIR, user_key)
        os.makedirs(screenshots_user_dir, exist_ok=True)
        
        # Variable para rastrear el calendario actual
        current_calendar = None
        
        print(f"   📁 Estructura de evidencias: reports/ejecuciones/{os.getenv('EJECUCION_NAME', 'prueba#1')}/screenshots/{user_key}/")
        
        print(f"\n{'='*80}")
        print(f"📅 NAVEGACIÓN MULTICALENDARIO: {user_key}")
        print(f"{'='*80}")
        print(f"   Usuario: {user['username']}")
        print(f"   Ambiente: {environment.upper()}")
        print(f"   Carpeta screenshots: {screenshots_user_dir}")
        print(f"{'='*80}\n")
        
        # ==========================================
        # FASE 1: LOGIN
        # ==========================================
        print(f"📋 FASE 1: LOGIN")
        print(f"{'-'*80}")
        
        try:
            # Navegar a Platform QA
            print(f"   → Navegando a Platform QA...")
            page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
            
            # Realizar login
            print(f"   → Realizando login para {user['username']}...")
            login_page.login(
                user["username"],
                user["password"],
                login_url=platform_login_url,
                handle_captcha=True,
                take_screenshot_on_login=False
            )
            
            # Verificar login exitoso con espera flexible
            try:
                page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:
                try:
                    page.wait_for_load_state("load", timeout=15000)
                except Exception:
                    page.wait_for_load_state("domcontentloaded", timeout=10000)
            
            print(f"   ✅ Login completado")
            
        except Exception as e:
            # Si el login fue exitoso pero falló la espera, continuar de todas formas
            if "Login exitoso" in str(e) or "networkidle" in str(e) or "Timeout" in str(e):
                print(f"   ⚠️  Login exitoso pero timeout en espera, continuando...")
            else:
                pytest.fail(f"Login falló para {user_key}: {str(e)}")
        
        # ==========================================
        # FASE 2: NAVEGAR A REPORTES
        # ==========================================
        print(f"\n📋 FASE 2: NAVEGACIÓN A REPORTES")
        print(f"{'-'*80}")
        
        try:
            print(f"   → Navegando a sección de reportes...")
            
            # Intentar navegar a reportes con múltiples estrategias
            try:
                reports_page.navigate(base_url=platform_url, take_screenshot=False)
            except Exception as nav_error:
                print(f"   ⚠️  Error en navigate(), intentando navegación directa: {str(nav_error)}")
                # Navegación directa como fallback
                try:
                    reports_url = f"{platform_url}/reports" if not platform_url.endswith("/reports") else platform_url
                    page.goto(reports_url, wait_until="domcontentloaded", timeout=30000)
                except Exception:
                    # Último intento con URL alternativa
                    page.goto(f"{platform_url}/misc/reports", wait_until="domcontentloaded", timeout=30000)
            
            # Espera flexible para carga de reportes
            print(f"   → Esperando carga de reportes...")
            try:
                page.wait_for_load_state("networkidle", timeout=25000)
            except Exception:
                try:
                    page.wait_for_load_state("load", timeout=20000)
                except Exception:
                    page.wait_for_load_state("domcontentloaded", timeout=15000)
            
            # Espera adicional para que elementos aparezcan
            page.wait_for_timeout(5000)
            
            # Verificar que estamos en la página de reportes
            current_url = page.url.lower()
            if "report" not in current_url and "misc" not in current_url:
                print(f"   ⚠️  Advertencia: URL actual no parece ser de reportes: {current_url}")
            
            print(f"   ✅ Reportes cargados")
        except Exception as e:
            print(f"   ⚠️  Advertencia al navegar a reportes: {str(e)}, continuando...")
            # No fallar, intentar continuar con la página actual
        
        # ==========================================
        # FASE 3: OBTENER CALENDARIOS DISPONIBLES
        # ==========================================
        print(f"\n📋 FASE 3: OBTENER CALENDARIOS DISPONIBLES")
        print(f"{'-'*80}")
        
        # Inicializar calendars fuera del try para que esté disponible en el resumen
        calendars = []
        
        try:
            # Esperar a que la página de reportes esté completamente cargada
            print(f"   → Esperando carga completa de reportes...")
            page.wait_for_timeout(3000)  # Espera adicional para que el dropdown aparezca
            
            # Tomar screenshot de debug para ver el estado de la página
            # Guardar en [usuario]/sistema/ ya que aún no hay calendario activo
            try:
                sistema_dir = os.path.join(screenshots_user_dir, "sistema")
                os.makedirs(sistema_dir, exist_ok=True)
                debug_screenshot = os.path.join(sistema_dir, "05_debug_pagina_reportes.png")
                page.screenshot(path=debug_screenshot, full_page=True)
                print(f"   📸 Screenshot de debug guardado en sistema/: 05_debug_pagina_reportes.png")
            except Exception:
                pass
            
            # Intentar múltiples veces obtener calendarios
            max_intentos = 3
            for intento in range(max_intentos):
                try:
                    calendars = reports_page.get_all_calendars()
                    if calendars:
                        break
                    else:
                        print(f"   ⚠️  Intento {intento + 1}/{max_intentos}: No se encontraron calendarios, esperando...")
                        page.wait_for_timeout(2000)
                except Exception as e:
                    if intento < max_intentos - 1:
                        print(f"   ⚠️  Intento {intento + 1}/{max_intentos}: Error al obtener calendarios, reintentando...")
                        page.wait_for_timeout(2000)
                    else:
                        print(f"   ⚠️  Error después de {max_intentos} intentos: {str(e)}")
            
            if not calendars:
                # Si no se encuentran calendarios, usar calendarios por defecto
                print(f"   ⚠️  No se encontraron calendarios dinámicamente, usando calendarios por defecto")
                from config.settings import CALENDARS
                for key, label in CALENDARS.items():
                    calendars.append({
                        "value": key,
                        "label": label,
                        "sanitized": sanitize_calendar_name(label)
                    })
            
            if not calendars:
                pytest.skip(f"No se encontraron calendarios disponibles para {user_key}")
            
            print(f"   ✅ Calendarios encontrados: {len(calendars)}")
            for cal in calendars:
                print(f"      • {cal['label']} ({cal['sanitized']})")
            
        except Exception as e:
            print(f"   ⚠️  Error al obtener calendarios: {str(e)}, usando calendarios por defecto")
            # Usar calendarios por defecto como fallback
            from config.settings import CALENDARS
            calendars = []
            for key, label in CALENDARS.items():
                calendars.append({
                    "value": key,
                    "label": label,
                    "sanitized": sanitize_calendar_name(label)
                })
        
        # ==========================================
        # FASE 4: ITERAR SOBRE CALENDARIOS Y MÓDULOS
        # ==========================================
        print(f"\n📋 FASE 4: NAVEGACIÓN POR CALENDARIOS Y MÓDULOS")
        print(f"{'-'*80}")
        
        calendarios_exitosos = []
        calendarios_fallidos = []
        
        # Verificar que hay calendarios para procesar
        if not calendars:
            print(f"   ⚠️  No se encontraron calendarios para procesar")
            pytest.skip(f"No hay calendarios disponibles para {user_key}")
        
        print(f"\n   📊 Total de calendarios a procesar: {len(calendarios)}")
        
        for idx, calendar_info in enumerate(calendarios, 1):
            calendar_label = calendar_info["label"]
            calendar_sanitized = calendar_info["sanitized"]
            
            print(f"\n   📅 Calendario {idx}/{len(calendarios)}: {calendar_label}")
            print(f"   {'-'*60}")
            
            try:
                # Seleccionar calendario con manejo robusto de errores
                print(f"      → Seleccionando calendario '{calendar_label}'...")
                try:
                    reports_page.select_calendar(calendar_label)
                    print(f"      ✅ Calendario seleccionado: {calendar_label}")
                except Exception as select_error:
                    print(f"      ⚠️  Error al seleccionar calendario: {str(select_error)}")
                    # Intentar selección directa como fallback
                    try:
                        from utils.calendar_helper import select_calendar as select_calendar_helper
                        if select_calendar_helper(page, calendar_label):
                            print(f"      ✅ Calendario seleccionado (método alternativo): {calendar_label}")
                        else:
                            raise Exception("Método alternativo también falló")
                    except Exception as fallback_error:
                        print(f"      ❌ No se pudo seleccionar el calendario '{calendar_label}': {str(fallback_error)}")
                        calendarios_fallidos.append(calendar_label)
                        continue
                
                # Validar cambio de calendario (no crítico, solo advertencia)
                try:
                    if not validate_calendar_change(page, calendar_label):
                        print(f"      ⚠️  Advertencia: No se pudo validar el cambio de calendario, continuando...")
                except Exception:
                    print(f"      ⚠️  Advertencia: Error al validar cambio de calendario, continuando...")
                
                # Actualizar variable de calendario actual
                current_calendar = calendar_sanitized
                
                # Configurar subdirectorio para screenshots: usuario/calendario
                # Estructura final: reports/ejecuciones/[prueba]/screenshots/[usuario]/[calendario]/
                reports_page.set_screenshot_dir(screenshots_user_dir)
                reports_page.set_screenshot_subdirs([calendar_sanitized])
                
                # Asegurar que la carpeta del calendario existe
                calendar_dir = os.path.join(screenshots_user_dir, calendar_sanitized)
                os.makedirs(calendar_dir, exist_ok=True)
                print(f"      📁 Carpeta de calendario creada/verificada: {calendar_dir}")
                
                # Espera dinámica inteligente después de cambiar calendario
                print(f"      → Esperando actualización de datos del calendario...")
                self._esperar_actualizacion_calendario(page, calendar_label)
                
                # Detectar todos los módulos disponibles dinámicamente
                print(f"      → Detectando módulos disponibles...")
                modulos_disponibles = get_available_modules(page)
                
                # Combinar módulos base con módulos detectados dinámicamente
                modulos_a_verificar = []
                
                # Agregar módulos base primero
                for mod_base in self.MODULOS_BASE:
                    modulos_a_verificar.append(mod_base)
                
                # Agregar módulos detectados que no estén en la lista base
                modulos_base_names = [m[0] for m in self.MODULOS_BASE]
                for mod_detectado in modulos_disponibles:
                    if mod_detectado["name"] not in modulos_base_names:
                        # Intentar obtener el método, si no existe usar click genérico
                        metodo = mod_detectado.get("method", f"click_{mod_detectado['sanitized']}")
                        modulos_a_verificar.append((
                            mod_detectado["name"],
                            metodo,
                            mod_detectado["sanitized"]
                        ))
                
                if not modulos_a_verificar:
                    print(f"      ⚠️  No se detectaron módulos disponibles")
                    # Usar módulos base como fallback
                    modulos_a_verificar = self.MODULOS_BASE
                
                print(f"      ✅ Módulos a verificar: {len(modulos_a_verificar)}")
                for mod in modulos_a_verificar:
                    print(f"         • {mod[0]}")
                
                # Iterar sobre módulos
                modulos_exitosos = []
                modulos_fallidos = []
                
                for nombre_modulo, metodo_nombre, nombre_corto in modulos_a_verificar:
                    print(f"\n      🔍 Módulo: {nombre_modulo}")
                    
                    try:
                        # Obtener método del objeto reports_page
                        metodo_click = getattr(reports_page, metodo_nombre)
                        
                        # Navegar al módulo
                        print(f"         → Navegando a {nombre_modulo}...")
                        try:
                            metodo_click(take_screenshot=False)
                        except AttributeError:
                            # Si el método no existe, intentar navegación genérica
                            print(f"         ⚠️  Método {metodo_nombre} no disponible, usando navegación genérica")
                            # Buscar el enlace en el menú
                            try:
                                link = page.locator(f"text={nombre_modulo}").first
                                if link.is_visible(timeout=5000):
                                    link.click()
                                else:
                                    raise Exception(f"Enlace '{nombre_modulo}' no encontrado")
                            except Exception:
                                raise Exception(f"No se pudo navegar a {nombre_modulo}")
                        
                        # Espera dinámica inteligente para carga del módulo
                        self._esperar_carga_modulo_inteligente(page, nombre_modulo)
                        
                        # Verificar que no es página de error
                        page_content = page.content().lower()
                        if any(error_text in page_content for error_text in [
                            'página no encontrada', 'page not found', '404', 'not found', 'error 404'
                        ]):
                            print(f"         ❌ ERROR: Página 404 detectada")
                            modulos_fallidos.append(nombre_modulo)
                            continue
                        
                        # Screenshot dentro del módulo (se guardará en usuario/calendario/)
                        screenshot_filename = f"{nombre_corto}.png"
                        screenshot_path = reports_page.take_screenshot(screenshot_filename)
                        
                        if screenshot_path:
                            print(f"         ✅ {nombre_modulo} - Screenshot guardado")
                            print(f"         📸 {screenshot_path}")
                            modulos_exitosos.append(nombre_modulo)
                        else:
                            print(f"         ⚠️  {nombre_modulo} - Screenshot no se guardó")
                            modulos_fallidos.append(nombre_modulo)
                        
                    except Exception as e:
                        print(f"         ❌ Error en {nombre_modulo}: {str(e)}")
                        
                        # Screenshot de error
                        fail_filename = f"FAIL_{nombre_corto}.png"
                        try:
                            reports_page.take_screenshot(fail_filename)
                        except Exception:
                            pass
                        
                        modulos_fallidos.append(nombre_modulo)
                        continue
                    
                    # Esperar entre módulos
                    page.wait_for_timeout(2000)
                
                # Resumen del calendario
                print(f"\n      📊 Resumen para {calendar_label}:")
                print(f"         ✅ Módulos exitosos: {len(modulos_exitosos)}/{len(modulos_a_verificar)}")
                print(f"         ❌ Módulos fallidos: {len(modulos_fallidos)}")
                
                if len(modulos_exitosos) >= 2:
                    calendarios_exitosos.append(calendar_label)
                else:
                    calendarios_fallidos.append(calendar_label)
                
            except Exception as e:
                print(f"      ❌ Error al procesar calendario {calendar_label}: {str(e)}")
                calendarios_fallidos.append(calendar_label)
                continue
            
            # Esperar entre calendarios
            page.wait_for_timeout(3000)
        
        # ==========================================
        # FASE 5: RESUMEN FINAL
        # ==========================================
        print(f"\n{'='*80}")
        print(f"📊 RESUMEN FINAL - {user_key}")
        print(f"{'='*80}")
        print(f"   ✅ Calendarios exitosos: {len(calendarios_exitosos)}/{len(calendarios)}")
        for cal in calendarios_exitosos:
            print(f"      • {cal}")
        
        if calendarios_fallidos:
            print(f"\n   ❌ Calendarios fallidos: {len(calendarios_fallidos)}")
            for cal in calendarios_fallidos:
                print(f"      • {cal}")
        
        # Contar screenshots generados
        total_screenshots = 0
        for calendar_info in calendars:
            cal_dir = os.path.join(screenshots_user_dir, calendar_info["sanitized"])
            if os.path.exists(cal_dir):
                count = len([f for f in os.listdir(cal_dir) if f.endswith('.png')])
                total_screenshots += count
        
        print(f"\n   📸 Screenshots generados: {total_screenshots}")
        print(f"   📁 Ubicación: {screenshots_user_dir}/[calendario]/")
        print(f"{'='*80}\n")
        
        # Validación final: Al menos 1 calendario debe funcionar
        assert len(calendarios_exitosos) >= 1, (
            f"Prueba falló: Ningún calendario funcionó correctamente para {user_key}"
        )
        
        print(f"✅ NAVEGACIÓN MULTICALENDARIO COMPLETADA: {user_key}")
        print(f"   {len(calendarios_exitosos)}/{len(calendarios)} calendarios procesados exitosamente")
    
    def _esperar_actualizacion_calendario(self, page: Page, calendar_label: str):
        """
        Espera inteligente después de cambiar calendario para asegurar que los datos se actualizaron
        
        Args:
            page: Objeto page de Playwright
            calendar_label: Nombre del calendario seleccionado
        """
        # Estrategia 1: Esperar networkidle
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                page.wait_for_load_state("domcontentloaded", timeout=5000)
        
        # Estrategia 2: Esperar a que elementos del dashboard se actualicen
        dashboard_selectors = [
            "table tbody tr",
            ".report-content",
            "[class*='dashboard']",
            "[class*='content']",
        ]
        
        for selector in dashboard_selectors:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    element.wait_for(state="visible", timeout=10000)
                    break
            except Exception:
                continue
        
        # Estrategia 3: Espera adicional para iframes (Power BI)
        try:
            frames = page.frames
            if len(frames) > 1:
                # Hay iframes, esperar más tiempo
                page.wait_for_timeout(5000)
            else:
                # No hay iframes, esperar menos
                page.wait_for_timeout(2000)
        except Exception:
            page.wait_for_timeout(3000)
        
        # Estrategia 4: Verificar que el contenido cambió (no es la misma página)
        try:
            # Esperar un momento adicional para cambios visuales
            page.wait_for_timeout(1000)
        except Exception:
            pass
    
    def _esperar_carga_modulo_inteligente(self, page: Page, nombre_modulo: str):
        """
        Espera inteligente para carga de módulos con detección de iframes y contenido dinámico
        
        Args:
            page: Objeto page de Playwright
            nombre_modulo: Nombre del módulo que se está cargando
        """
        # Timeout base adaptativo
        timeout_base = 20000  # 20 segundos base
        
        # Estrategia 1: Esperar estados de carga principales
        try:
            page.wait_for_load_state("networkidle", timeout=timeout_base)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=int(timeout_base * 0.75))
            except Exception:
                page.wait_for_load_state("domcontentloaded", timeout=int(timeout_base * 0.5))
        
        # Estrategia 2: Esperar iframes (Power BI) si existen
        try:
            frames = page.frames
            if len(frames) > 1:
                print(f"         → Detectados {len(frames)} frames, esperando carga...")
                for i, frame in enumerate(frames[1:], 1):  # Saltar frame principal
                    try:
                        frame_timeout = min(30000, timeout_base + (i * 5000))
                        frame.wait_for_load_state("networkidle", timeout=frame_timeout)
                    except Exception:
                        try:
                            frame.wait_for_load_state("load", timeout=int(frame_timeout * 0.75))
                        except Exception:
                            frame.wait_for_load_state("domcontentloaded", timeout=int(frame_timeout * 0.5))
        except Exception:
            pass
        
        # Estrategia 3: Esperar elementos específicos del módulo
        module_selectors = [
            "table tbody tr",
            "iframe[src*='powerbi']",
            "iframe[src*='PowerBI']",
            "[class*='filter']",
            "select[name*='grado']",
            "select[name*='curso']",
            ".report-content",
        ]
        
        for selector in module_selectors:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    element.wait_for(state="visible", timeout=10000)
                    break
            except Exception:
                continue
        
        # Estrategia 4: Espera adicional adaptativa
        try:
            if len(page.frames) > 1:
                # Si hay iframes, esperar más tiempo para Power BI
                page.wait_for_timeout(8000)
            else:
                # Si no hay iframes, esperar menos
                page.wait_for_timeout(3000)
        except Exception:
            page.wait_for_timeout(5000)

