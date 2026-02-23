"""
Navegación del menú lateral para usuario Profesor (Cristian Torres) y captura de reportes.
Recorre cada módulo del menú (Resultados de pruebas → Quizzes), espera carga del contenido
principal y guarda evidencias en SCREENSHOTS_DIR / cristian_torres / modulos_profesor /.
"""
import pytest
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from pages.menu_page import MenuPage
from config.settings import SCREENSHOTS_DIR, get_screenshot_folder_name


@pytest.mark.smoke
@pytest.mark.qa
def test_profesor_recorre_menu_reportes_con_evidencias(
    page: Page,
    request,
    environment,
    env_urls,
    env_users,
):
    """
    Inicia sesión como profesor (Cristian Torres), recorre todos los módulos del menú
    lateral y captura un screenshot por módulo con nombres descriptivos.
    """
    # Usuario profesor: cristian (profesor) o el configurado como profesor
    user_key = "cristian_torres"
    users_platform = env_users["platform"]
    if user_key not in users_platform:
        user_key = "cristian"
    user = users_platform[user_key]

    login_page = LoginPage(page)
    reports_page = ReportsPage(page)
    menu_page = MenuPage(page)

    platform_url = env_urls["platform_url"]
    platform_login_url = env_urls["platform_login_url"]

    folder_name = get_screenshot_folder_name(user_key) or user_key
    print(f"\n🎯 Test: Navegación menú para Profesor (carpeta '{folder_name}')")
    print(f"   📁 Evidencias: {SCREENSHOTS_DIR}/{folder_name}/modulos_profesor/")

    # Paso 1: Login en Platform
    print(f"\n📝 Paso 1: Login en Platform...")
    page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
    login_page.login(
        user["username"],
        user["password"],
        login_url=platform_login_url,
        user_key=user_key,
    )
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        try:
            page.wait_for_load_state("load", timeout=10000)
        except Exception:
            pass
    print("✅ Login exitoso")

    # Paso 2: Ir a reportes (página principal del menú)
    print(f"\n📝 Paso 2: Navegando a reportes principales...")
    reports_page.set_screenshot_context(user_key, "modulos_profesor")
    reports_page.navigate(base_url=platform_url, take_screenshot=True)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    print("✅ Reportes principales cargados")

    # Paso 3: Recorrer cada módulo del menú, esperar carga y tomar screenshot
    print(f"\n📝 Paso 3: Recorriendo módulos del menú y capturando evidencias...")
    menu_page.recorrer_modulos_y_capturar(user_key=user_key)

    print(f"\n✅ Prueba finalizada. Evidencias en {SCREENSHOTS_DIR}/{folder_name}/modulos_profesor/")


@pytest.fixture(scope="function", autouse=True)
def cleanup_evidencias_modulos_profesor(request):
    """
    Limpia la carpeta evidencias/.../modulos_profesor/ antes del test.
    Así, al ejecutar el test dos veces seguidas, la carpeta solo contendrá
    las capturas de la última ejecución (sin acumular archivos viejos).
    """
    import os
    import shutil
    from config.settings import SCREENSHOTS_DIR, get_screenshot_folder_name
    folders_to_clean = {get_screenshot_folder_name(k) for k in ("cristian_torres", "cristian")}
    for folder in folders_to_clean:
        if not folder:
            continue
        modulos_profesor_dir = os.path.join(SCREENSHOTS_DIR, folder, "modulos_profesor")
        if os.path.isdir(modulos_profesor_dir):
            try:
                shutil.rmtree(modulos_profesor_dir)
            except Exception:
                pass
    yield
