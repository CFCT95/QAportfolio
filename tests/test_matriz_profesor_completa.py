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
        # NO limpiar localStorage: auth.json guarda también los OIDC tokens en localStorage
        # (vía storage_state). Limpiarlos hace que la sesión sea rechazada por el servidor
        # incluso cuando las cookies son válidas, forzando un login OIDC que crashea ARM64.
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

    # --- Paso 1: Verificar sesión navegando a platform_login_url (URL directa de login).
    # Razón: navegar al ROOT (platform_url) con sesión expirada dispara la cadena
    # root → /login → pre-identity.im-prove.co (OIDC) que crashea el browser headless ARM64.
    # Navegando directo a /login/:
    #   - Si la sesión es VÁLIDA: el servidor redirige al dashboard (URL != /login).
    #   - Si la sesión es EXPIRADA: carga el formulario de login (URL contiene /login).
    #   - La página /login es estática (sin JS que inicie OIDC), evitando el crash.
    initial_ok = True
    _url_quick = ""
    try:
        page.goto(platform_login_url, wait_until="domcontentloaded", timeout=20000)
        # Esperar hasta 6s a que el JS de sesión válida redirija fuera de /login al dashboard.
        # Si la sesión es válida: URL cambia a dashboard (powerbi, reports, etc.) dentro de 1-3s.
        # Si la sesión expiró: no hay redirect → URL sigue en /login → need_login=True.
        try:
            page.wait_for_url(
                lambda url: "/login" not in url.lower() and "identity" not in url.lower(),
                timeout=6000,
            )
        except Exception:
            pass
        try:
            _url_quick = (page.url or "")
        except Exception:
            _url_quick = ""
    except BaseException as _e_goto:
        initial_ok = False
    current_url_step1 = _url_quick if initial_ok else ""
    try:
        page_is_closed = page.is_closed() if initial_ok else True
    except BaseException:
        page_is_closed = True
    need_login = "/login" in current_url_step1 or not initial_ok or page_is_closed

    if need_login:
        # Autorreparación: si la página/contexto se cerraron (p. ej. sesión expirada → redirect → TargetClosedError)
        if not login_page._is_target_usable():
            # Intentar crear nueva página antes de verificar browser.is_connected()
            # (el browser puede desconectarse transitoriamente durante un multi-redirect de auth)
            _new_page_ok = False
            try:
                page = context.new_page()
                _new_page_ok = True
            except BaseException:
                pass
            if not _new_page_ok:
                _browser = getattr(request.node, "_playwright_browser", None)
                _b_conn = _browser.is_connected() if (_browser is not None and callable(getattr(_browser, "is_connected", None))) else False
                pytest.fail(
                    "Browser desconectado y contexto cerrado; no se puede recuperar la sesión. "
                    "Detalle: browser.is_connected()={}. Verifique los logs de Playwright.".format(_b_conn)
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
            # skip_bypass=True: sesión ya confirmada como expirada (URL=/login).
            # Evita que login() llame try_start_at_dashboard(platform_base_url) que vuelve a navegar
            # al root, triggering un redirect OIDC que crashea el browser headless silenciosamente.
            dashboard_url=None,
            skip_bypass=True,
            expected_session_text=expected_session_text,
        )
    else:
        # Bypass exitoso: ya estamos en reportes (solo en no-HEADLESS)
        try:
            login_page.take_screenshot("dashboard_bypass_ok")
        except BaseException:
            pass
    import time as _time_test
    try:
        page.wait_for_load_state("load", timeout=5000)
    except BaseException:
        pass
    _time_test.sleep(2)
    print("[PASO 1] Login exitoso.")

    # --- Paso 2: Asegurar que estamos en /powerbi donde vive el selector de calendarios ---
    # Evidencia: el dropdown de calendarios solo está disponible en /powerbi.
    # Navegar ahí directamente para garantizar que get_available_calendars lo encuentre.
    current_url = page.url or ""
    powerbi_url = f"{platform_url.rstrip('/')}/powerbi"
    if "/powerbi" not in current_url:
        try:
            page.goto(powerbi_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
    try:
        page.wait_for_load_state("load", timeout=5000)
    except BaseException:
        pass
    _time_test.sleep(2)
    try:
        page.wait_for_timeout(2000)
    except BaseException:
        pass

    # Validación crítica: el selector de ciclos debe aparecer
    calendarios = get_available_calendars(page, timeout=15000)
    if not calendarios:
        # Reintento 1: forzar navegación a /powerbi (donde vive el dropdown de calendarios)
        try:
            _powerbi_retry = f"{platform_url.rstrip('/')}/powerbi"
            if "/powerbi" not in (page.url or ""):
                page.goto(_powerbi_retry, wait_until="domcontentloaded", timeout=20000)
            try:
                page.wait_for_load_state("networkidle", timeout=12000)
            except Exception:
                pass
            page.wait_for_timeout(2000)
            calendarios = get_available_calendars(page, timeout=15000)
        except Exception:
            pass
    if not calendarios and (environment or "").lower() == "qa":
        # Reintento 2 QA: probar la otra ruta (/reports/ o /misc/)
        alt_path = REPORTS_PATH if reports_path == REPORTS_PATH_QA else REPORTS_PATH_QA
        alt_url = f"{platform_url.rstrip('/')}{alt_path}"
        try:
            page.goto(alt_url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass
        try:
            page.wait_for_load_state("networkidle", timeout=12000)
        except Exception:
            pass
        try:
            page.wait_for_timeout(2000)
        except Exception:
            pass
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
    # Lista de errores por módulo: [(ciclo, modulo, mensaje, path_screenshot)]
    module_errors = []
    # Paths de screenshots de error para embeber en el HTML report
    if not hasattr(request.node, "_impr1057_error_paths"):
        request.node._impr1057_error_paths = []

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
            error_png = os.path.join(ciclo_dir, "reporte_academico_ERROR.png")
            print("[ERROR] {} - {} no cargó: {}".format(ciclo_sanitized, MODULO_REPORTE_ACADEMICO, error_msg[:120]))
            module_errors.append((ciclo_sanitized, MODULO_REPORTE_ACADEMICO, error_msg, error_png))
            try:
                # Navegar a la URL y tomar screenshot del estado de error (sin esperar iframe)
                url_powerbi = f"{platform_url.rstrip('/')}{URL_PATH_POWERBI}"
                if url_powerbi not in (page.url or ""):
                    page.goto(url_powerbi, wait_until="domcontentloaded", timeout=10000)
                page.wait_for_timeout(2000)
                reports_page.take_screenshot("reporte_academico_ERROR")
                request.node._impr1057_error_paths.append(error_png)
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
            error_png = os.path.join(ciclo_dir, "reporte_rejillas_ERROR.png")
            print("[ERROR] {} - {} no cargó: {}".format(ciclo_sanitized, MODULO_REPORTE_REJILLAS, error_msg[:120]))
            module_errors.append((ciclo_sanitized, MODULO_REPORTE_REJILLAS, error_msg, error_png))
            try:
                url_rejillas = f"{platform_url.rstrip('/')}{URL_PATH_REJILLAS}"
                if url_rejillas not in (page.url or ""):
                    page.goto(url_rejillas, wait_until="domcontentloaded", timeout=10000)
                page.wait_for_timeout(2000)
                reports_page.take_screenshot("reporte_rejillas_ERROR")
                request.node._impr1057_error_paths.append(error_png)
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
        lines = []
        for entry in module_errors:
            ciclo, modulo, err, png = entry if len(entry) == 4 else (*entry, "")
            # Mensaje descriptivo: si el error contiene info de causa, usarlo; si es solo timeout, simplificar
            if "no cargó" in err.lower() or "error del servidor" in err.lower() or "no se pudo cargar" in err.lower():
                causa = err[:200]
            else:
                causa = "El reporte no cargó (timeout esperando el contenido)"
            rel_png = os.path.relpath(png, os.path.dirname(IMPR_1057_EVIDENCE_BASE)) if png and os.path.isfile(png) else ""
            captura = f" | Captura: {rel_png}" if rel_png else ""
            lines.append("  • [{ciclo}] {modulo}: {causa}{captura}".format(
                ciclo=ciclo, modulo=modulo, causa=causa, captura=captura
            ))
        raise AssertionError(
            "Revisión completa finalizada. {} módulo(s) con error:\n{}".format(len(module_errors), "\n".join(lines))
        )
