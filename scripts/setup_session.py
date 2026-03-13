#!/usr/bin/env python3
"""
Generador de sesión IMPR-1057.
Abre el navegador, navega al login y espera a que el usuario inicie sesión.
Si las credenciales están disponibles (PASSWORD_CRISTIAN o valor por defecto),
realiza el login automáticamente. En caso contrario, espera login manual.

Uso:  python3 scripts/setup_session.py
      .venv/bin/python scripts/setup_session.py
"""
import os
import sys
import time
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.chdir(ROOT)

WAIT_DASHBOARD_SEC = 300
DASHBOARD_SELECTORS = [
    "header", "aside", "main", "nav", "[role='main']", "table", ".sidebar",
    "[class*='menu']", "[class*='dashboard']", "[class*='header']", "[class*='sidebar']",
    "app-root", "iframe[src*='powerbi']", "iframe[src*='PowerBI']",
]

PLATFORM_URL_MARKERS = ("platform.edu21-improve.com", "qa-platform")
LOGIN_PATH = "/login"


def _is_login_page(url: str) -> bool:
    u = (url or "").lower()
    for marker in PLATFORM_URL_MARKERS:
        if marker in u and LOGIN_PATH not in u:
            return False
    if "reports" in u or "teacher" in u or "factor" in u:
        return False
    if "identity" in u and "login" in u:
        return True
    if LOGIN_PATH in u and "platform" not in u and "reports" not in u and "edu21" not in u:
        return True
    return False


def _on_platform_url(url: str) -> bool:
    u = (url or "").lower()
    for marker in PLATFORM_URL_MARKERS:
        if marker in u and LOGIN_PATH not in u:
            return True
    return False


def _dashboard_visible(page, timeout_sec: int = 20) -> bool:
    url = (page.url or "").lower()
    if _is_login_page(url):
        return False
    if _on_platform_url(url):
        page.wait_for_timeout(4000)
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        for sel in DASHBOARD_SELECTORS:
            try:
                if page.locator(sel).first.is_visible(timeout=2000):
                    return True
            except Exception:
                continue
        try:
            body = page.locator("body")
            if body.count():
                text = (body.first.inner_text() or "").strip()
                if len(text) > 50:
                    return True
        except Exception:
            pass
        page.wait_for_timeout(500)
    return False


