"""
Ticket IMPR-1057: Evidencias docente — solo los dos módulos iniciales.
- Reporte Académico (PowerBI)
- Reporte de Rejillas de Evaluación
Evidencias por ciclo: reporte_academico_EXITO.png, reporte_rejillas_EXITO.png en evidencias/IMPR-1057/profesor/[ciclo]/.
En modo Headless se requiere sesión previa: ejecutar scripts/setup_session.py o RUN_ME_FIRST.sh.
"""
import os
import pytest
from playwright.sync_api import Page

from pages.login_page import LoginPage
from pages.reports_page import ReportsPage
from config.settings import IMPR_1057_EVIDENCE_BASE, HEADLESS
from utils.calendar_helper import (
    get_available_calendars,
    get_calendars_sorted_most_recent_first,
    validate_no_combined_cycles,
    select_calendar,
    sanitize_calendar_name,
)

USER_KEY_PROFESOR = "cristian_torres"

# Solo los dos módulos iniciales del ticket IMPR-1057
MODULO_REPORTE_ACADEMICO = "Reporte Académico"
MODULO_REPORTE_REJILLAS = "Reporte de Rejillas de Evaluación"

# URLs específicas para los dos módulos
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
    page,
    context,
    request,
    environment,
    env_urls,
    env_users,
):
    """
    IMPR-1057: Login (o bypass si auth.json válido), selector de ciclos y dos módulos: Reporte Académico y Rejillas.
    Evidencias: evidencias/IMPR-1057/profesor/[ciclo]/reporte_academico_EXITO.png, reporte_rejillas_EXITO.png.
    Si auth.json no existe o está expirado, el test hace login automático con credenciales (env) y actualiza auth.json.
    """
    user_key = USER_KEY_PROFESOR
    users_platform = env_users["platform"]
    if user_key not in users_platform:
        user_key = "cristian"
    user = users_platform[user_key]
    platform_url = env_urls["platform_url"]
    platform_login_url = env_urls["platform_login_url"]
    from config.settings import REPORTS_PATH, REPORTS_PATH_QA
    reports_path = REPORTS_PATH_QA if (environment or "").lower() == "qa" else REPORTS_PATH
    reports_url = f"{platform_url.rstrip('/')}{reports_path}"
    expected_session_text = user.get("username", "").split(".")[0] or "cristian"

    # Verificar que el browser siga conectado antes de usar context (self-healing de infraestructura)
    _browser = getattr(request.node, "_playwright_browser", None)
    if _browser is not None and callable(getattr(_browser, "is_connected", None)) and not _browser.is_connected():
        pytest.fail(
            "Browser desconectado antes del test. Ejecute de nuevo: el fixture se relanzará en la siguiente ejecución."
        )

    # En HEADLESS crear una sola página desde context; luego intentar reports_url (bypass con auth.json).
    if HEADLESS:
        try:
            page = context.new_page()
        except BaseException as e:
            pytest.fail(
                "No se pudo crear página en HEADLESS (contexto cerrado). "
                "Ejecute de nuevo el test o pruebe HEADLESS=false. Detalle: {}".format(e)
            )
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)
    else:
        page = request.getfixturevalue("page")
        login_page = LoginPage(page)
        reports_page = ReportsPage(page)

    # Una sola base de evidencias IMPR-1057: profesor/sistema (login, fallos) y profesor/[ciclo] (reportes)
    for obj in (login_page, reports_page):
        obj.set_evidence_base_override(IMPR_1057_EVIDENCE_BASE)
        obj.set_screenshot_context("profesor", "sistema")

    # --- Paso 1: Intentar reports_url (con auth.json podemos aterrizar en reportes y saltar login)
    initial_ok = True
    try:
        page.goto(reports_url, wait_until="domcontentloaded", timeout=30000)
        try:
            page.wait_for_load_state("networkidle", timeout=25000)
        except BaseException:
            try:
                page.wait_for_load_state("load", timeout=15000)
            except BaseException:
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                except BaseException:
                    pass
    except BaseException:
        initial_ok = False
    try:
        current_url_step1 = (page.url or "") if initial_ok else ""
    except BaseException:
        current_url_step1 = ""
    try:
        page_is_closed = page.is_closed() if initial_ok else True
    except BaseException:
        page_is_closed = True
    need_login = "/login" in current_url_step1 or not initial_ok or page_is_closed

    if need_login:
        # Autorreparación: si la página/contexto se cerraron (p. ej. sesión expirada), crear nueva página y hacer login
        if not login_page._is_target_usable():
            _browser = getattr(request.node, "_playwright_browser", None)
            if _browser is not None and callable(getattr(_browser, "is_connected", None)) and not _browser.is_connected():
                pytest.fail(
                    "Browser desconectado; no se puede crear nueva página. Ejecute de nuevo el test para relanzar el fixture."
                )
            try:
                page = context.new_page()
            except BaseException as e:
                pytest.fail(
                    "No se pudo crear una nueva página para login (contexto cerrado). Detalle: {}".format(e)
                )
            login_page = LoginPage(page)
            reports_page = ReportsPage(page)
            for obj in (login_page, reports_page):
                obj.set_evidence_base_override(IMPR_1057_EVIDENCE_BASE)
                obj.set_screenshot_context("profesor", "sistema")
        login_page.login(
            user["username"],
            user["password"],
            login_url=platform_login_url,
            user_key=user_key,
            dashboard_url=reports_url,
            expected_session_text=expected_session_text,
        )
    else:
        # Bypass exitoso: ya estamos en reportes (solo en no-HEADLESS)
        try:
            login_page.take_screenshot("dashboard_bypass_ok")
        except BaseException:
            pass
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except BaseException:
        try:
            page.wait_for_load_state("load", timeout=10000)
        except BaseException:
            pass
    print("[PASO 1] Login exitoso.")

    # --- Paso 2: Asegurar que estamos en reportes (URL correcta para QA puede ser /misc/...) ---
    current_url = page.url or ""
    if reports_path not in current_url and "/reports" not in current_url and "/misc" not in current_url:
        try:
            page.goto(reports_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except BaseException:
        try:
            page.wait_for_load_state("load", timeout=10000)
        except BaseException:
            pass
    try:
        page.wait_for_timeout(2000)
    except BaseException:
        pass

    # Validación crítica: el selector de ciclos debe aparecer
    calendarios = get_available_calendars(page, timeout=15000)
    if not calendarios and (environment or "").lower() == "qa":
        # Reintento QA: probar la otra ruta (/reports/ o /misc/)
        alt_path = REPORTS_PATH if reports_path == REPORTS_PATH_QA else REPORTS_PATH_QA
        alt_url = f"{platform_url.rstrip('/')}{alt_path}"
        page.goto(alt_url, wait_until="domcontentloaded", timeout=20000)
        page.wait_for_load_state("networkidle", timeout=12000)
        page.wait_for_timeout(2000)
        calendarios = get_available_calendars(page, timeout=15000)
    if not calendarios:
            try:
                trigger = page.locator("[role='combobox'], button:has-text('Calendario'), [class*='select']:has-text('Calendario')").first
                if trigger.is_visible(timeout=5000):
                    trigger.click()
                    page.wait_for_timeout(600)
                calendarios = get_available_calendars(page, timeout=10000)
            except Exception:
                pass

    assert calendarios, "El selector de ciclos/años lectivos debe estar visible y con opciones."

    # Validación: no ciclos A y B combinados de forma inconsistente
    assert validate_no_combined_cycles(calendarios), (
        "El selector no debe presentar ciclos A y B combinados de forma inconsistente."
    )

    # Recorrer todos los años lectivos (orden: más reciente primero)
    calendarios_ordenados = get_calendars_sorted_most_recent_first(calendarios)
    assert calendarios_ordenados, "Debe existir al menos un ciclo disponible."

    evidence_paths = []
    # Lista de errores por módulo: [(ciclo, modulo, mensaje)] — el test sigue aunque fallen módulos
    module_errors = []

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
        academico_ok = False
        try:
            reports_page.navigate_to_reporte_academico_impr1057(
                platform_url,
                take_screenshot=True,
                screenshot_name="reporte_academico_EXITO",
            )
            academico_ok = True
        except Exception as e_acad:
            # El método ya agotó sus reintentos: capturar evidencia del estado actual y continuar
            error_msg = str(e_acad)
            print("[ERROR] {} - {} no cargó: {}".format(ciclo_sanitized, MODULO_REPORTE_ACADEMICO, error_msg[:120]))
            module_errors.append((ciclo_sanitized, MODULO_REPORTE_ACADEMICO, error_msg))
            try:
                # Navegar a la URL y tomar screenshot del estado de error (sin esperar iframe)
                url_powerbi = f"{platform_url.rstrip('/')}{URL_PATH_POWERBI}"
                if url_powerbi not in (page.url or ""):
                    page.goto(url_powerbi, wait_until="domcontentloaded", timeout=10000)
                page.wait_for_timeout(2000)
                reports_page.take_screenshot("reporte_academico_ERROR")
            except Exception:
                pass

        path_academico = os.path.join(ciclo_dir, "reporte_academico_EXITO.png")
        if academico_ok:
            evidence_paths.append(path_academico)
            print("[PASO 3] {} - {} cargado.".format(ciclo_sanitized, MODULO_REPORTE_ACADEMICO))
        else:
            print("[PASO 3] {} - {} con ERROR (evidencia de fallo guardada). Continuando...".format(
                ciclo_sanitized, MODULO_REPORTE_ACADEMICO
            ))

        # --- Reporte de Rejillas de Evaluación para este ciclo ---
        rejillas_ok = False
        try:
            reports_page.navigate_to_reporte_rejillas_impr1057(
                platform_url,
                take_screenshot=True,
                screenshot_name="reporte_rejillas_EXITO",
            )
            rejillas_ok = True
        except Exception as e_rej:
            # El método ya agotó sus reintentos: capturar evidencia del estado actual y continuar
            error_msg = str(e_rej)
            print("[ERROR] {} - {} no cargó: {}".format(ciclo_sanitized, MODULO_REPORTE_REJILLAS, error_msg[:120]))
            module_errors.append((ciclo_sanitized, MODULO_REPORTE_REJILLAS, error_msg))
            try:
                url_rejillas = f"{platform_url.rstrip('/')}{URL_PATH_REJILLAS}"
                if url_rejillas not in (page.url or ""):
                    page.goto(url_rejillas, wait_until="domcontentloaded", timeout=10000)
                page.wait_for_timeout(2000)
                reports_page.take_screenshot("reporte_rejillas_ERROR")
            except Exception:
                pass

        path_rejillas = os.path.join(ciclo_dir, "reporte_rejillas_EXITO.png")
        if rejillas_ok:
            evidence_paths.append(path_rejillas)
            print("[PASO 4] {} - {} cargado.".format(ciclo_sanitized, MODULO_REPORTE_REJILLAS))
        else:
            print("[PASO 4] {} - {} con ERROR (evidencia de fallo guardada). Continuando...".format(
                ciclo_sanitized, MODULO_REPORTE_REJILLAS
            ))

    # Exponer todas las rutas para embed en reporte HTML (conftest)
    request.node._impr1057_evidence_paths = evidence_paths

    # Si algún módulo falló, reportar resumen completo al final (después de revisar TODOS los ciclos y módulos)
    if module_errors:
        resumen = "\n".join(
            "  • [{ciclo}] {modulo}: {msg}".format(ciclo=c, modulo=m, msg=e[:200])
            for c, m, e in module_errors
        )
        raise AssertionError(
            "Revisión completa finalizada. {} módulo(s) con error:\n{}".format(len(module_errors), resumen)
        )
