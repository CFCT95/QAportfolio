"""
Ticket IMPR-1057: Pruebas automatizadas docente - Ingreso, Reporte Académico y Reporte de Rejillas.
Alcance: únicamente "Reporte Académico" (PowerBI) y "Reporte de Rejillas de Evaluación".
Evidencias: evidencias/IMPR-1057/profesor/[ciclo]/[modulo].png
En modo Headless se requiere sesión previa: ejecutar scripts/setup_session.py primero.
"""
import os
import pytest
from playwright.sync_api import Page

from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import IMPR_1057_EVIDENCE_BASE, AUTH_STATE_PATH, HEADLESS
from utils.calendar_helper import (
    get_available_calendars,
    get_calendars_sorted_most_recent_first,
    validate_no_combined_cycles,
    select_calendar,
    sanitize_calendar_name,
)

USER_KEY_PROFESOR = "cristian_torres"

# Módulos IMPR-1057: solo estos dos
MODULO_REPORTE_ACADEMICO = "Reporte Académico"
MODULO_REPORTE_REJILLAS = "Reporte de Rejillas de Evaluación"

# URLs específicas (no adivinación)
URL_PATH_POWERBI = "/powerbi"
URL_PATH_REJILLAS = "/reportRejillaEvaluacion"


@pytest.fixture(scope="function", autouse=True)
def cleanup_evidencias_impr1057(request):
    """Limpia la carpeta de evidencias IMPR-1057 del profesor antes del test."""
    import shutil
    profesor_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor")
    if os.path.isdir(profesor_dir):
        try:
            shutil.rmtree(profesor_dir)
        except Exception:
            pass
    yield


