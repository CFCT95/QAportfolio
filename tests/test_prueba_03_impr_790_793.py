"""
Prueba #3: Validación de Tickets IMPR-790 e IMPR-793
Enfocado en QA de Interfaz (Frontend) - Módulos de Platform
"""
import pytest
import os
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import (
    QA_USERS_PLATFORM,
    PLATFORM_LOGIN_URL_QA,
    SCREENSHOTS_DIR,
    FALLOS_DIR,
    EJECUCION_NAME,
    get_screenshot_folder_name,
)
from utils.calendar_helper import get_available_calendars, select_calendar, sanitize_calendar_name
from utils.module_detector import get_available_modules


@pytest.mark.qa
@pytest.mark.platform
class TestPrueba03IMPR790793:
    """
    Prueba #3: Validación de módulos de Platform
    Tickets: IMPR-790, IMPR-793
    """
    
    # Módulos a verificar (solo módulos principales de Platform)
    MODULOS_PRINCIPALES = [
        ("Resultados de pruebas", "click_test_results", "resultados_pruebas"),
        ("Progreso en contenidos", "click_content_progress", "progreso_contenidos"),
        ("Rejilla de evaluación", "click_evaluation_grid", "rejilla_evaluacion"),
    ]
    
    @pytest.mark.parametrize("user_key", ["cristian", "rector_torres", "coordinador_torres"])
    def test_plataforma_modulos_impr_790_793(self, page: Page, user_key: str):
        """
        Prueba #3: Validación de módulos de Platform
        - Login exitoso
        - Navegación por calendarios activos
        - Validación de módulos principales
        - Screenshots solo en puntos clave
        """
        # Obtener información del usuario
        usuario_info = QA_USERS_PLATFORM.get(user_key)
        if not usuario_info:
            pytest.skip(f"Usuario {user_key} no configurado")
        
        username = usuario_info["username"]
        password = usuario_info["password"]
        
        # Crear directorio para este usuario (carpeta: profesor, rector, coordinador)
        folder_name = get_screenshot_folder_name(user_key) or user_key
        screenshots_user_dir = os.path.join(SCREENSHOTS_DIR, folder_name)
        os.makedirs(screenshots_user_dir, exist_ok=True)
        
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
        
        # Configurar directorio de screenshots
        reports_page.set_screenshot_dir(screenshots_user_dir)
        login_page.set_screenshot_dir(screenshots_user_dir)
        
        try:
            # ============================================
            # 1. LOGIN Y ACCESO A PLATAFORMA
            # ============================================
            print(f"\n{'='*60}")
            print(f"👤 Usuario: {username} ({usuario_info['role']})")
            print(f"{'='*60}\n")
            
            # Login (sin screenshots de debug)
            print("🔐 Iniciando login...")
            login_page.login(
                username=username,
                password=password,
                login_url=PLATFORM_LOGIN_URL_QA,
                handle_captcha=True,
                take_screenshot_on_login=False,  # No screenshots de debug
                user_key=user_key
            )
            
            # Screenshot 1: Usuario con el que se va a ingresar (antes de módulos)
            print("📸 Capturando screenshot de usuario...")
            reports_page.set_screenshot_subdirs([])
            reports_page.take_screenshot(f"01_usuario_{folder_name}")
            
            # Navegar a reportes
            print("📊 Navegando a módulos de reportes...")
            reports_page.navigate(take_screenshot=False)
            
            # ============================================
            # 2. OBTENER CALENDARIOS ACTIVOS
            # ============================================
            print("\n📅 Obteniendo calendarios activos...")
            try:
                calendarios = get_available_calendars(page, timeout=15000)
                if not calendarios:
                    print("⚠️  No se encontraron calendarios, usando calendario por defecto")
                    calendarios = ["Calendario Actual"]
            except Exception as e:
                print(f"⚠️  Error al obtener calendarios: {str(e)}")
                calendarios = ["Calendario Actual"]
            
            print(f"✅ Calendarios encontrados: {len(calendarios)}")
            for cal in calendarios:
                print(f"   • {cal}")
            
            # ============================================
            # 3. ITERAR POR CALENDARIOS Y MÓDULOS
            # ============================================
            calendarios_procesados = 0
            modulos_procesados = 0
            
            for calendar_label in calendarios:
                print(f"\n{'─'*60}")
                print(f"📅 Calendario: {calendar_label}")
                print(f"{'─'*60}")
                
                try:
                    # Seleccionar calendario
                    calendar_sanitized = sanitize_calendar_name(calendar_label)
                    if not select_calendar(page, calendar_label):
                        print(f"⚠️  No se pudo seleccionar calendario: {calendar_label}")
                        continue
                    
                    # Esperar actualización
                    page.wait_for_timeout(3000)
                    
                    # Configurar subdirectorio para este calendario
                    reports_page.set_screenshot_subdirs([calendar_sanitized])
                    
                    # Crear carpeta del calendario
                    calendar_dir = os.path.join(screenshots_user_dir, calendar_sanitized)
                    os.makedirs(calendar_dir, exist_ok=True)
                    
                    calendarios_procesados += 1
                    
                    # Iterar por módulos principales
                    for nombre_modulo, metodo_nombre, nombre_corto in self.MODULOS_PRINCIPALES:
                        print(f"\n   🔍 Módulo: {nombre_modulo}")
                        
                        try:
                            # Navegar al módulo
                            metodo_click = getattr(reports_page, metodo_nombre)
                            metodo_click(take_screenshot=False)
                            
                            # Esperar carga del módulo
                            page.wait_for_load_state("networkidle", timeout=20000)
                            page.wait_for_timeout(2000)  # Espera adicional para Power BI
                            
                            # Verificar que no es página de error
                            page_content = page.content().lower()
                            if "page not found" in page_content or "página no encontrada" in page_content:
                                raise Exception(f"Página no encontrada para {nombre_modulo}")
                            
                            # Screenshot 2: Al ingresar con éxito a cada módulo
                            print(f"      ✅ Módulo cargado - Capturando screenshot...")
                            reports_page.take_screenshot(f"{nombre_corto}")
                            modulos_procesados += 1
                            
                        except Exception as e:
                            print(f"      ❌ Error en módulo {nombre_modulo}: {str(e)}")
                            
                            # Screenshot de error (solo si falla)
                            try:
                                fallos_cal_dir = os.path.join(FALLOS_DIR, folder_name, calendar_sanitized)
                                os.makedirs(fallos_cal_dir, exist_ok=True)
                                
                                error_filename = f"ERROR_{nombre_corto}.png"
                                error_path = os.path.join(fallos_cal_dir, error_filename)
                                page.screenshot(path=error_path, full_page=True)
                                print(f"      📸 Screenshot de error guardado: {error_path}")
                            except Exception:
                                pass
                            
                            # Continuar con siguiente módulo
                            continue
                
                except Exception as e:
                    print(f"❌ Error procesando calendario {calendar_label}: {str(e)}")
                    # Continuar con siguiente calendario
                    continue
            
            # ============================================
            # 4. RESUMEN
            # ============================================
            print(f"\n{'='*60}")
            print(f"✅ RESUMEN - Usuario: {folder_name}")
            print(f"{'='*60}")
            print(f"   📅 Calendarios procesados: {calendarios_procesados}")
            print(f"   📊 Módulos procesados: {modulos_procesados}")
            print(f"   📁 Evidencias: {screenshots_user_dir}")
            print(f"{'='*60}\n")
            
            # Validar que se procesó al menos un calendario y módulo
            assert calendarios_procesados > 0, "No se procesó ningún calendario"
            assert modulos_procesados > 0, "No se procesó ningún módulo"
        
        except Exception as e:
            # Screenshot de error crítico
            try:
                fallos_user_dir = os.path.join(FALLOS_DIR, folder_name)
                os.makedirs(fallos_user_dir, exist_ok=True)
                
                error_filename = f"ERROR_CRITICO_{folder_name}.png"
                error_path = os.path.join(fallos_user_dir, error_filename)
                page.screenshot(path=error_path, full_page=True)
                print(f"📸 Screenshot de error crítico guardado: {error_path}")
            except Exception:
                pass
            
            raise


