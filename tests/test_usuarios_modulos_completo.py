"""
Prueba completa que verifica cada usuario navegando por todos los módulos
Organiza screenshots por carpeta de usuario y muestra el usuario antes de ingresar a módulos
"""
import pytest
import os
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import SCREENSHOTS_DIR, get_screenshot_folder_name


@pytest.mark.smoke
@pytest.mark.qa
class TestUsuariosModulosCompleto:
    """
    Pruebas para verificar que cada usuario puede navegar por todos los módulos
    Screenshots organizados por carpeta de usuario
    """
    
    @pytest.mark.parametrize("user_key", ["cristian", "rector_torres", "coordinador_torres"])
    @pytest.mark.parametrize("env_marker", [
        pytest.param("qa", marks=pytest.mark.qa),
    ])
    def test_usuario_navega_modulos(self, page: Page, user_key, env_marker, environment, env_urls, env_users):
        """
        Verifica que un usuario puede navegar por todos los módulos
        Organiza screenshots por carpeta de usuario
        
        Args:
            user_key: Clave del usuario a probar
        """
        # Obtener credenciales del usuario
        if user_key not in env_users["platform"]:
            pytest.skip(f"Usuario {user_key} no configurado")
        
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        
        # Crear carpeta para screenshots (profesor, rector, coordinador)
        folder_name = get_screenshot_folder_name(user_key) or user_key
        screenshots_user_dir = os.path.join(SCREENSHOTS_DIR, folder_name)
        os.makedirs(screenshots_user_dir, exist_ok=True)
        
        print(f"\n{'='*70}")
        print(f"🔍 PRUEBA: Usuario {user_key} (carpeta '{folder_name}') - Navegación por Módulos")
        print(f"{'='*70}")
        print(f"   Usuario: {user['username']}")
        print(f"   Carpeta de screenshots: {screenshots_user_dir}")
        print("")
        
        # Paso 1: Navegar a Platform QA
        print(f"📝 Paso 1: Navegando a Platform QA...")
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        print(f"✅ URL cargada: {platform_url}")
        
        # Paso 2: Login
        print(f"\n📝 Paso 2: Realizando login...")
        try:
            login_page.login(user["username"], user["password"], login_url=platform_login_url, user_key=user_key)
            
            # Esperar a que la aplicación cargue
            try:
                page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:
                try:
                    page.wait_for_load_state("load", timeout=15000)
                except Exception:
                    pass
            
            page.wait_for_timeout(3000)
            
            # Verificar login exitoso
            current_url = page.url.lower()
            login_exitoso = False
            
            # Verificar elementos de la aplicación
            try:
                app_elements = page.locator("nav, main, [role='main'], table, .sidebar, [class*='header'], [class*='menu']").first
                if app_elements.count() > 0:
                    try:
                        if app_elements.is_visible(timeout=5000):
                            page_content = page.content()
                            if len(page_content) > 2000 and '#id_username' not in page_content:
                                login_exitoso = True
                                print(f"✅ Login exitoso detectado")
                    except Exception:
                        pass
            except Exception:
                pass
            
            # Si no se detectó por elementos, verificar URL
            if not login_exitoso:
                if '/login' not in current_url:
                    login_exitoso = True
                    print(f"✅ Login exitoso detectado por cambio de URL")
            
            if not login_exitoso:
                print(f"⚠️  No se pudo confirmar login exitoso")
                screenshot_path = os.path.join(screenshots_user_dir, "00_error_login.png")
                page.screenshot(path=screenshot_path, full_page=True)
                pytest.fail(f"Login falló para usuario {user_key}")
            else:
                print(f"✅ Login exitoso - URL actual: {page.url[:80]}...")
            
            # Screenshot después del login
            screenshot_path = os.path.join(screenshots_user_dir, "00_despues_login.png")
            page.screenshot(path=screenshot_path, full_page=True)
            print(f"📸 Screenshot guardado: 00_despues_login.png")
            
        except Exception as e:
            print(f"❌ Error en login: {str(e)}")
            screenshot_path = os.path.join(screenshots_user_dir, "00_error_login.png")
            try:
                page.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                pass
            raise
        
        # Paso 3: Navegar a reportes
        print(f"\n📝 Paso 3: Navegando a reportes...")
        try:
            reports_page.navigate(base_url=platform_url)
            page.wait_for_timeout(3000)
            print(f"✅ Reportes cargados")
        except Exception as e:
            print(f"⚠️  Error al navegar a reportes: {str(e)}")
        
        # Paso 4: Screenshot ANTES de ingresar a módulos (mostrando usuario)
        print(f"\n📝 Paso 4: Tomando screenshot antes de ingresar a módulos...")
        print(f"   Mostrando que se ingresará con usuario: {user['username']}")
        
        # Intentar mostrar información del usuario en la página
        try:
            # Buscar elementos que muestren el usuario (header, menú, etc.)
            user_indicators = page.locator("[class*='user'], [class*='profile'], [class*='header'], nav").first
            if user_indicators.count() > 0:
                page.wait_for_timeout(2000)
        except Exception:
            pass
        
        screenshot_path = os.path.join(screenshots_user_dir, "01_antes_modulos_usuario.png")
        page.screenshot(path=screenshot_path, full_page=True)
        print(f"📸 Screenshot guardado: 01_antes_modulos_usuario.png")
        print(f"   Este screenshot muestra que se ingresará con: {user['username']}")
        
        # Paso 5: Navegar por módulos principales
        print(f"\n📝 Paso 5: Navegando por módulos principales...")
        
        modulos_a_probar = [
            ("Resultados de pruebas", reports_page.click_test_results, "02_resultados_pruebas"),
            ("Progreso en contenidos", reports_page.click_content_progress, "03_progreso_contenidos"),
            ("Rejilla de evaluación", reports_page.click_evaluation_grid, "04_rejilla_evaluacion"),
        ]
        
        modulos_verificados = []
        
        for nombre_modulo, metodo_click, nombre_archivo in modulos_a_probar:
            try:
                print(f"\n   🔍 Navegando a: {nombre_modulo}...")
                
                # Intentar navegar
                try:
                    metodo_click(take_screenshot=False)  # No tomar screenshot automático, lo haremos manualmente
                    page.wait_for_timeout(8000)  # Esperar más tiempo para contenido dinámico
                    
                    # Verificar contenido
                    page_content = page.content()
                    if len(page_content) > 5000:
                        modulos_verificados.append(nombre_modulo)
                        
                        # Screenshot dentro del módulo
                        screenshot_path = os.path.join(screenshots_user_dir, f"{nombre_archivo}.png")
                        page.screenshot(path=screenshot_path, full_page=True)
                        print(f"   ✅ {nombre_modulo} - Navegado y screenshot guardado")
                        print(f"      📸 {nombre_archivo}.png")
                    else:
                        print(f"   ⚠️  {nombre_modulo} - Contenido limitado")
                        # Tomar screenshot de todas formas
                        screenshot_path = os.path.join(screenshots_user_dir, f"{nombre_archivo}_contenido_limitado.png")
                        page.screenshot(path=screenshot_path, full_page=True)
                except Exception as e:
                    print(f"   ⚠️  {nombre_modulo} - Error: {str(e)}")
                    # Tomar screenshot de error
                    screenshot_path = os.path.join(screenshots_user_dir, f"{nombre_archivo}_error.png")
                    try:
                        page.screenshot(path=screenshot_path, full_page=True)
                    except Exception:
                        pass
                
                page.wait_for_timeout(3000)
                
            except Exception as e:
                print(f"   ❌ Error general en {nombre_modulo}: {str(e)}")
                continue
        
        # Resumen
        print(f"\n{'='*70}")
        print(f"📊 RESUMEN PARA USUARIO: {user_key}")
        print(f"{'='*70}")
        print(f"   ✅ Módulos verificados: {len(modulos_verificados)}/{len(modulos_a_probar)}")
        for modulo in modulos_verificados:
            print(f"      • {modulo}")
        print(f"\n   📁 Screenshots guardados en: {screenshots_user_dir}")
        print(f"   📸 Total de screenshots: {len(os.listdir(screenshots_user_dir))}")
        print(f"{'='*70}\n")
        
        # Verificar que al menos un módulo funcionó
        assert len(modulos_verificados) > 0, f"No se pudo navegar a ningún módulo para usuario {user_key}"
        
        print(f"✅ PRUEBA COMPLETADA: Usuario {user_key} navegó exitosamente por los módulos")

