"""
Utilidades para manejo de errores en tests
Centraliza la lógica de captura y análisis de errores
"""
from typing import List, Callable, Optional
from playwright.sync_api import Page


class ErrorHandler:
    """
    Clase para manejar errores de consola y JavaScript de forma centralizada
    """
    
    # Palabras clave que indican errores críticos
    CRITICAL_ERROR_KEYWORDS = [
        "cannot read",
        "undefined",
        "null reference",
        "failed to load",
        "error",
        "exception",
        "uncaught"
    ]
    
    # Palabras clave que indican errores no críticos (pueden ignorarse)
    NON_CRITICAL_KEYWORDS = [
        "favicon",
        "analytics",
        "tracking",
        "advertisement",
        "advertising"
    ]
    
    def __init__(self, page: Page):
        """
        Inicializa el manejador de errores
        
        Args:
            page: Página de Playwright
        """
        self.page = page
        self.errors: List[str] = []
        self._console_handler: Optional[Callable] = None
    
    def start_capturing(self):
        """
        Inicia la captura de errores de consola
        """
        def handle_console(msg):
            if msg.type == "error":
                error_text = msg.text.lower()
                # Filtrar errores no críticos
                if not any(keyword in error_text for keyword in self.NON_CRITICAL_KEYWORDS):
                    self.errors.append(msg.text)
        
        self._console_handler = handle_console
        self.page.on("console", handle_console)
    
    def stop_capturing(self):
        """
        Detiene la captura de errores de consola
        """
        if self._console_handler:
            try:
                self.page.remove_listener("console", self._console_handler)
            except Exception:
                pass
            self._console_handler = None
    
    def get_critical_errors(self) -> List[str]:
        """
        Obtiene solo los errores críticos
        
        Returns:
            Lista de errores críticos
        """
        critical = []
        for error in self.errors:
            error_lower = error.lower()
            if any(keyword in error_lower for keyword in self.CRITICAL_ERROR_KEYWORDS):
                # Verificar que no sea un error no crítico
                if not any(keyword in error_lower for keyword in self.NON_CRITICAL_KEYWORDS):
                    critical.append(error)
        return critical
    
    def has_critical_errors(self) -> bool:
        """
        Verifica si hay errores críticos
        
        Returns:
            True si hay errores críticos, False en caso contrario
        """
        return len(self.get_critical_errors()) > 0
    
    def clear_errors(self):
        """
        Limpia la lista de errores
        """
        self.errors.clear()
    
    def get_error_summary(self) -> str:
        """
        Obtiene un resumen de los errores
        
        Returns:
            Resumen de errores
        """
        critical = self.get_critical_errors()
        if not critical:
            return "No hay errores críticos"
        
        return f"Errores críticos encontrados: {len(critical)}\n" + "\n".join(f"  - {e}" for e in critical[:5])

