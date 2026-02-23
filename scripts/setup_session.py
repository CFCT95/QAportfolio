#!/usr/bin/env python3
"""
Generador de sesión IMPR-1057.
Abre el navegador, navega al login y espera a que el usuario inicie sesión manualmente.
Al detectar la plataforma (URL o contenido), guarda auth.json y user-agent.txt.

Uso:  python3 scripts/setup_session.py
      .venv/bin/python scripts/setup_session.py
"""
import os
import sys
import time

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

# URLs que indican que estamos en la app (no en login)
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


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: playwright no instalado. Ejecute: pip install playwright && playwright install firefox")
        return 1

    from config.settings import (
        IMPR_1057_EVIDENCE_BASE,
        AUTH_STATE_PATH,
        PLATFORM_LOGIN_URL_PRO,
        PLATFORM_LOGIN_URL_QA,
        BROWSER,
    )

    # IMPR-1057: QA por defecto — login correcto https://qa-platform.edu21-improve.com/login
    env = os.getenv("ENVIRONMENT", "qa").lower()
    login_url = PLATFORM_LOGIN_URL_QA if env == "qa" else PLATFORM_LOGIN_URL_PRO
    login_url = (os.getenv("PLATFORM_LOGIN_URL", login_url) or login_url).strip()
    if not login_url.endswith("/login"):
        login_url = login_url.rstrip("/") + "/login"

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
    print("""
================================================================================
  IMPR-1057 — GENERADOR DE SESIÓN
================================================================================
  1. Se abrirá el navegador en la página de LOGIN.
  2. Escriba usuario y contraseña y pulse \"Conectarme\".
  3. Al redirigir a la plataforma, la sesión se guardará sola.
  Tiempo máximo: 5 minutos. No cierre el navegador hasta iniciar sesión.
================================================================================
""")

    with sync_playwright() as p:
        browser = p.firefox.launch(headless=False) if (BROWSER or "").lower() == "firefox" else p.chromium.launch(headless=False)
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
            page.wait_for_load_state("load", timeout=10000)

        print(">>> Inicie sesión en la ventana del navegador.\n")
        deadline = time.time() + WAIT_DASHBOARD_SEC
        last_log = 0
        detected = False
        while time.time() < deadline:
            if _dashboard_visible(page, timeout_sec=10):
                detected = True
                break
            elapsed = int(time.time() - (deadline - WAIT_DASHBOARD_SEC))
            if elapsed - last_log >= 15:
                cur = (page.url or "")[:75]
                print(">>> Esperando redirección... ({} s) | {}".format(elapsed, cur + ("..." if len(page.url or "") > 75 else "")))
                last_log = elapsed
            page.wait_for_timeout(2000)

        if not detected:
            print("[IMPR-1057] Timeout: no se detectó la plataforma en {} min.".format(WAIT_DASHBOARD_SEC // 60))
            print("[IMPR-1057] URL final:", (page.url or "")[:100])
            browser.close()
            return 1

        try:
            context.storage_state(path=auth_path)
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
