"""
Scripts de evasión para reducir detección como bot (Playwright sync).
Movimiento de mouse con trayectorias Bezier y velocidad variable.
User-Agent local desde archivo o env para huella 100% real.
"""
import random
import time
import os

# User-Agents reales (Firefox y Chrome, actualizados) para rotación
USER_AGENTS_FIREFOX = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
]
USER_AGENTS_CHROME = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]
USER_AGENTS = USER_AGENTS_FIREFOX + USER_AGENTS_CHROME


def _bezier_point(t: float, p0: tuple, p1: tuple, p2: tuple, p3: tuple) -> tuple:
    """Punto en curva cúbica de Bézier. t in [0, 1]."""
    x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
    y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
    return (round(x), round(y))


def _ease_in_out(t: float) -> float:
    """Suaviza inicio y fin del movimiento (más lento en extremos)."""
    if t <= 0.5:
        return 2 * t * t
    return 1 - (-2 * t + 2) ** 2 / 2


def bezier_human_mouse_move(page, end_x: int, end_y: int, start_x: int = None, start_y: int = None, duration_base_ms: int = 800):
    """
    Mueve el ratón por una trayectoria curva (Bézier) con velocidad variable.
    Evita movimientos lineales que delatan automatización.

    Args:
        page: Page de Playwright (sync).
        end_x, end_y: Destino.
        start_x, start_y: Origen. Si no se pasan, se usa una posición aleatoria en el viewport.
        duration_base_ms: Duración base del movimiento (más jitter aleatorio).
    """
    try:
        vp = page.viewport_size or {"width": 1920, "height": 1080}
        w, h = vp.get("width", 1920), vp.get("height", 1080)
        if start_x is None:
            start_x = random.randint(50, max(100, w // 4))
        if start_y is None:
            start_y = random.randint(50, max(100, h // 4))
        end_x = max(0, min(w, end_x))
        end_y = max(0, min(h, end_y))

        # Puntos de control con desviación aleatoria (curva natural)
        dx = end_x - start_x
        dy = end_y - start_y
        c1_x = start_x + dx * random.uniform(0.2, 0.5) + random.uniform(-30, 30)
        c1_y = start_y + dy * random.uniform(0.1, 0.4) + random.uniform(-30, 30)
        c2_x = start_x + dx * random.uniform(0.5, 0.8) + random.uniform(-30, 30)
        c2_y = start_y + dy * random.uniform(0.6, 0.9) + random.uniform(-30, 30)
        p0, p1 = (start_x, start_y), (c1_x, c1_y)
        p2, p3 = (c2_x, c2_y), (end_x, end_y)

        # Número de pasos con variación
        steps = random.randint(12, 28)
        points = []
        for i in range(steps + 1):
            t_linear = i / steps
            t_smooth = _ease_in_out(t_linear)
            pt = _bezier_point(t_smooth, p0, p1, p2, p3)
            pt = (max(0, min(w, pt[0])), max(0, min(h, pt[1])))
            points.append(pt)

        step_duration = max(8, duration_base_ms // len(points))
        for i, (px, py) in enumerate(points):
            page.mouse.move(px, py, steps=1)
            # Velocidad variable: más lento al inicio y al final
            jitter = random.uniform(0.7, 1.4)
            delay = int(step_duration * jitter)
            if i < 2 or i >= len(points) - 2:
                delay = int(delay * 1.5)
            page.wait_for_timeout(max(2, delay))
    except Exception:
        pass


def get_local_user_agent(browser: str = "firefox") -> str:
    """
    Lee el User-Agent ANTES de crear el contexto del navegador (ruta absoluta para evitar cwd).
    Orden: env IMPR_1057_USER_AGENT → evidencias/IMPR-1057/user-agent.txt (absoluta) → .user-agent.
    """
    ua = os.getenv("IMPR_1057_USER_AGENT", "").strip()
    if ua:
        return ua
    try:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        abs_impr_ua = os.path.join(root, "evidencias", "IMPR-1057", "user-agent.txt")
        if os.path.isfile(abs_impr_ua):
            with open(abs_impr_ua, "r", encoding="utf-8") as f:
                ua = f.read().strip()
            if ua:
                return ua
    except Exception:
        pass
    for path in (
        os.path.join("evidencias", "IMPR-1057", "user-agent.txt"),
        ".user-agent",
    ):
        try:
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as f:
                    ua = f.read().strip()
                if ua:
                    return ua
        except Exception:
            pass
    return ""


def get_random_user_agent(browser: str = "firefox") -> str:
    """
    Devuelve un User-Agent aleatorio (Firefox o Chrome).
    Preferir get_local_user_agent() o get_consistent_user_agent() para evasión.
    """
    if browser and ("chrome" in browser.lower() or "chromium" in browser.lower()):
        return random.choice(USER_AGENTS_CHROME)
    return random.choice(USER_AGENTS_FIREFOX)


def get_consistent_user_agent(browser: str = "firefox") -> str:
    """
    User-Agent real y consistente: local (archivo/env) o constante por defecto.
    Evita discrepancias de fingerprint entre recargas.
    """
    ua = get_local_user_agent(browser)
    if ua:
        return ua
    if browser and ("chrome" in browser.lower() or "chromium" in browser.lower()):
        return DEFAULT_USER_AGENT_CHROME
    return DEFAULT_USER_AGENT_FIREFOX


# User-Agent por defecto fijo (evita discrepancias de fingerprint entre recargas)
DEFAULT_USER_AGENT_CHROME = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
DEFAULT_USER_AGENT_FIREFOX = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0"
)

# Ofuscación síncrona solo en frame superior (evita "e is null" en iframe reCAPTCHA).
# Si la URL del frame contiene google.com/recaptcha, no modificar nada para no romper el script de Google.
STEALTH_INIT_SCRIPT = """
(function() {
  'use strict';
  if (window.self !== window.top) return;
  if (/google\\.com\\/recaptcha|recaptcha\\.net|gstatic\\.com\\/recaptcha/i.test(window.location.href || '')) return;
  var d = Object.defineProperty;
  try {
    d(navigator, 'webdriver', { get: function() { return undefined; }, configurable: true, enumerable: true });
  } catch (e) {
    try { Object.defineProperty(navigator, 'webdriver', { get: function() { return undefined; }, configurable: true }); } catch (e2) {}
  }
  try {
    if (navigator.__proto__ && navigator.__proto__.hasOwnProperty('webdriver')) delete navigator.__proto__.webdriver;
  } catch (e) {}
  try {
    if (!window.chrome) window.chrome = {};
    if (!window.chrome.runtime) window.chrome.runtime = {};
  } catch (e) {}
  try {
    d(navigator, 'plugins', { get: function() { return [1, 2, 3, 4, 5]; }, configurable: true, enumerable: true });
  } catch (e) {}
  try {
    d(navigator, 'languages', { get: function() { return ['es-ES', 'es', 'en-US', 'en']; }, configurable: true, enumerable: true });
  } catch (e) {}
  try {
    if (navigator.permissions && navigator.permissions.query) navigator.permissions.query = function() { return Promise.resolve({ state: 'prompt' }); };
  } catch (e) {}
})();
"""


def micro_jitter(page, center_x: int, center_y: int, radius: int = 8, steps: int = 5):
    """
    Pequeños movimientos erráticos cerca de un punto (simula indecisión humana).
    Útil como pre-clic antes del checkbox de reCAPTCHA.
    """
    try:
        for _ in range(steps):
            jx = center_x + random.randint(-radius, radius)
            jy = center_y + random.randint(-radius, radius)
            page.mouse.move(jx, jy, steps=1)
            page.wait_for_timeout(random.randint(40, 120))
    except Exception:
        pass


def human_click(page, x: int, y: int, pressure_min_ms: int = 50, pressure_max_ms: int = 150):
    """
    Simula presión física: move → down → duración de presión aleatoria → up (sin click() sintético).
    Para CAPTCHA usar pressure_min_ms=150, pressure_max_ms=300 (dedo humano).
    """
    try:
        page.mouse.move(x, y, steps=1)
        page.wait_for_timeout(random.randint(30, 80))
        page.mouse.down()
        page.wait_for_timeout(random.randint(pressure_min_ms, pressure_max_ms))
        page.mouse.up()
    except Exception:
        pass