def _try_auto_login(page, username: str, password: str) -> bool:
    """
    Intenta llenar las credenciales automáticamente en la página de login OIDC.
    Espera a que la página de identidad cargue (pre-identity.im-prove.co) y
    rellena usuario y contraseña.
    Retorna True si logró hacer login, False si hubo algún problema.
    """
    if not username or not password:
        return False
    try:
        # Esperar a que el OIDC provider cargue (puede ser un redirect JS desde /login)
        # Intentar detectar la página de login de identidad por hasta 15 segundos
        deadline = time.time() + 20
        on_identity = False
        while time.time() < deadline:
            cur = (page.url or "").lower()
            if "pre-identity" in cur or ("identity" in cur and "/login" in cur) or "/connect/authorize" in cur:
                on_identity = True
                break
            if _on_platform_url(cur):
                print("[setup] Ya en plataforma (sesión activa sin login).")
                return True
            page.wait_for_timeout(500)

        if not on_identity:
            cur = (page.url or "")
            print("[setup] No se detectó página OIDC en 20s. URL actual:", cur[:80])
            # Intentar buscar campos de login en la URL actual
            inputs_found = page.query_selector_all("input[type='text'], input[type='email'], input[name='Username'], input[name='username']")
            if not inputs_found:
                return False

        print("[setup] Página OIDC detectada. Rellenando credenciales automáticamente...")

        # Intentar campo de usuario
        username_selectors = [
            "input[name='Input.Username']",
            "input[name='Username']",
            "input[name='username']",
            "input[type='email']",
            "input[type='text']",
            "input[autocomplete='username']",
            "input[autocomplete='email']",
        ]
        username_field = None
        for sel in username_selectors:
            try:
                el = page.locator(sel).first
                el.wait_for(state="visible", timeout=5000)
                if el.is_visible() and el.is_enabled():
                    username_field = el
                    break
            except Exception:
                continue

        if not username_field:
            print("[setup] No se encontró campo de usuario. Esperando login manual...")
            return False

        username_field.fill("")
        time.sleep(0.3)
        for ch in username:
            username_field.type(ch, delay=50)
            time.sleep(0.02)

        # Presionar Tab o buscar el siguiente campo
        page.wait_for_timeout(500)

        # Intentar campo de contraseña
        password_selectors = [
            "input[name='Input.Password']",
            "input[name='Password']",
            "input[name='password']",
            "input[type='password']",
        ]
        password_field = None
        for sel in password_selectors:
            try:
                el = page.locator(sel).first
                el.wait_for(state="visible", timeout=3000)
                if el.is_visible() and el.is_enabled():
                    password_field = el
                    break
            except Exception:
                continue

        if not password_field:
            print("[setup] No se encontró campo de contraseña.")
            return False

        password_field.fill("")
        time.sleep(0.3)
        for ch in password:
            password_field.type(ch, delay=50)
            time.sleep(0.02)

        page.wait_for_timeout(500)

        # Hacer click en el botón de submit
        submit_selectors = [
            "button[type='submit']",
            "input[type='submit']",
            "button:has-text('Conectarme')",
            "button:has-text('Login')",
            "button:has-text('Iniciar')",
            "button:has-text('Ingresar')",
            "[type='submit']",
        ]
        for sel in submit_selectors:
            try:
                btn = page.locator(sel).first
                if btn.is_visible(timeout=2000):
                    btn.click()
                    print("[setup] Submit enviado.")
                    page.wait_for_timeout(2000)
                    return True
            except Exception:
                continue

        # Intentar Enter en el campo de contraseña
        try:
            password_field.press("Enter")
            page.wait_for_timeout(2000)
            return True
        except Exception:
            pass

        return False
    except Exception as e:
        print("[setup] Error en auto-login:", e)
        return False