@pytest.mark.impr_1057
@pytest.mark.qa
@pytest.mark.smoke
def test_impr1057_docente_ingreso_reportes(
    page: Page,
    request,
    environment,
    env_urls,
    env_users,
):
    """
    IMPR-1057: Login estable como docente, validación del selector de ciclos,
    selección del año lectivo más reciente (sin A+B combinados), visita a
    Reporte Académico y Reporte de Rejillas, evidencias en evidencias/IMPR-1057/profesor/[ciclo]/.
    En Headless se exige auth.json; si no existe, fallar sin intentar login.
    """
    # Forzado de bypass: Headless sin sesión → error inmediato (no intentar login con reCAPTCHA)
    if HEADLESS:
        auth_abs = os.path.abspath(AUTH_STATE_PATH or "")
        if not os.path.isfile(auth_abs):
            pytest.fail(
                "Error: Ejecución Headless requiere sesión activa. Corra scripts/setup_session.py primero."
            )

    user_key = USER_KEY_PROFESOR
    users_platform = env_users["platform"]
    if user_key not in users_platform:
        user_key = "cristian"
    user = users_platform[user_key]

    login_page = LoginPage(page)
    reports_page = ReportsPage(page)

    platform_url = env_urls["platform_url"]
    platform_login_url = env_urls["platform_login_url"]

    # Una sola base de evidencias IMPR-1057: profesor/sistema (login, fallos) y profesor/[ciclo] (reportes)
    for obj in (login_page, reports_page):
        obj.set_evidence_base_override(IMPR_1057_EVIDENCE_BASE)
        obj.set_screenshot_context("profesor", "sistema")

    from config.settings import REPORTS_PATH
    reports_url = f"{platform_url.rstrip('/')}{REPORTS_PATH}"
    expected_session_text = user.get("username", "").split(".")[0] or "cristian"

    # --- Paso 1: Bypass primero — ir directo a reportes; si hay sesión no se carga la página de login ---
    page.goto(reports_url, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=12000)
    except Exception:
        page.wait_for_load_state("load", timeout=10000)
    if "/login" in (page.url or ""):
        page.goto(platform_url, wait_until="domcontentloaded", timeout=30000)
        login_page.login(
            user["username"],
            user["password"],
            login_url=platform_login_url,
            user_key=user_key,
            dashboard_url=reports_url,
            expected_session_text=expected_session_text,
        )
    else:
        # Bypass exitoso: ya estamos en reportes, no ejecutar flujo de login (evita reCAPTCHA)
        try:
            login_page.take_screenshot("dashboard_bypass_ok")
        except Exception:
            pass
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        try:
            page.wait_for_load_state("load", timeout=10000)
        except Exception:
            pass
    print("[PASO 1] Login exitoso.")

    # --- Paso 2: Asegurar que estamos en reportes ---
    if REPORTS_PATH not in (page.url or ""):
        page.goto(reports_url, wait_until="domcontentloaded", timeout=20000)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass

    # Validación crítica: el selector de ciclos debe aparecer
    calendarios = get_available_calendars(page, timeout=12000)
    if not calendarios:
        # Intentar por dropdown custom (clic directo, sin JS pesado)
        try:
            trigger = page.locator("[role='combobox'], button:has-text('Calendario'), [class*='select']:has-text('Calendario')").first
            if trigger.is_visible(timeout=5000):
                trigger.click()
                page.wait_for_timeout(600)
        except Exception:
            pass
        calendarios = get_available_calendars(page, timeout=10000)

    assert calendarios, "El selector de ciclos/años lectivos debe estar visible y con opciones."

    # Validación: no ciclos A y B combinados de forma inconsistente
    assert validate_no_combined_cycles(calendarios), (
        "El selector no debe presentar ciclos A y B combinados de forma inconsistente."
    )

    # Recorrer todos los años lectivos (orden: más reciente primero)
    calendarios_ordenados = get_calendars_sorted_most_recent_first(calendarios)
    assert calendarios_ordenados, "Debe existir al menos un ciclo disponible."

    evidence_paths = []
    missing = []

    for idx, cal in enumerate(calendarios_ordenados):
        label_ciclo = cal.get("label", "")
        ciclo_sanitized = cal.get("sanitized") or sanitize_calendar_name(label_ciclo) or f"ciclo_{idx}"
        print("[PASO 2] Ciclo {}/{}: {}.".format(idx + 1, len(calendarios_ordenados), label_ciclo))

        # Selección por interacción directa con el dropdown
        success = select_calendar(page, label_ciclo, timeout=15000)
        if not success:
            try:
                trigger = page.locator("[role='combobox'], button:has-text('Calendario')").first
                if trigger.is_visible(timeout=3000):
                    trigger.click()
                    page.wait_for_timeout(500)
                opt = page.get_by_role("option").filter(has_text=label_ciclo).first
                if opt.is_visible(timeout=5000):
                    opt.click()
                    success = True
            except Exception:
                pass
        assert success, f"No se pudo seleccionar el ciclo '{label_ciclo}'."

        try:
            page.wait_for_load_state("networkidle", timeout=12000)
        except Exception:
            page.wait_for_timeout(3000)

        # Contexto de evidencias por ciclo: profesor/[ciclo_sanitized]/
        reports_page.set_screenshot_context("profesor", ciclo_sanitized)
        ciclo_dir = os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", ciclo_sanitized)
        os.makedirs(ciclo_dir, exist_ok=True)

        # --- Reporte Académico (PowerBI) para este ciclo ---
        try:
            reports_page.navigate_to_reporte_academico_impr1057(
                platform_url,
                take_screenshot=True,
                screenshot_name="reporte_academico_EXITO",
            )
        except Exception:
            url_powerbi = f"{platform_url.rstrip('/')}{URL_PATH_POWERBI}"
            page.goto(url_powerbi, wait_until="domcontentloaded", timeout=20000)
            page.locator("iframe[src*='powerbi'], iframe[src*='PowerBI'], iframe").first.wait_for(state="visible", timeout=45000)
            page.wait_for_timeout(2000)
            reports_page.take_screenshot("reporte_academico_EXITO")
        path_academico = os.path.join(ciclo_dir, "reporte_academico_EXITO.png")
        evidence_paths.append(path_academico)
        if not os.path.isfile(path_academico):
            missing.append(path_academico)
        print("[PASO 3] {} - {} cargado.".format(ciclo_sanitized, MODULO_REPORTE_ACADEMICO))

        # --- Reporte de Rejillas de Evaluación para este ciclo ---
        try:
            reports_page.navigate_to_reporte_rejillas_impr1057(
                platform_url,
                take_screenshot=True,
                screenshot_name="reporte_rejillas_EXITO",
            )
        except Exception:
            url_rejillas = f"{platform_url.rstrip('/')}{URL_PATH_REJILLAS}"
            page.goto(url_rejillas, wait_until="domcontentloaded", timeout=20000)
            page.locator("table, [role='table'], [class*='table']").first.wait_for(state="visible", timeout=15000)
            page.wait_for_timeout(2000)
            reports_page.take_screenshot("reporte_rejillas_EXITO")
        path_rejillas = os.path.join(ciclo_dir, "reporte_rejillas_EXITO.png")
        evidence_paths.append(path_rejillas)
        if not os.path.isfile(path_rejillas):
            missing.append(path_rejillas)
        print("[PASO 4] {} - {} cargado.".format(ciclo_sanitized, MODULO_REPORTE_REJILLAS))

    if missing:
        raise AssertionError(
            "Error: Reporte generado pero evidencia no guardada: {}".format(", ".join(missing))
        )
    # Exponer todas las rutas para embed en reporte HTML (conftest)
    request.node._impr1057_evidence_paths = evidence_paths
