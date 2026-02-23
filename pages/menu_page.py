"""
Page Object para el menú lateral de reportes (Platform Improve).
Centraliza la navegación por cada módulo del menú, la espera de carga del contenido
principal y la captura de evidencias con la estrategia acordada.
"""
from playwright.sync_api import Page
from pages.base_page import BasePage
from pages.reports_page import ReportsPage
from config.settings import SCREENSHOTS_DIR, MEDIUM_WAIT, get_screenshot_folder_name


# Selectores para el contenido principal del reporte (esperar a que esté visible)
MAIN_CONTENT_SELECTORS = [
    "#main-report-content-id",
    "main",
    "[role='main']",
    ".report-content",
    "[class*='report']",
    "[class*='content']",
    "table",
    "[class*='table']",
    "[class*='chart']",
    "iframe[src*='powerbi']",
    "iframe[src*='PowerBI']",
]


class MenuPage(BasePage):
    """
    Menú lateral de reportes: navegación por módulos, espera de carga y captura.
    Evidencias en SCREENSHOTS_DIR / [user_key] / modulos_profesor / [nombre_descriptivo].png
    """

    # IMPR-1057: Solo Reporte Académico (PowerBI) y Reporte de Rejillas de Evaluación.
    MODULOS_MENU = [
        ("Reporte Académico", "navigate_to_reporte_academico_impr1057", "reporte_academico"),
        ("Reporte de Rejillas de Evaluación", "navigate_to_reporte_rejillas_impr1057", "reporte_rejillas"),
    ]

    # Módulos visibles para perfil Alumno (vista estudiante). "Lectores C" usa método por añadir si existe en UI.
    MODULOS_ALUMNO = [
        ("Mis Resultados", "click_test_results", "alumno_mis_resultados"),
        ("Contenido de Refuerzo", "click_reinforcement_content", "alumno_contenido_refuerzo"),
        ("Microcontenidos", "click_microcontent", "alumno_microcontenidos"),
        ("Lectores C", "click_lectores_c", "alumno_lectores_c"),
    ]

    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page
        self.reports_page = ReportsPage(page)

    def set_screenshot_context_profesor(self, user_key: str = "cristian_torres"):
        """
        Establece el contexto de evidencias para el flujo profesor: user_key / modulos_profesor.
        """
        self.set_screenshot_context(user_key, "modulos_profesor")
        self.reports_page.set_screenshot_context(user_key, "modulos_profesor")

    def wait_for_main_content(self, timeout_ms: int = 20000):
        """
        Espera a que el contenido principal del reporte esté cargado y visible.
        Usa networkidle y/o expect(locator).to_be_visible() con selectores de contenido principal.
        """
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout_ms)
        except Exception:
            try:
                self.page.wait_for_load_state("load", timeout=timeout_ms)
            except Exception:
                self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        for selector in MAIN_CONTENT_SELECTORS:
            try:
                loc = self.page.locator(selector).first
                if loc.count() > 0:
                    loc.wait_for(state="visible", timeout=10000)
                    self.page.wait_for_timeout(MEDIUM_WAIT)
                    return
            except Exception:
                continue
        self.page.wait_for_timeout(MEDIUM_WAIT)

    def wait_for_calendar_data_updated(self, timeout_ms: int = 20000):
        """
        Espera a que los datos del reporte se actualicen tras cambiar de calendario.
        Combina networkidle con la espera de los selectores de contenido principal
        (reutiliza la lógica de wait_for_main_content).
        """
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout_ms)
        except Exception:
            try:
                self.page.wait_for_load_state("load", timeout=timeout_ms)
            except Exception:
                self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        for selector in MAIN_CONTENT_SELECTORS:
            try:
                loc = self.page.locator(selector).first
                if loc.count() > 0:
                    loc.wait_for(state="visible", timeout=10000)
                    self.page.wait_for_timeout(MEDIUM_WAIT)
                    return
            except Exception:
                continue
        self.page.wait_for_timeout(MEDIUM_WAIT)

    def set_screenshot_context_calendario(self, user_key: str, calendar_sanitized: str):
        """
        Establece el contexto de captura para la matriz: user_key / calendar_sanitized.
        Ruta final: SCREENSHOTS_DIR / [user_key] / [calendario] / [modulo].png
        """
        self.set_screenshot_context(user_key, calendar_sanitized)
        self.reports_page.set_screenshot_context(user_key, calendar_sanitized)

    def recorrer_matriz_calendarios_modulos(
        self,
        user_key: str = "cristian_torres",
        modulos: list = None,
    ):
        """
        Matriz completa: por cada calendario disponible, selecciona el calendario,
        espera actualización, actualiza el contexto de captura a [user_key]/[calendar_sanitized]
        y recorre todos los módulos tomando screenshots.

        Args:
            user_key: Clave de usuario (ej. cristian_torres, cristian_alumno).
            modulos: Lista de tuplas (display_name, method_name, screenshot_basename). Si None, usa MODULOS_MENU (profesor).
        """
        import os
        user_clean = get_screenshot_folder_name(user_key) or user_key.replace(" ", "_")[:50]
        lista_modulos = modulos if modulos is not None else self.MODULOS_MENU
        calendarios = self.reports_page.get_all_calendars()
        if not calendarios:
            print("   ⚠️  No se encontraron calendarios; no se ejecutará la matriz.")
            return
        print(f"\n📊 Matriz: {len(calendarios)} calendario(s) × {len(lista_modulos)} módulo(s)")
        for idx, calendar_info in enumerate(calendarios, 1):
            calendar_label = calendar_info.get("label", "")
            calendar_sanitized = calendar_info.get("sanitized", "").replace(" ", "_")[:50]
            if not calendar_sanitized:
                calendar_sanitized = f"calendario_{idx}"
            print(f"\n📅 Cambiando a Calendario: {calendar_label}...")
            try:
                self.reports_page.select_calendar(calendar_label)
                try:
                    self.page.wait_for_load_state("networkidle", timeout=15000)
                except Exception:
                    self.page.wait_for_timeout(3000)
                self.wait_for_calendar_data_updated()
                self.set_screenshot_context_calendario(user_key, calendar_sanitized)
                os.makedirs(
                    os.path.join(SCREENSHOTS_DIR, user_clean, calendar_sanitized),
                    exist_ok=True,
                )
                for display_name, method_name, screenshot_basename in lista_modulos:
                    print(f"   📂 Visitando módulo: {display_name}")
                    try:
                        method = getattr(self.reports_page, method_name, None)
                        if not method:
                            print(f"      ⚠️  Método no encontrado: {method_name}")
                            continue
                        # IMPR-1057: métodos que requieren base_url
                        if method_name in ("navigate_to_reporte_academico_impr1057", "navigate_to_reporte_rejillas_impr1057"):
                            base_url = self.page.url.split("/")[0] + "//" + (self.page.url.split("/")[2] if len(self.page.url.split("/")) > 2 else "")
                            method(base_url, take_screenshot=True, screenshot_name=screenshot_basename)
                        else:
                            method(take_screenshot=False)
                            self.wait_for_main_content()
                            self.reports_page.take_screenshot(screenshot_basename)
                        print(f"      📸 Evidencia guardada: {screenshot_basename}.png")
                    except Exception as e:
                        print(f"      ❌ Error en módulo '{display_name}': {e}")
                        try:
                            self.reports_page.take_screenshot(f"{screenshot_basename}_error")
                        except Exception:
                            pass
                    self.page.wait_for_timeout(2000)
            except Exception as e:
                print(f"   ❌ Error con calendario '{calendar_label}': {e}")
                try:
                    self.reports_page.take_screenshot(f"calendario_{calendar_sanitized}_error")
                except Exception:
                    pass
            self.page.wait_for_timeout(2000)

    def recorrer_modulos_y_capturar(
        self,
        user_key: str = "cristian_torres",
        take_screenshot_name_fn=None,
    ):
        """
        Recorre todos los módulos del menú lateral: clic, espera de carga, screenshot con nombre descriptivo.

        Args:
            user_key: Identificador de usuario para la ruta de evidencias (ej. cristian_torres).
            take_screenshot_name_fn: Función opcional (modulo_display_name, screenshot_basename) -> str.
                                     Si no se pasa, se usa screenshot_basename del módulo.
        """
        self.set_screenshot_context_profesor(user_key)
        import os
        os.makedirs(
            os.path.join(SCREENSHOTS_DIR, get_screenshot_folder_name(user_key) or user_key.replace(" ", "_")[:50], "modulos_profesor"),
            exist_ok=True,
        )

        for display_name, method_name, screenshot_basename in self.MODULOS_MENU:
            print(f"\n📂 Visitando módulo: {display_name}")
            try:
                method = getattr(self.reports_page, method_name, None)
                if not method:
                    print(f"   ⚠️  Método no encontrado: {method_name}")
                    continue
                name = (
                    take_screenshot_name_fn(display_name, screenshot_basename)
                    if callable(take_screenshot_name_fn)
                    else screenshot_basename
                )
                if method_name in ("navigate_to_reporte_academico_impr1057", "navigate_to_reporte_rejillas_impr1057"):
                    base_url = self.page.url.split("/")[0] + "//" + (self.page.url.split("/")[2] if len(self.page.url.split("/")) > 2 else "")
                    method(base_url, take_screenshot=True, screenshot_name=name)
                else:
                    method(take_screenshot=False)
                    self.wait_for_main_content()
                    self.reports_page.take_screenshot(name)
                print(f"   📸 Evidencia guardada: {name}.png")
            except Exception as e:
                print(f"   ❌ Error en módulo '{display_name}': {e}")
                try:
                    self.reports_page.take_screenshot(f"{screenshot_basename}_error")
                except Exception:
                    pass
            self.page.wait_for_timeout(2000)