def _sanitize_auth_json(auth_path: str) -> None:
    """Sanitiza el auth.json: SameSite=None requiere Secure=True (Chrome 80+ policy)."""
    try:
        with open(auth_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        modified = False
        for c in (data.get("cookies") or []):
            if c.get("sameSite") == "None" and not c.get("secure", False):
                c["sameSite"] = "Lax"
                modified = True
        if modified:
            with open(auth_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
            print("[setup] auth.json sanitizado (SameSite=None+Insecure → Lax).")
    except Exception:
        pass


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: playwright no instalado. Ejecute: pip install playwright && playwright install chromium")
        return 1

    from config.settings import (
        IMPR_1057_EVIDENCE_BASE,
        AUTH_STATE_PATH,
        PLATFORM_LOGIN_URL_PRO,
        PLATFORM_LOGIN_URL_QA,
        BROWSER,
        QA_USERS_PLATFORM,
    )

    # IMPR-1057: QA por defecto
    env = os.getenv("ENVIRONMENT", "qa").lower()
    login_url = PLATFORM_LOGIN_URL_QA if env == "qa" else PLATFORM_LOGIN_URL_PRO
    login_url = (os.getenv("PLATFORM_LOGIN_URL", login_url) or login_url).strip()
    if not login_url.endswith("/login"):
        login_url = login_url.rstrip("/") + "/login"

    # Credenciales para auto-login (si están disponibles)
    auto_username = QA_USERS_PLATFORM.get("cristian", {}).get("username", "cristian.profesor")
    auto_password = QA_USERS_PLATFORM.get("cristian", {}).get("password", "")
    auto_login = bool(auto_username and auto_password)

    os.makedirs(IMPR_1057_EVIDENCE_BASE, exist_ok=True)
    auth_path = os.path.abspath(AUTH_STATE_PATH)
    ua_path = os.path.join(IMPR_1057_EVIDENCE_BASE, "user-agent.txt")

    try:
        with open(os.path.join(IMPR_1057_EVIDENCE_BASE, ".write_test"), "w") as f:
            f.write("ok")
        os.remove(os.path.join(IMPR_1057_EVIDENCE_BASE, ".write_test"))
    except OSError as e:
        print("ERROR: Sin permisos de escritura en", IMPR_1057_EVIDENCE_BASE, ":", e)
        return 1

    print("[IMPR-1057] Entorno:", env.upper(), "| URL:", login_url)
    if auto_login:
        print("[IMPR-1057] Modo: LOGIN AUTOMÁTICO (usuario:", auto_username, ")")
    else:
        print("""
================================================================================
  IMPR-1057 — GENERADOR DE SESIÓN (LOGIN MANUAL)
================================================================================
  1. Se abrirá el navegador en la página de LOGIN.
  2. Escriba usuario y contraseña y pulse "Conectarme".
  3. Al redirigir a la plataforma, la sesión se guardará sola.
  Tiempo máximo: 5 minutos. No cierre el navegador hasta iniciar sesión.
================================================================================
""")

    with sync_playwright() as p:
        browser = p.firefox.launch(headless=False) if (BROWSER or "").lower() == "firefox" else p.chromium.launch(
            headless=False,
            args=["--no-sandbox", "--disable-setuid-sandbox"],
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            locale="es-ES",
            ignore_https_errors=True,
        )
        page = context.new_page()
        try:
            page.goto(login_url, wait_until="domcontentloaded", timeout=30000)
        except Exception as e:
            print("ERROR al cargar URL:", e)
            browser.close()
            return 1
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            try:
                page.wait_for_load_state("load", timeout=10000)
            except Exception:
                pass

        # Intentar login automático si tenemos credenciales
        if auto_login:
            print("[setup] Intentando login automático...")
            auto_result = _try_auto_login(page, auto_username, auto_password)
            if auto_result:
                print("[setup] Login automático iniciado. Esperando redireccion a plataforma...")
            else:
                print("[setup] Auto-login no completado. Esperando login manual...")
                print(">>> Inicie sesión en la ventana del navegador.\n")
        else:
            print(">>> Inicie sesión en la ventana del navegador.\n")

        deadline = time.time() + WAIT_DASHBOARD_SEC
        last_log = 0
        detected = False
        while time.time() < deadline:
            cur_url_raw = (page.url or "")
            cur_url = cur_url_raw.lower()
            # Esperar específicamente la URL de la plataforma (no el proveedor OIDC ni callback de login)
            on_platform = (
                ("qa-platform.edu21-improve.com" in cur_url or "platform.edu21-improve.com" in cur_url)
                and "/login" not in cur_url
                and "code=" not in cur_url  # Excluir OAuth callback (?code=...&state=...)
            )
            if on_platform:
                print("[setup] En plataforma sin login. Esperando cookies de sesión...")
                # Esperar que la plataforma establezca las cookies de sesión
                page.wait_for_timeout(4000)
                detected = True
                break
            elapsed = int(time.time() - (deadline - WAIT_DASHBOARD_SEC))
            if elapsed - last_log >= 10:
                print(">>> Esperando redirección... ({} s) | {}".format(elapsed, cur_url_raw[:75] + ("..." if len(cur_url_raw) > 75 else "")))
                last_log = elapsed
            page.wait_for_timeout(2000)

        if not detected:
            print("[IMPR-1057] Timeout: no se detectó la plataforma en {} min.".format(WAIT_DASHBOARD_SEC // 60))
            print("[IMPR-1057] URL final:", (page.url or "")[:100])
            browser.close()
            return 1

        try:
            context.storage_state(path=auth_path)
            # Sanitizar: SameSite=None+Insecure → Lax (evita crash en Chromium moderno)
            _sanitize_auth_json(auth_path)
            with open(ua_path, "w", encoding="utf-8") as f:
                f.write(page.evaluate("() => navigator.userAgent"))
        except Exception as e:
            print("ERROR al guardar sesión:", e)
            browser.close()
            return 1
        browser.close()

    print("[IMPR-1057] Sesión guardada:")
    print("  ", auth_path)
    print("  ", ua_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
