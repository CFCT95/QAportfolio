"""
Matriz completa de evidencias para perfil Alumno: por cada Calendario disponible, recorrer módulos de alumno.
Login como alumno (cristian_alumno), limpieza previa de la carpeta alumno,
y capturas en SCREENSHOTS_DIR / alumno / [calendario_sanitized] / [modulo].png
"""
import pytest
import os
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from pages.menu_page import MenuPage
from config.settings import SCREENSHOTS_DIR, get_screenshot_folder_name


USER_KEY_ALUMNO = "cristian_alumno"


@pytest.fixture(scope="function", autouse=True)
def cleanup_evidencias_modulos_alumno(request):
    """
    Borra la carpeta evidencias/.../screenshots/alumno/ antes del test,
    para que la matriz de capturas sea 100% nueva en cada ejecución.
    """
    import shutil
    from config.settings import SCREENSHOTS_DIR, get_screenshot_folder_name
    folder = get_screenshot_folder_name(USER_KEY_ALUMNO)
    if folder:
        user_dir = os.path.join(SCREENSHOTS_DIR, folder)
        if os.path.isdir(user_dir):
            try:
                shutil.rmtree(user_dir)
            except Exception:
                pass
    yield


@pytest.mark.smoke
@pytest.mark.qa
def test_matriz_alumno_calendarios_modulos(
    page: Page,
    request,
    environment,
    env_urls,
    env_users,
):
    """
    Matriz completa Alumno: login como cristian_alumno, luego por cada calendario disponible
    recorre los módulos de alumno (Mis Resultados, Contenido de Refuerzo, Microcontenidos, Lectores C)
    y captura evidencias en evidencias/[EJECUCION_NAME]/screenshots/alumno/[calendario]/[modulo].png
    """
    user_key = USER_KEY_ALUMNO
    users_platform = env_users["platform"]
    if user_key not in users_platform:
        pytest.skip(f"Usuario {user_key} no configurado en ambiente {environment}")

    user = users_platform[user_key]
    login_page = LoginPage(page)
    reports_page = ReportsPage(page)
    menu_page = MenuPage(page)

    platform_url = env_urls["platform_url"]
    platform_login_url = env_urls["platform_login_url"]

    folder_name = get_screenshot_folder_name(user_key) or user_key
    print(f"\n🎯 Test: Matriz Alumno - Calendarios × Módulos (user_key={user_key} → carpeta '{folder_name}')")
    print(f"   📁 Evidencias: {SCREENSHOTS_DIR}/{folder_name}/[calendario]/[modulo].png")

    # Paso 1: Login en Platform como alumno
    print(f"\n📝 Paso 1: Login en Platform (Alumno)...")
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
    print("✅ Login exitoso (Alumno)")

    # Paso 2: Ir a reportes (página donde está el dropdown de calendarios)
    print(f"\n📝 Paso 2: Navegando a reportes principales...")
    reports_page.set_screenshot_context(user_key, "sistema")
    reports_page.navigate(base_url=platform_url, take_screenshot=True)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    print("✅ Reportes principales cargados")

    # Paso 3: Matriz calendarios × módulos de alumno
    print(f"\n📝 Paso 3: Recorriendo matriz Alumno (cada calendario → módulos alumno)...")
    menu_page.recorrer_matriz_calendarios_modulos(
        user_key=user_key,
        modulos=MenuPage.MODULOS_ALUMNO,
    )

    print(f"\n✅ Matriz Alumno finalizada. Evidencias en {SCREENSHOTS_DIR}/{folder_name}/[calendario]/")
