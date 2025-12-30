"""
Utilidades para validar respuestas HTTP y status codes
Mejora para detectar errores del servidor (500, 404, etc.)
"""
from playwright.sync_api import Page, Response
from typing import List, Dict, Optional


class NetworkValidator:
    """
    Validador de respuestas HTTP y status codes
    Captura y valida todas las respuestas de red durante la ejecución de pruebas
    """
    
    def __init__(self, page: Page):
        self.page = page
        self.responses: List[Dict] = []
        self.failed_responses: List[Dict] = []
        self.network_errors: List[str] = []
        
        # Configurar listeners
        self._setup_listeners()
    
    def _setup_listeners(self):
        """Configura listeners para capturar respuestas HTTP y errores de red"""
        
        # Listener para respuestas HTTP
        def handle_response(response: Response):
            """Captura cada respuesta HTTP"""
            try:
                status = response.status
                url = response.url
                method = response.request.method
                
                response_data = {
                    "url": url,
                    "status": status,
                    "method": method,
                    "status_text": response.status_text,
                    "headers": dict(response.headers),
                }
                
                self.responses.append(response_data)
                
                # Identificar respuestas fallidas
                if status >= 400:
                    self.failed_responses.append(response_data)
                    
            except Exception as e:
                # Si hay error al procesar la respuesta, registrar pero no fallar
                self.network_errors.append(f"Error al procesar respuesta: {str(e)}")
        
        # Listener para errores de red
        def handle_request_failed(request):
            """Captura errores de red (timeouts, conexiones fallidas, etc.)"""
            try:
                error_info = {
                    "url": request.url,
                    "method": request.method,
                    "failure": request.failure.text if request.failure else "Unknown error"
                }
                self.network_errors.append(
                    f"Request failed: {request.method} {request.url} - {error_info['failure']}"
                )
            except Exception:
                pass
        
        # Registrar listeners
        self.page.on("response", handle_response)
        self.page.on("requestfailed", handle_request_failed)
    
    def get_failed_responses(self, min_status: int = 400) -> List[Dict]:
        """
        Obtiene todas las respuestas con status code >= min_status
        
        Args:
            min_status: Status code mínimo para considerar como fallo (default: 400)
        
        Returns:
            Lista de respuestas fallidas
        """
        return [r for r in self.responses if r["status"] >= min_status]
    
    def get_critical_errors(self) -> List[Dict]:
        """
        Obtiene errores críticos del servidor (500, 503, 502, etc.)
        
        Returns:
            Lista de errores críticos del servidor
        """
        critical_statuses = [500, 502, 503, 504]
        return [r for r in self.responses if r["status"] in critical_statuses]
    
    def get_not_found_errors(self) -> List[Dict]:
        """
        Obtiene recursos no encontrados (404)
        
        Returns:
            Lista de recursos con 404
        """
        return [r for r in self.responses if r["status"] == 404]
    
    def get_authentication_errors(self) -> List[Dict]:
        """
        Obtiene errores de autenticación (401, 403)
        
        Returns:
            Lista de errores de autenticación
        """
        auth_statuses = [401, 403]
        return [r for r in self.responses if r["status"] in auth_statuses]
    
    def get_all_errors(self) -> Dict:
        """
        Obtiene todos los errores categorizados
        
        Returns:
            Diccionario con errores categorizados
        """
        return {
            "critical": self.get_critical_errors(),
            "not_found": self.get_not_found_errors(),
            "authentication": self.get_authentication_errors(),
            "all_failed": self.get_failed_responses(),
            "network_errors": self.network_errors,
            "total_responses": len(self.responses),
            "total_failed": len(self.failed_responses),
        }
    
    def assert_no_critical_errors(self, ignore_urls: Optional[List[str]] = None):
        """
        Verifica que no hay errores críticos del servidor
        
        Args:
            ignore_urls: Lista de URLs a ignorar (ej: recursos externos que pueden fallar)
        
        Raises:
            AssertionError: Si hay errores críticos
        """
        ignore_urls = ignore_urls or []
        
        critical = self.get_critical_errors()
        # Filtrar URLs ignoradas
        critical = [e for e in critical if not any(ignore in e["url"] for ignore in ignore_urls)]
        
        if critical:
            error_details = "\n".join([
                f"  - {e['method']} {e['url']}: {e['status']} {e['status_text']}"
                for e in critical
            ])
            raise AssertionError(
                f"Se encontraron {len(critical)} errores críticos del servidor:\n{error_details}"
            )
    
    def assert_no_failed_responses(self, min_status: int = 400, ignore_urls: Optional[List[str]] = None):
        """
        Verifica que no hay respuestas fallidas
        
        Args:
            min_status: Status code mínimo para considerar como fallo
            ignore_urls: Lista de URLs a ignorar
        
        Raises:
            AssertionError: Si hay respuestas fallidas
        """
        ignore_urls = ignore_urls or []
        
        failed = self.get_failed_responses(min_status=min_status)
        # Filtrar URLs ignoradas
        failed = [e for e in failed if not any(ignore in e["url"] for e in ignore_urls)]
        
        if failed:
            error_details = "\n".join([
                f"  - {e['method']} {e['url']}: {e['status']} {e['status_text']}"
                for e in failed
            ])
            raise AssertionError(
                f"Se encontraron {len(failed)} respuestas fallidas (status >= {min_status}):\n{error_details}"
            )
    
    def get_summary(self) -> str:
        """
        Obtiene un resumen de todas las respuestas y errores
        
        Returns:
            String con resumen formateado
        """
        errors = self.get_all_errors()
        
        summary = f"""
═══════════════════════════════════════════════════════════
RESUMEN DE VALIDACIÓN HTTP
═══════════════════════════════════════════════════════════
Total de respuestas HTTP: {errors['total_responses']}
Total de respuestas fallidas: {errors['total_failed']}

Errores Críticos del Servidor (500, 502, 503, 504): {len(errors['critical'])}
Errores de Autenticación (401, 403): {len(errors['authentication'])}
Recursos No Encontrados (404): {len(errors['not_found'])}
Errores de Red: {len(errors['network_errors'])}
"""
        
        if errors['critical']:
            summary += "\n⚠️  ERRORES CRÍTICOS DEL SERVIDOR:\n"
            for e in errors['critical']:
                summary += f"  - {e['method']} {e['url']}: {e['status']} {e['status_text']}\n"
        
        if errors['authentication']:
            summary += "\n🔐 ERRORES DE AUTENTICACIÓN:\n"
            for e in errors['authentication']:
                summary += f"  - {e['method']} {e['url']}: {e['status']} {e['status_text']}\n"
        
        if errors['not_found']:
            summary += "\n❌ RECURSOS NO ENCONTRADOS (404):\n"
            for e in errors['not_found'][:10]:  # Limitar a 10 para no saturar
                summary += f"  - {e['method']} {e['url']}\n"
            if len(errors['not_found']) > 10:
                summary += f"  ... y {len(errors['not_found']) - 10} más\n"
        
        if errors['network_errors']:
            summary += "\n🌐 ERRORES DE RED:\n"
            for e in errors['network_errors'][:5]:  # Limitar a 5
                summary += f"  - {e}\n"
            if len(errors['network_errors']) > 5:
                summary += f"  ... y {len(errors['network_errors']) - 5} más\n"
        
        summary += "═══════════════════════════════════════════════════════════\n"
        
        return summary

