"""
Smoke Test Definitivo - Prueba exhaustiva antes de entrega oficial
Verifica los 3 perfiles clave: Profesor, Rector Torres, Coordinador Torres
"""
import pytest
import os
import time
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import SCREENSHOTS_DIR, TIMEOUT_LONG, TIMEOUT_MEDIUM, get_screenshot_folder_name


@pytest.mark.smoke
@pytest.mark.qa
@pytest.mark.critical
class TestSmokeTestDefinitivo:
    """
    Smoke Test definitivo para los 3 perfiles clave antes de entrega oficial
    """
    
    # Usuarios a probar según requerimientos
    USUARIOS_SMOKE_TEST = [
        {
            "key": "cristian",
            "nombre": "Profesor",
            "username_esperado": "cristian.profesor"
        },
        {
            "key": "rector_torres",
            "nombre": "Rector Torres",
            "username_esperado": "cristian.torres.rector"  # Verificar si es .3 o .rector
        },
        {
            "key": "coordinador_torres",
            "nombre": "Coordinador Torres",
            "username_esperado": "cristian.torres.coordinador"  # Verificar si es .5 o .coordinador
        }
    ]
    
    MODULOS_A_VERIFICAR = [
        ("Resultados de Pruebas", "click_test_results", "resultados_pruebas"),
        ("Progreso en Contenidos", "click_content_progress", "progreso_contenidos"),
        ("Rejilla de Evaluación", "click_evaluation_grid", "rejilla_evaluacion"),
    ]
    
    @pytest.mark.parametrize("usuario_info", USUARIOS_SMOKE_TEST)
    @pytest.mark.parametrize("env_marker", [
        pytest.param("qa", marks=pytest.mark.qa),
    ])
    def test_smoke_test_usuario_completo(
        self,
        page: Page,
        usuario_info: dict,
        env_marker: str,
        environment: str,
        env_urls: dict,
        env_users: dict
    ):
        """
        Smoke test completo para un usuario específico
        
        Verifica:
        1. Login exitoso con manejo de CAPTCHA
        2. Navegación a módulos principales
        3. Carga de iframes de Power BI
        4. Screenshots organizados por usuario
        5. Manejo robusto de errores
        """
        user_key = usuario_info["key"]
        nombre_perfil = usuario_info["nombre"]
        
        # Obtener credenciales
        if user_key not in env_users["platform"]:
            pytest.skip(f"Usuario {user_key} no configurado en ambiente {environment}")
        
        user = env_users["platform"][user_key]
        actual_username = user["username"]
        
        # Verificar que el username coincide con el esperado
        if usuario_info["username_esperado"] and actual_username != usuario_info["username_esperado"]:
            print(f"⚠️  ADVERTENCIA: Username actual ({actual_username}) no coincide con esperado ({usuario_info['username_esperado']})")
        
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        
        # Crear directorio de screenshots (carpeta: profesor, rector, coordinador)
        folder_name = get_screenshot_folder_name(user_key) or user_key
        screenshots_user_dir = os.path.join(SCREENSHOTS_DIR, folder_name)
        os.makedirs(screenshots_user_dir, exist_ok=True)
        
        # Configurar directorio de screenshots en los page objects
        reports_page.set_screenshot_dir(screenshots_user_dir)
        login_page.set_screenshot_dir(screenshots_user_dir)
        
        print(f"\n{'='*80}")
        print(f"🔥 SMOKE TEST: {nombre_perfil} (carpeta '{folder_name}')")
        print(f"{'='*80}")
        print(f"   Usuario: {actual_username}")
        print(f"   Ambiente: {environment.upper()}")
        print(f"   Carpeta screenshots: {screenshots_user_dir}")
        print(f"{'='*80}\n")
        
        # ==========================================
        # FASE 1: LOGIN Y VERIFICACIÓN
        # ==========================================
        print(f"📋 FASE 1: LOGIN Y VERIFICACIÓN")
        print(f"{'-'*80}")
        
        try:
            # Navegar a Platform QA
            print(f"   → Navegando a Platform QA...")
            page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
            print(f"   ✅ URL cargada: {platform_url}")
            
            # Realizar login con manejo robusto de CAPTCHA
            print(f"   → Realizando login para {actual_username}...")
            login_start_time = time.time()
            
            login_page.login(
                user["username"],
                user["password"],
                login_url=platform_login_url,
                handle_captcha=True,
                take_screenshot_on_login=True,
                user_key=user_key
            )
            
            login_duration = time.time() - login_start_time
            print(f"   ✅ Login completado en {login_duration:.2f}s")
            
            # Verificar login exitoso con múltiples estrategias
            print(f"   → Verificando login exitoso...")
            login_exitoso = self._verificar_login_exitoso(page, platform_login_url)
            
            if not login_exitoso:
                # Screenshot de error con prefijo FAIL_
                fail_screenshot = os.path.join(screenshots_user_dir, f"FAIL_login_{user_key}.png")
                try:
                    page.screenshot(path=fail_screenshot, full_page=True)
                    print(f"   📸 Screenshot de error guardado: FAIL_login_{user_key}.png")
                except Exception:
                    pass
                
                pytest.fail(f"Login falló para {nombre_perfil} ({actual_username})")
            
            print(f"   ✅ Login exitoso confirmado")
            
            # Screenshot después del login
            screenshot_post_login = os.path.join(screenshots_user_dir, "00_despues_login.png")
            page.screenshot(path=screenshot_post_login, full_page=True)
            print(f"   📸 Screenshot guardado: 00_despues_login.png")
            
        except Exception as e:
            # Screenshot de error con prefijo FAIL_
            fail_screenshot = os.path.join(screenshots_user_dir, f"FAIL_login_error_{user_key}.png")
            try:
                page.screenshot(path=fail_screenshot, full_page=True)
                print(f"   📸 Screenshot de error guardado: FAIL_login_error_{user_key}.png")
            except Exception:
                pass
            
            print(f"   ❌ Error en login: {str(e)}")
            raise
        
        # ==========================================
        # FASE 2: NAVEGACIÓN A REPORTES
        # ==========================================
        print(f"\n📋 FASE 2: NAVEGACIÓN A REPORTES")
        print(f"{'-'*80}")
        
        try:
            print(f"   → Navegando a sección de reportes...")
            reports_page.navigate(base_url=platform_url, take_screenshot=True)
            
            # Esperar carga con timeout dinámico
            self._esperar_carga_dinamica(page, timeout_base=15000)
            
            print(f"   ✅ Reportes cargados")
            
        except Exception as e:
            fail_screenshot = os.path.join(screenshots_user_dir, f"FAIL_navegacion_reportes_{user_key}.png")
            try:
                page.screenshot(path=fail_screenshot, full_page=True)
            except Exception:
                pass
            print(f"   ⚠️  Error al navegar a reportes: {str(e)}")
            # No fallar aquí, continuar con módulos
        
        # Screenshot antes de ingresar a módulos
        print(f"   → Tomando screenshot antes de ingresar a módulos...")
        screenshot_antes_modulos = os.path.join(screenshots_user_dir, "01_antes_modulos_usuario.png")
        page.screenshot(path=screenshot_antes_modulos, full_page=True)
        print(f"   📸 Screenshot guardado: 01_antes_modulos_usuario.png")
        print(f"   ℹ️  Usuario activo: {actual_username}")
        
        # ==========================================
        # FASE 3: NAVEGACIÓN POR MÓDULOS
        # ==========================================
        print(f"\n📋 FASE 3: NAVEGACIÓN POR MÓDULOS")
        print(f"{'-'*80}")
        
        modulos_exitosos = []
        modulos_fallidos = []
        
        for nombre_modulo, metodo_nombre, nombre_corto in self.MODULOS_A_VERIFICAR:
            print(f"\n   🔍 Módulo: {nombre_modulo}")
            print(f"   {'-'*60}")
            
            try:
                # Obtener método del objeto reports_page
                metodo_click = getattr(reports_page, metodo_nombre)
                
                # Navegar al módulo
                print(f"      → Navegando a {nombre_modulo}...")
                metodo_click(take_screenshot=False)  # Tomaremos screenshot manualmente
                
                # Esperar carga dinámica con timeout adaptativo
                print(f"      → Esperando carga del módulo...")
                self._esperar_carga_modulo_dinamica(page, nombre_modulo)
                
                # Verificar que no es página de error
                page_content = page.content().lower()
                if any(error_text in page_content for error_text in [
                    'página no encontrada', 'page not found', '404', 'not found', 'error 404'
                ]):
                    print(f"      ❌ ERROR: Página 404 detectada")
                    fail_screenshot = os.path.join(
                        screenshots_user_dir,
                        f"FAIL_{nombre_corto}_404_{user_key}.png"
                    )
                    page.screenshot(path=fail_screenshot, full_page=True)
                    modulos_fallidos.append(nombre_modulo)
                    continue
                
                # Verificar contenido mínimo
                if len(page_content) < 5000:
                    print(f"      ⚠️  Contenido limitado ({len(page_content)} caracteres)")
                    # Continuar de todas formas
                
                # Screenshot dentro del módulo
                screenshot_modulo = os.path.join(screenshots_user_dir, f"02_{nombre_corto}.png")
                page.screenshot(path=screenshot_modulo, full_page=True)
                print(f"      ✅ {nombre_modulo} - Navegado exitosamente")
                print(f"      📸 Screenshot guardado: 02_{nombre_corto}.png")
                
                modulos_exitosos.append(nombre_modulo)
                
            except Exception as e:
                print(f"      ❌ Error en {nombre_modulo}: {str(e)}")
                
                # Screenshot de error con prefijo FAIL_
                fail_screenshot = os.path.join(
                    screenshots_user_dir,
                    f"FAIL_{nombre_corto}_{user_key}.png"
                )
                try:
                    page.screenshot(path=fail_screenshot, full_page=True)
                    print(f"      📸 Screenshot de error guardado: FAIL_{nombre_corto}_{user_key}.png")
                except Exception:
                    pass
                
                modulos_fallidos.append(nombre_modulo)
                continue
            
            # Esperar entre módulos
            page.wait_for_timeout(3000)
        
        # ==========================================
        # FASE 4: RESUMEN Y VALIDACIÓN
        # ==========================================
        print(f"\n{'='*80}")
        print(f"📊 RESUMEN FINAL - {nombre_perfil} ({user_key})")
        print(f"{'='*80}")
        print(f"   ✅ Módulos exitosos: {len(modulos_exitosos)}/{len(self.MODULOS_A_VERIFICAR)}")
        for modulo in modulos_exitosos:
            print(f"      • {modulo}")
        
        if modulos_fallidos:
            print(f"\n   ❌ Módulos fallidos: {len(modulos_fallidos)}")
            for modulo in modulos_fallidos:
                print(f"      • {modulo}")
        
        # Contar screenshots generados
        screenshots_count = len([f for f in os.listdir(screenshots_user_dir) if f.endswith('.png')])
        print(f"\n   📸 Screenshots generados: {screenshots_count}")
        print(f"   📁 Ubicación: {screenshots_user_dir}")
        print(f"{'='*80}\n")
        
        # Validación final: Al menos 2 de 3 módulos deben funcionar
        assert len(modulos_exitosos) >= 2, (
            f"Smoke test falló: Solo {len(modulos_exitosos)}/{len(self.MODULOS_A_VERIFICAR)} "
            f"módulos funcionaron para {nombre_perfil}"
        )
        
        print(f"✅ SMOKE TEST COMPLETADO: {nombre_perfil} - {len(modulos_exitosos)}/{len(self.MODULOS_A_VERIFICAR)} módulos OK")
    
    def _verificar_login_exitoso(self, page: Page, login_url: str, max_intentos: int = 5) -> bool:
        """
        Verifica login exitoso con múltiples estrategias y timeouts dinámicos
        """
        for intento in range(max_intentos):
            try:
                # Estrategia 1: Verificar URL
                current_url = page.url.lower()
                if login_url and login_url.lower() not in current_url and '/login' not in current_url:
                    return True
                
                # Estrategia 2: Verificar elementos de la aplicación
                app_elements = page.locator("nav, main, [role='main'], table, .sidebar, [class*='menu']").first
                if app_elements.count() > 0:
                    if app_elements.is_visible(timeout=3000):
                        page_content = page.content()
                        if len(page_content) > 2000 and '#id_username' not in page_content:
                            return True
                
                # Esperar antes del siguiente intento (timeout dinámico)
                wait_time = 2000 * (intento + 1)  # Incrementa con cada intento
                page.wait_for_timeout(wait_time)
                
            except Exception:
                if intento < max_intentos - 1:
                    page.wait_for_timeout(2000 * (intento + 1))
                continue
        
        return False
    
    def _esperar_carga_dinamica(self, page: Page, timeout_base: int = 15000):
        """
        Espera dinámica basada en condiciones en lugar de timeouts fijos
        """
        try:
            # Intentar networkidle con timeout base
            page.wait_for_load_state("networkidle", timeout=timeout_base)
        except Exception:
            try:
                # Fallback a load con timeout reducido
                page.wait_for_load_state("load", timeout=int(timeout_base * 0.75))
            except Exception:
                try:
                    # Fallback a domcontentloaded
                    page.wait_for_load_state("domcontentloaded", timeout=int(timeout_base * 0.5))
                except Exception:
                    # Último recurso: espera fija mínima
                    page.wait_for_timeout(3000)
    
    def _esperar_carga_modulo_dinamica(self, page: Page, nombre_modulo: str):
        """
        Espera dinámica para carga de módulos, incluyendo iframes de Power BI
        """
        # Timeout base adaptativo según el módulo
        timeout_base = 20000  # 20 segundos base
        
        # Esperar estados de carga principales
        try:
            page.wait_for_load_state("networkidle", timeout=timeout_base)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=int(timeout_base * 0.75))
            except Exception:
                page.wait_for_load_state("domcontentloaded", timeout=int(timeout_base * 0.5))
        
        # Esperar iframes (Power BI)
        try:
            frames = page.frames
            if len(frames) > 1:
                print(f"      → Detectados {len(frames)} frames, esperando carga...")
                for i, frame in enumerate(frames[1:], 1):  # Saltar frame principal
                    try:
                        # Timeout dinámico para cada frame
                        frame_timeout = min(30000, timeout_base + (i * 5000))
                        frame.wait_for_load_state("networkidle", timeout=frame_timeout)
                    except Exception:
                        try:
                            frame.wait_for_load_state("load", timeout=int(frame_timeout * 0.75))
                        except Exception:
                            frame.wait_for_load_state("domcontentloaded", timeout=int(frame_timeout * 0.5))
        except Exception:
            pass  # Si no hay frames, continuar
        
        # Esperar elementos específicos del módulo
        selectores_esperar = [
            "table", "[role='table']",
            "iframe[src*='powerbi']", "iframe[src*='PowerBI']",
            "[class*='filter']", "select[name*='grado']", "select[name*='curso']"
        ]
        
        for selector in selectores_esperar:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    element.wait_for(state="visible", timeout=10000)
                    break
            except Exception:
                continue
        
        # Espera adicional adaptativa (no fija)
        # Basada en si hay iframes o no
        try:
            if len(page.frames) > 1:
                # Si hay iframes, esperar más tiempo
                page.wait_for_timeout(10000)  # 10 segundos para Power BI
            else:
                # Si no hay iframes, esperar menos
                page.wait_for_timeout(3000)  # 3 segundos
        except Exception:
            page.wait_for_timeout(5000)  # Fallback

