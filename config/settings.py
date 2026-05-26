"""
Configuración de ambientes y settings para las pruebas automatizadas
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env (si existe)
load_dotenv()

# Nombre del Release (para organizar evidencias y screenshots)
# Se puede sobrescribir con variable de entorno RELEASE_NAME
from datetime import datetime
CURRENT_YEAR = datetime.now().year
RELEASE_NAME = os.getenv("RELEASE_NAME", f"Release_11_Diciembre_{CURRENT_YEAR}")

# Nombre de la ejecución (para organizar evidencias por ejecución)
# Sobrescribir con variable de entorno EJECUCION_NAME. IMPR-1057 usa evidencias/IMPR-1057/profesor/
EJECUCION_NAME = os.getenv("EJECUCION_NAME", "IMPR-1057")

# URLs de la plataforma
BASE_URL = os.getenv("BASE_URL", "https://pru-platform.edu21-improve.com")
LOGIN_URL = f"{BASE_URL}/login"

# URLs de producción (PRO)
PLATFORM_URL_PRO = os.getenv("PLATFORM_URL_PRO", "https://platform.edu21-improve.com")
BACKOFFICE_URL_PRO = os.getenv("BACKOFFICE_URL_PRO", "https://backoffice.edu21-improve.com")
PLATFORM_LOGIN_URL_PRO = f"{PLATFORM_URL_PRO}/login"
BACKOFFICE_LOGIN_URL_PRO = f"{BACKOFFICE_URL_PRO}/login"

# URLs de QA (login correcto: https://qa-platform.edu21-improve.com/login)
PLATFORM_URL_QA = os.getenv("PLATFORM_URL_QA", "https://qa-platform.edu21-improve.com")
BACKOFFICE_URL_QA = os.getenv("BACKOFFICE_URL_QA", "https://qa-backoffice.edu21-improve.com")
PLATFORM_LOGIN_URL_QA = f"{PLATFORM_URL_QA.rstrip('/')}/login"
BACKOFFICE_LOGIN_URL_QA = f"{BACKOFFICE_URL_QA}/login"

# URLs por defecto (mantener compatibilidad con código existente)
PLATFORM_URL = PLATFORM_URL_PRO
BACKOFFICE_URL = BACKOFFICE_URL_PRO
PLATFORM_LOGIN_URL = PLATFORM_LOGIN_URL_PRO
BACKOFFICE_LOGIN_URL = BACKOFFICE_LOGIN_URL_PRO

# Función para obtener URLs según el ambiente
def get_environment_urls(env: str = "pro"):
    """
    Obtiene las URLs según el ambiente especificado
    
    Args:
        env: Ambiente ('pro' o 'qa')
    
    Returns:
        Diccionario con todas las URLs del ambiente
    """
    if env.lower() == "qa":
        platform_url = PLATFORM_URL_QA
        backoffice_url = BACKOFFICE_URL_QA
        platform_login_url = PLATFORM_LOGIN_URL_QA
        backoffice_login_url = BACKOFFICE_LOGIN_URL_QA
    else:  # pro por defecto
        platform_url = PLATFORM_URL_PRO
        backoffice_url = BACKOFFICE_URL_PRO
        platform_login_url = PLATFORM_LOGIN_URL_PRO
        backoffice_login_url = BACKOFFICE_LOGIN_URL_PRO
    
    return {
        "platform_url": platform_url,
        "backoffice_url": backoffice_url,
        "platform_login_url": platform_login_url,
        "backoffice_login_url": backoffice_login_url,
        "backoffice_urls": {
            "schools": f"{backoffice_url}/MaintainerSchools",
            "schedules": f"{backoffice_url}/MaintainerSchedules",
            "users": f"{backoffice_url}/MaintainerUsers",
            "evaluations": f"{backoffice_url}/MaintainerEvaluations",
            "evaluations_order": f"{backoffice_url}/MaintainerEvaluationsOrder",
            "contexts": f"{backoffice_url}/MaintainerContexts",
            "items": f"{backoffice_url}/MaintainerItems"
        },
        "reports_urls": {
            "main": f"{platform_url}/reports/teacher/factor/profesor",
            "reinforcement_monitoring": f"{platform_url}/reinforcementMonitoring",
            "evaluation_grid": f"{platform_url}/reportRejillaEvaluacion",
            "progreso_contenidos": f"{platform_url}/reportProgresoContenidos",
            "fortalece": f"{platform_url}/fortalece",
            "contenidos": f"{platform_url}/contenidos",
            "masterclass": f"{platform_url}/masterclass",
            "quizzes": f"{platform_url}/quizzes"
        }
    }

# URLs de secciones de Backoffice (compatibilidad - usa PRO por defecto)
BACKOFFICE_URLS = {
    "schools": f"{BACKOFFICE_URL}/MaintainerSchools",
    "schedules": f"{BACKOFFICE_URL}/MaintainerSchedules",
    "users": f"{BACKOFFICE_URL}/MaintainerUsers",
    "evaluations": f"{BACKOFFICE_URL}/MaintainerEvaluations",
    "evaluations_order": f"{BACKOFFICE_URL}/MaintainerEvaluationsOrder",
    "contexts": f"{BACKOFFICE_URL}/MaintainerContexts",
    "items": f"{BACKOFFICE_URL}/MaintainerItems"
}

# Credenciales (se recomienda usar variables de entorno)
USERNAME = os.getenv("USERNAME", "tu_usuario_aqui")
PASSWORD = os.getenv("PASSWORD", "tu_contraseña_aqui")

# Configuración de usuarios para QA Platform
QA_USERS_PLATFORM = {
    "cristian": {
        "username": "cristian.profesor",
        "password": os.getenv("PASSWORD_CRISTIAN", "Improve01"),
        "role": "Profesor"
    },
    "rector_torres": {
        "username": "cristian.torres.rector",
        "password": os.getenv("PASSWORD_RECTOR_TORRES", "Improve01"),
        "role": "Rector"
    },
    "coordinador_torres": {
        "username": "cristian.torres.coordinador",
        "password": os.getenv("PASSWORD_COORDINADOR_TORRES", "Improve01"),
        "role": "Coordinador"
    },
    "cristian_alumno": {
        "username": "cristian.torres.alumno.pru",
        "password": os.getenv("PASSWORD_CRISTIAN_ALUMNO", "Improve01"),
        "role": "Alumno"
    }
}

# Nombre de carpeta para evidencias por user_key (más fácil de identificar)
# cristian → profesor, coordinador_torres → coordinador, rector_torres → rector, cristian_alumno → alumno
USER_KEY_TO_FOLDER_NAME = {
    "cristian": "profesor",
    "cristian_torres": "profesor",
    "rector_torres": "rector",
    "coordinador_torres": "coordinador",
    "cristian_alumno": "alumno",
}


def get_screenshot_folder_name(user_key: str) -> str:
    """
    Devuelve el nombre de carpeta para evidencias según el user_key.
    Así las carpetas se llaman profesor, coordinador, rector en lugar del key interno.
    """
    if not user_key:
        return ""
    key = user_key.strip()
    return USER_KEY_TO_FOLDER_NAME.get(key, key.replace(" ", "_")[:50])

# Configuración de usuarios para Backoffice (si se necesita en el futuro)
BACKOFFICE_USERS = {
    "admin": {
        "username": os.getenv("BACKOFFICE_USERNAME", "admin"),
        "password": os.getenv("BACKOFFICE_PASSWORD", "password"),
        "role": "Administrador"
    }
}

# Usuarios por ambiente para fixture env_users (conftest)
PROD_USERS_PLATFORM = QA_USERS_PLATFORM
PROD_USERS_BACKOFFICE = {
    "cristian": {
        "username": os.getenv("BACKOFFICE_USERNAME", "admin"),
        "password": os.getenv("BACKOFFICE_PASSWORD", "password"),
        "role": "Administrador"
    }
}
QA_USERS_BACKOFFICE = PROD_USERS_BACKOFFICE

# Configuración del navegador (Firefox por defecto)
BROWSER = os.getenv("BROWSER", "firefox").lower().strip() or "firefox"
HEADLESS = os.getenv("HEADLESS", "True").lower() == "true"

# Timeouts (en milisegundos)
TIMEOUT = int(os.getenv("TIMEOUT", "30000"))
SHORT_WAIT = int(os.getenv("SHORT_WAIT", "2000"))
MEDIUM_WAIT = int(os.getenv("MEDIUM_WAIT", "5000"))
LONG_WAIT = int(os.getenv("LONG_WAIT", "10000"))
SCREENSHOT_WAIT = int(os.getenv("SCREENSHOT_WAIT", "3000"))
# Timeouts para smoke/test largos (navegación, esperas de carga)
TIMEOUT_MEDIUM = int(os.getenv("TIMEOUT_MEDIUM", "15000"))   # 15 s
TIMEOUT_LONG = int(os.getenv("TIMEOUT_LONG", "30000"))       # 30 s

# Rutas de reportes (QA puede usar /misc/ según la app)
REPORTS_PATH = "/reports/teacher/factor/profesor"
REPORTS_PATH_QA = os.getenv("REPORTS_PATH_QA", "/misc/reports/teacher/factor/profesor")

# URLs de reportes (con compatibilidad para QA que usa /misc/)
REPORTS_URLS = {
    "test_results": "/misc/reports/teacher/factor/profesor",
    "content_progress": "/misc/reports/teacher/factor/profesor",
    "evaluation_grid": "/misc/reports/teacher/factor/profesor"
}

# Calendarios disponibles (se detectan dinámicamente)
CALENDARS = []

# Configuración de evidencias (nueva estructura)
EVIDENCIAS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "evidencias")
os.makedirs(EVIDENCIAS_DIR, exist_ok=True)

# Directorio para la ejecución actual
EJECUCION_ACTUAL_DIR = os.path.join(EVIDENCIAS_DIR, EJECUCION_NAME)
os.makedirs(EJECUCION_ACTUAL_DIR, exist_ok=True)

# Directorio de screenshots dentro de la ejecución actual
# IMPR-1057 no usa esta subcarpeta: sus evidencias van a profesor/sistema y profesor/[ciclo]
SCREENSHOTS_DIR = os.path.join(EJECUCION_ACTUAL_DIR, "screenshots")
if EJECUCION_NAME != "IMPR-1057":
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# Directorio para fallos
FALLOS_DIR = os.path.join(EJECUCION_ACTUAL_DIR, "fallos")
os.makedirs(FALLOS_DIR, exist_ok=True)

# Ticket IMPR-1057: Evidencias docente (Reporte Académico + Reporte de Rejillas)
# Ruta: evidencias/IMPR-1057/profesor/[ciclo]/reporte_academico | reporte_rejillas | progreso_contenidos | prueba_resultado
IMPR_1057_EVIDENCE_BASE = os.path.join(EVIDENCIAS_DIR, "IMPR-1057")
os.makedirs(IMPR_1057_EVIDENCE_BASE, exist_ok=True)
os.makedirs(os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor"), exist_ok=True)
os.makedirs(os.path.join(IMPR_1057_EVIDENCE_BASE, "profesor", "sistema"), exist_ok=True)
# Sesión guardada para bypass de login (evitar CAPTCHA en ejecuciones siguientes)
AUTH_STATE_PATH = os.path.join(IMPR_1057_EVIDENCE_BASE, "auth.json")

# Reportes HTML: solo bajo evidencias/[EJECUCION_NAME]/ (no se crea carpeta reports/ en raíz)
REPORTS_DIR = os.path.join(EVIDENCIAS_DIR, EJECUCION_NAME)
EJECUCIONES_DIR = REPORTS_DIR

# Configuración de S3 (opcional)
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
S3_REGION = os.getenv("S3_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
