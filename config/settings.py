"""
Configuración de ambientes y settings para las pruebas automatizadas
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde archivo .env (si existe)
load_dotenv()

# Nombre del Release (para organizar evidencias y screenshots)
# Se puede sobrescribir con variable de entorno RELEASE_NAME
RELEASE_NAME = os.getenv("RELEASE_NAME", "Release_11_Diciembre_2025")

# Nombre de la ejecución (para organizar evidencias por ejecución)
# Se puede sobrescribir con variable de entorno EJECUCION_NAME
EJECUCION_NAME = os.getenv("EJECUCION_NAME", "prueba#1")

# URLs de la plataforma
BASE_URL = os.getenv("BASE_URL", "https://pru-platform.edu21-improve.com")
LOGIN_URL = f"{BASE_URL}/login"

# URLs de producción (PRO)
PLATFORM_URL_PRO = os.getenv("PLATFORM_URL_PRO", "https://platform.edu21-improve.com")
BACKOFFICE_URL_PRO = os.getenv("BACKOFFICE_URL_PRO", "https://backoffice.edu21-improve.com")
PLATFORM_LOGIN_URL_PRO = f"{PLATFORM_URL_PRO}/login"
BACKOFFICE_LOGIN_URL_PRO = f"{BACKOFFICE_URL_PRO}/login"

# URLs de QA
PLATFORM_URL_QA = os.getenv("PLATFORM_URL_QA", "http://qa-platform.edu21-improve.com")
BACKOFFICE_URL_QA = os.getenv("BACKOFFICE_URL_QA", "http://qa-backoffice.edu21-improve.com")
PLATFORM_LOGIN_URL_QA = f"{PLATFORM_URL_QA}/login"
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

# Credenciales de producción separadas por ambiente

# Usuarios para BACKOFFICE
# Usuarios para BACKOFFICE (PRO)
# Solo cristian para Backoffice
PROD_USERS_BACKOFFICE = {
    "cristian": {
        "username": os.getenv("PROD_USER_CRISTIAN", "ccastanot@clb.improvecolombia.com"),
        "password": os.getenv("PROD_PASS_CRISTIAN", "2yp2VoVsxKv6JX")
    }
}

# Usuarios para PLATFORM (PRO)
# Solo ccastanot@clb.improvecolombia.com para Platform
PROD_USERS_PLATFORM = {
    "cristian": {
        "username": os.getenv("PROD_USER_CRISTIAN_PLATFORM", "ccastanot@clb.improvecolombia.com"),
        "password": os.getenv("PROD_PASS_CRISTIAN_PLATFORM", "2yp2VoVsxKv6JX")
    }
}

# Usuarios para QA (pueden ser diferentes o los mismos)
# Solo cristian para Backoffice en QA
QA_USERS_BACKOFFICE = {
    "cristian": {
        "username": os.getenv("QA_USER_CRISTIAN", os.getenv("PROD_USER_CRISTIAN", "ccastanot@clb.improvecolombia.com")),
        "password": os.getenv("QA_PASS_CRISTIAN", os.getenv("PROD_PASS_CRISTIAN", "2yp2VoVsxKv6JX"))
    }
}

QA_USERS_PLATFORM = {
    "cristian": {
        "username": os.getenv("QA_USER_CRISTIAN_PLATFORM", "cristian.profesor"),
        "password": os.getenv("QA_PASS_CRISTIAN_PLATFORM", "Improve01")
    },
    "gestor": {
        "username": os.getenv("QA_USER_GESTOR_PLATFORM", "gestor.qa"),
        "password": os.getenv("QA_PASS_GESTOR_PLATFORM", "PASSWORD_GESTOR")
    },
    "rector": {
        "username": os.getenv("QA_USER_RECTOR_PLATFORM", "rector.qa"),
        "password": os.getenv("QA_PASS_RECTOR_PLATFORM", "PASSWORD_RECTOR")
    },
    "rector_torres": {
        "username": os.getenv("QA_USER_RECTOR_TORRES_PLATFORM", "cristian.torres.rector"),
        "password": os.getenv("QA_PASS_RECTOR_TORRES_PLATFORM", "Improve01")
    },
    "coordinador_torres": {
        "username": os.getenv("QA_USER_COORDINADOR_TORRES_PLATFORM", "cristian.torres.coordinador"),
        "password": os.getenv("QA_PASS_COORDINADOR_TORRES_PLATFORM", "Improve01")
    }
}

# Mantener PROD_USERS para compatibilidad con código existente (usa usuarios de Backoffice)
PROD_USERS = PROD_USERS_BACKOFFICE

# Configuración del navegador
# Firefox configurado como navegador por defecto para mejor estabilidad en macOS
BROWSER = os.getenv("BROWSER", "firefox")  # firefox (recomendado), chromium, webkit
HEADLESS = os.getenv("HEADLESS", "True").lower() == "true"
TIMEOUT = int(os.getenv("TIMEOUT", "30000"))  # Timeout en milisegundos

# Configuración de esperas
IMPLICIT_WAIT = int(os.getenv("IMPLICIT_WAIT", "10"))  # segundos
EXPLICIT_WAIT = int(os.getenv("EXPLICIT_WAIT", "30"))  # segundos

# Timeouts para esperas cortas (en milisegundos)
SHORT_WAIT = 1000  # 1 segundo - para esperas cortas después de acciones
MEDIUM_WAIT = 2000  # 2 segundos - para esperas medias
LONG_WAIT = 3000  # 3 segundos - para esperas largas
SCREENSHOT_WAIT = 1000  # 1 segundo - espera antes de tomar screenshot

# Rutas de la aplicación
REPORTS_PATH = "/reports/teacher/factor/profesor"
CONTENT_PATH = "/content"
PROGRESS_PATH = "/reports/progress"

# URLs de reportes en producción
REPORTS_URLS = {
    "main": f"{PLATFORM_URL}/reports/teacher/factor/profesor",
    "reinforcement_monitoring": f"{PLATFORM_URL}/reinforcementMonitoring",
    "evaluation_grid": f"{PLATFORM_URL}/reportRejillaEvaluacion",
    "fortalece": f"{PLATFORM_URL}/fortalece",
    "contenidos": f"{PLATFORM_URL}/contenidos",
    "masterclass": f"{PLATFORM_URL}/masterclass",
    "quizzes": f"{PLATFORM_URL}/quizzes"
}

# Calendarios disponibles para pruebas
CALENDARS = {
    "2025_A": "2025 calendario A",
    "2025_B": "2025 Calendario B"
}

# Configuración de reportes
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")

# Directorio base para ejecuciones
EJECUCIONES_DIR = os.path.join(REPORTS_DIR, "ejecuciones")
os.makedirs(EJECUCIONES_DIR, exist_ok=True)

# Directorio para la ejecución actual (prueba#1 por defecto)
EJECUCION_NAME = os.getenv("EJECUCION_NAME", "prueba#1")
EJECUCION_ACTUAL_DIR = os.path.join(EJECUCIONES_DIR, EJECUCION_NAME)
os.makedirs(EJECUCION_ACTUAL_DIR, exist_ok=True)

# Directorio de screenshots dentro de la ejecución actual
SCREENSHOTS_DIR = os.path.join(EJECUCION_ACTUAL_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# Crear directorios base si no existen
os.makedirs(REPORTS_DIR, exist_ok=True)

# Configuración de S3 (opcional)
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
S3_REGION = os.getenv("S3_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
UPLOAD_TO_S3 = os.getenv("UPLOAD_TO_S3", "false").lower() == "true"

