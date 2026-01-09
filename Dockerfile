# Dockerfile para AWS Fargate - QA Automation
# Optimizado para ejecutar pruebas automatizadas con Playwright

FROM python:3.9-slim

# Metadatos
LABEL maintainer="iM-PROVE QA Team"
LABEL description="QA Automation Container for Platform and Backoffice Testing"

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# Instalar dependencias del sistema para Playwright
RUN apt-get update && apt-get install -y \
    # Dependencias básicas
    wget \
    gnupg \
    ca-certificates \
    # Dependencias de Playwright/Firefox
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libasound2 \
    libpango-1.0-0 \
    libcairo2 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libdbus-1-3 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrender1 \
    libxtst6 \
    libxss1 \
    libgconf-2-4 \
    # Limpieza
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements primero (para cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Instalar navegadores de Playwright (solo Firefox para ahorrar espacio)
RUN playwright install firefox && \
    playwright install-deps firefox

# Copiar código de la aplicación
COPY . .

# Crear directorios necesarios
RUN mkdir -p reports/screenshots && \
    mkdir -p logs

# Script de entrada
COPY scripts/docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Usuario no-root para seguridad
RUN useradd -m -u 1000 qauser && \
    chown -R qauser:qauser /app
USER qauser

# Punto de entrada
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]

# Comando por defecto (puede ser sobrescrito)
CMD ["help"]

