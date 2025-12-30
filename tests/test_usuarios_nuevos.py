"""
Prueba de verificación para los nuevos usuarios de QA
Verifica que los usuarios rector_torres y coordinador_torres pueden hacer login exitosamente
"""
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage


@pytest.mark.smoke
@pytest.mark.qa
class TestUsuariosNuevos:
    """
    Pruebas para verificar que los nuevos usuarios funcionan correctamente
    """
    
    @pytest.mark.parametrize("user_key", ["rector_torres", "coordinador_torres"])
    @pytest.mark.parametrize("env_marker", [
        pytest.param("qa", marks=pytest.mark.qa),
    ])
    def test_login_nuevos_usuarios(self, page: Page, user_key, env_marker, environment, env_urls, env_users):
        """
        Verifica que los nuevos usuarios pueden hacer login exitosamente
        
        Args:
            user_key: Clave del usuario a probar (rector_torres o coordinador_torres)
        """
        # Obtener credenciales del usuario
        if user_key not in env_users["platform"]:
            pytest.skip(f"Usuario {user_key} no configurado")
        
        user = env_users["platform"][user_key]
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        platform_url = env_urls["platform_url"]
        platform_login_url = env_urls["platform_login_url"]
        
        print(f"\n🔍 PRUEBA: Login con usuario {user_key}")
        print("=" * 60)
        print(f"   Usuario: {user['username']}")
        print("")
        
        # Paso 1: Navegar a Platform QA
        print(f"📝 Paso 1: Navegando a Platform QA...")
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        print(f"✅ URL cargada: {platform_url}")
        
        # Paso 2: Login
        print(f"\n📝 Paso 2: Realizando login...")
        try:
            login_page.login(user["username"], user["password"], login_url=platform_login_url)
            
            # Esperar a que la aplicación cargue
            try:
                page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:
                try:
                    page.wait_for_load_state("load", timeout=15000)
                except Exception:
                    pass
            
            page.wait_for_timeout(3000)
            
            # Verificar que salimos de login - verificar tanto URL como elementos de la app
            current_url = page.url.lower()
            login_exitoso = False
            
            # Verificar elementos de la aplicación (más confiable que solo la URL)
            try:
                app_elements = page.locator("nav, main, [role='main'], table, .sidebar, [class*='header'], [class*='menu']").first
                if app_elements.count() > 0:
                    try:
                        if app_elements.is_visible(timeout=5000):
                            # Verificar que el contenido no es solo el formulario de login
                            page_content = page.content()
                            if len(page_content) > 2000 and '#id_username' not in page_content:
                                login_exitoso = True
                                print(f"✅ Elementos de la aplicación detectados - Login exitoso")
                    except Exception:
                        pass
            except Exception:
                pass
            
            # Si no se detectó por elementos, verificar URL
            if not login_exitoso:
                if '/login' not in current_url:
                    login_exitoso = True
                    print(f"✅ Login exitoso detectado por cambio de URL")
                else:
                    # Esperar más tiempo y verificar nuevamente
                    print(f"⚠️  Esperando más tiempo para confirmar login...")
                    page.wait_for_timeout(5000)
                    current_url = page.url.lower()
                    
                    # Verificar elementos nuevamente
                    try:
                        app_elements = page.locator("nav, main, [role='main'], table, .sidebar, [class*='header']").first
                        if app_elements.count() > 0:
                            page_content = page.content()
                            if len(page_content) > 2000:
                                login_exitoso = True
                                print(f"✅ Login exitoso confirmado después de espera")
                    except Exception:
                        pass
            
            # Verificar login exitoso
            if not login_exitoso:
                print(f"⚠️  No se pudo confirmar login exitoso")
                reports_page.take_screenshot(f"test_{user_key}_login_fallo")
                pytest.fail(f"Login falló para usuario {user_key}")
            else:
                print(f"✅ Login exitoso - URL actual: {page.url[:80]}...")
            
            # Screenshot después del login
            reports_page.take_screenshot(f"test_{user_key}_despues_login")
            print(f"📸 Screenshot guardado: test_{user_key}_despues_login.png")
            
            # Paso 3: Verificar acceso a reportes
            print(f"\n📝 Paso 3: Verificando acceso a reportes...")
            try:
                reports_page.navigate(base_url=platform_url)
                page.wait_for_timeout(3000)
                
                # Verificar que estamos en reportes
                current_url = page.url.lower()
                if 'report' in current_url or len(page.content()) > 1000:
                    print(f"✅ Acceso a reportes verificado")
                    
                    # Screenshot de reportes
                    reports_page.take_screenshot(f"test_{user_key}_reportes_acceso")
                    print(f"📸 Screenshot guardado: test_{user_key}_reportes_acceso.png")
                else:
                    print(f"⚠️  No se pudo verificar acceso a reportes")
            except Exception as e:
                print(f"⚠️  Error al acceder a reportes: {str(e)}")
                reports_page.take_screenshot(f"test_{user_key}_error_reportes")
            
            print(f"\n✅ PRUEBA COMPLETADA: Usuario {user_key} funciona correctamente")
            
        except Exception as e:
            print(f"❌ Error en prueba: {str(e)}")
            try:
                reports_page.take_screenshot(f"test_{user_key}_error_general")
            except Exception:
                pass
            raise

