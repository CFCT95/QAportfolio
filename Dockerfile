FROM python:3.9-slim-bookworm

# Metadatos
LABEL maintainer="iM-PROVE QA Team"
LABEL description="QA Automation Container for Platform and Backoffice Testing"

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    # Playwright instala los binarios en /ms-playwright dentro del contenedor
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    # Usar Chromium (Firefox no está instalado en esta imagen)
    BROWSER=chromium \
    # HEADLESS siempre true en Fargate (sin display)
    HEADLESS=true \
    # Entorno por defecto: qa
    ENVIRONMENT=qa \
    # CI=1 deshabilita animaciones / spinners de algunos frameworks
    CI=1

# Instalar dependencias del sistema para Chromium (Playwright --with-deps instala la mayoría,
# pero incluimos explícitamente las críticas para python:3.9-slim / Debian Bookworm)
RUN apt-get clean && \
    apt-get update --fix-missing && \
    apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    ca-certificates \
    curl \
    # Dependencias Chromium (Playwright --with-deps cubre la mayoría; esto es safety-net)
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libdbus-1-3 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libasound2 \
    libpango-1.0-0 \
    libcairo2 \
    libatspi2.0-0 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxcursor1 \
    libxext6 \
    libxi6 \
    libxrender1 \
    libxtst6 \
    libxss1 \
    libglib2.0-0 \
    libexpat1 \
    # Limpieza
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements primero (para cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Las dependencias de sistema de Chromium se instalan explícitamente via apt-get
# (bloque anterior). Solo se instala el binario del browser aquí.
RUN playwright install chromium

# Copiar código de la aplicación
COPY . .

# Crear directorios necesarios para evidencias y logs
RUN mkdir -p evidencias/IMPR-1057/profesor/sistema \
    && mkdir -p reports/screenshots \
    && mkdir -p logs

# Asegurar permisos de ejecución en todos los scripts del proyecto
RUN find /app/scripts -name "*.sh" -exec chmod +x {} \; && \
    find /app -maxdepth 1 -name "*.sh" -exec chmod +x {} \;

# Ejecutar como root en Fargate: containerd falla al montar el overlay
# con usuarios no-root ("no users found" en mount callback).
# Para QA automation con Playwright --no-sandbox, root es necesario y seguro.

# ─────────────────────────────────────────────────────────────────────────────
# EJECUCIÓN EN FARGATE
# ─────────────────────────────────────────────────────────────────────────────
# Variables que DEBEN pasarse como secretos en la task definition de ECS:
#   PASSWORD_CRISTIAN  — contraseña del usuario de QA para auto-login
#
# El script ejecutar_IMPR-1057.sh detecta si no hay auth.json y deja que el
# test haga el login automático usando PASSWORD_CRISTIAN + HEADLESS=true.
# No es necesario correr RUN_ME_FIRST.sh en Fargate.
# ─────────────────────────────────────────────────────────────────────────────
ENTRYPOINT ["/bin/bash", "-c", "cd /app && exec ./scripts/ejecutar_IMPR-1057.sh \"$@\"", "--"]
CMD []