#!/usr/bin/env bash
# =============================================================================
# renovar_auth_fargate.sh
#
# Renueva la sesión de QA (auth.json) y registra una nueva task definition en
# AWS Fargate con la sesión actualizada inyectada como variable de entorno.
#
# Por qué existe este script:
#   - Fargate corre en modo headless. reCAPTCHA v3 bloquea el login headless.
#   - La solución es generar auth.json localmente (Chrome headed, sin reCAPTCHA)
#     y pasarlo al contenedor como AUTH_JSON_GZ_B64 (gzip + base64).
#   - auth.json caduca aprox. cada 1 hora (sesión Django del servidor).
#   - Hay que ejecutar este script cada vez que se quiera lanzar pruebas en Fargate.
#
# Requisitos previos:
#   1. Python 3 + venv instalado en .venv/ (o venv/)
#   2. AWS CLI configurado: aws configure
#   3. Playwright instalado en el venv: pip install playwright && playwright install chromium
#   4. Chrome del sistema instalado (macOS: /Applications/Google Chrome.app)
#
# Uso:
#   chmod +x scripts/renovar_auth_fargate.sh
#   ./scripts/renovar_auth_fargate.sh
#
# Variables de entorno opcionales:
#   ECS_CLUSTER      — nombre del cluster (default: cluster-improve-automation-dev)
#   ECS_SUBNET       — subnet ID (default: subnet-0e45a22a2a4f5ffff)
#   ECS_SG           — security group ID (default: sg-00918dd33dc085dc2)
#   ECR_IMAGE        — imagen Docker completa (default: ver abajo)
#   AWS_REGION       — región AWS (default: us-east-1)
#   RUN_TASK         — si se define, lanza la task automáticamente tras registrar
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

# ─── Cargar .env si existe (contraseñas y variables locales) ─────────────────
if [ -f "$ROOT_DIR/.env" ]; then
    # set -a exporta automáticamente cada variable del .env, soportando URLs con '&'
    set -a
    # shellcheck disable=SC1090
    source "$ROOT_DIR/.env" 2>/dev/null || true
    set +a
fi

# ─── Configuración ────────────────────────────────────────────────────────────
AWS_REGION="${AWS_REGION:-us-east-1}"
ACCOUNT_ID="475274912371"
ECR_IMAGE="${ECR_IMAGE:-${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/automation-improve-dev:2.0.7}"
ECS_CLUSTER="${ECS_CLUSTER:-cluster-improve-automation-dev}"
ECS_FAMILY="improve-automation-app"
ECS_SUBNET="${ECS_SUBNET:-subnet-0e45a22a2a4f5ffff}"
ECS_SG="${ECS_SG:-sg-00918dd33dc085dc2}"
EXECUTION_ROLE="arn:aws:iam::${ACCOUNT_ID}:role/improve-automation-AutomationImproveExecutionRole-hoRWEyyxx6oZ"
TASK_ROLE="arn:aws:iam::${ACCOUNT_ID}:role/improve-automation-TaskRole"
AUTH_MAX_AGE_SEC=3600

# ─── Ambiente: qa (default) o pre ─────────────────────────────────────────────
DEPLOY_ENV="${DEPLOY_ENV:-qa}"
if [ "$DEPLOY_ENV" = "pre" ]; then
    AUTH_FILE="auth-pre.json"
    DEPLOY_PASSWORD="${PASSWORD_CRISTIAN_PRE:-${PASSWORD_CRISTIAN:-}}"
    CONTAINER_ENV="pre"
    EXECUTION_NAME="IMPR-1133"
elif [ "$DEPLOY_ENV" = "pru" ]; then
    echo "[WARN] DEPLOY_ENV=pru está deprecado para IMPR-1133; se usará PRE."
    DEPLOY_ENV="pre"
    AUTH_FILE="auth-pre.json"
    DEPLOY_PASSWORD="${PASSWORD_CRISTIAN_PRE:-${PASSWORD_CRISTIAN:-}}"
    CONTAINER_ENV="pre"
    EXECUTION_NAME="IMPR-1133"
else
    AUTH_FILE="auth.json"
    DEPLOY_PASSWORD="${PASSWORD_CRISTIAN:-}"
    CONTAINER_ENV="qa"
    EXECUTION_NAME="IMPR-1057"
fi

# ─── Colores ──────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()    { echo -e "${CYAN}[INFO]${NC} $*"; }
success() { echo -e "${GREEN}[OK]${NC}   $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()   { echo -e "${RED}[ERROR]${NC} $*" >&2; }

echo ""
echo "================================================================"
echo "  Renovar auth.json → Registrar task definition en Fargate"
echo "  Ambiente: $(echo "$DEPLOY_ENV" | tr '[:lower:]' '[:upper:]')"
echo "================================================================"
echo ""

# ─── Paso 1: Localizar Python del venv ───────────────────────────────────────
info "Paso 1/5 — Localizando Python del venv..."
PYTHON=""
for candidate in ".venv/bin/python3" "venv/bin/python3" ".venv/bin/python" "venv/bin/python"; do
    if [ -x "$ROOT_DIR/$candidate" ]; then
        PYTHON="$ROOT_DIR/$candidate"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    error "No se encontró venv. Ejecuta primero: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"
    exit 1
fi
success "Python: $PYTHON"

# ─── Paso 2: Verificar si auth.json está vigente ─────────────────────────────
info "Paso 2/5 — Verificando vigencia de auth.json..."
NEED_REGEN=1
if [ -f "$AUTH_FILE" ]; then
    MTIME=$(stat -f %m "$AUTH_FILE" 2>/dev/null || stat -c %Y "$AUTH_FILE" 2>/dev/null || echo 0)
    AGE=$(( $(date +%s) - MTIME ))
    if [ "$AGE" -lt "$AUTH_MAX_AGE_SEC" ]; then
        MINS=$(( AGE / 60 ))
        success "auth.json tiene ${MINS} min de antigüedad — sigue vigente (límite: 60 min)."
        NEED_REGEN=0
    else
        MINS=$(( AGE / 60 ))
        warn "auth.json tiene ${MINS} min — EXPIRADO. Se regenerará."
    fi
else
    warn "auth.json no existe. Se generará ahora."
fi

if [ "$NEED_REGEN" -eq 1 ]; then
    info "Generando auth.json con Chrome headed (evita reCAPTCHA)..."
    echo ""
    echo "  IMPORTANTE: Se abrirá Chrome. Si aparece el formulario de login,"
    echo "  el script lo completará automáticamente. No cierres la ventana."
    echo ""
    if ! BROWSER=firefox DEPLOY_ENV="$DEPLOY_ENV" AUTH_OUTPUT_PATH="$AUTH_FILE" \
        "$PYTHON" scripts/setup_session.py; then
        error "setup_session.py falló. Revisa la contraseña (PASSWORD_CRISTIAN / PASSWORD_CRISTIAN_PRE)."
        exit 1
    fi
    if [ ! -f "$AUTH_FILE" ]; then
        error "auth.json no fue generado. Revisa los logs de setup_session.py."
        exit 1
    fi
    success "auth.json generado: $AUTH_FILE"
fi

# ─── Paso 3: Comprimir y codificar auth.json en base64 ───────────────────────
info "Paso 3/5 — Comprimiendo auth.json (gzip + base64)..."
AUTH_GZ_B64=$(gzip -c "$AUTH_FILE" | base64 | tr -d '\n')
AUTH_SIZE=${#AUTH_GZ_B64}
if [ "$AUTH_SIZE" -gt 8192 ]; then
    error "auth.json comprimido supera el límite de ECS env vars (${AUTH_SIZE} > 8192 chars)."
    exit 1
fi
success "Tamaño comprimido: ${AUTH_SIZE} chars (límite ECS: 8192)"

# ─── Paso 4: Generar y registrar task definition ─────────────────────────────
# Validar que la contraseña esté disponible
if [ -z "${DEPLOY_PASSWORD:-}" ]; then
    if [ "$DEPLOY_ENV" = "pre" ]; then
        error "Variable PASSWORD_CRISTIAN_PRE no definida."
        error "Agrégala a .env o expórtala: export PASSWORD_CRISTIAN_PRE=tu_contraseña"
    else
        error "Variable PASSWORD_CRISTIAN no definida."
        error "Agrégala a .env o expórtala: export PASSWORD_CRISTIAN=tu_contraseña"
    fi
    exit 1
fi

info "Paso 4/5 — Registrando nueva task definition en ECS..."

STARTUP_CMD="find /app/scripts -name '*.sh' -exec chmod +x {} \\; 2>/dev/null; find /app -maxdepth 1 -name '*.sh' -exec chmod +x {} \\; 2>/dev/null; if [ -n \"\${AUTH_JSON_GZ_B64:-}\" ]; then mkdir -p /app/evidencias/IMPR-1057 && echo \"\$AUTH_JSON_GZ_B64\" | base64 -d | gunzip > /app/evidencias/IMPR-1057/auth.json && cp /app/evidencias/IMPR-1057/auth.json /app/evidencias/IMPR-1057/auth-pre.json 2>/dev/null || true && echo '[startup] auth.json/auth-pre.json restaurados desde AUTH_JSON_GZ_B64'; fi; cd /app && exec ./scripts/ejecutar_${EXECUTION_NAME/-/_}.sh"
# Normalizar: IMPR-1133 → ejecutar_IMPR-1133.sh
STARTUP_CMD="${STARTUP_CMD/ejecutar_IMPR_1133/ejecutar_IMPR-1133}"
STARTUP_CMD="${STARTUP_CMD/ejecutar_IMPR_1057/ejecutar_IMPR-1057}"

TASK_DEF_JSON=$("$PYTHON" - <<PYEOF
import json, sys

auth_gz_b64 = """$AUTH_GZ_B64"""
startup_cmd = """$STARTUP_CMD"""

task_def = {
    "family": "$ECS_FAMILY",
    "networkMode": "awsvpc",
    "requiresCompatibilities": ["FARGATE"],
    "cpu": "1024",
    "memory": "2048",
    "executionRoleArn": "$EXECUTION_ROLE",
    "taskRoleArn": "$TASK_ROLE",
    "containerDefinitions": [{
        "name": "app-web",
        "image": "$ECR_IMAGE",
        "essential": True,
        "entryPoint": ["/bin/bash", "-c"],
        "command": [startup_cmd],
        "environment": [
            {"name": "HEADLESS",                "value": "true"},
            {"name": "BROWSER",                 "value": "chromium"},
            {"name": "ENVIRONMENT",             "value": "$CONTAINER_ENV"},
            {"name": "DEPLOY_ENV",              "value": "$DEPLOY_ENV"},
            {"name": "CI",                      "value": "1"},
            {"name": "PLAYWRIGHT_BROWSERS_PATH","value": "/ms-playwright"},
            {"name": "EXECUTION_NAME",          "value": "$EXECUTION_NAME"},
            {"name": "S3_BUCKET_NAME",          "value": "improve-automation-uploads"},
            {"name": "S3_REGION",               "value": "$AWS_REGION"},
            {"name": "PASSWORD_CRISTIAN",       "value": "$DEPLOY_PASSWORD"},
            {"name": "AUTH_JSON_GZ_B64",        "value": auth_gz_b64},
            {"name": "GOOGLE_CHAT_WEBHOOK_URL", "value": "$GOOGLE_CHAT_WEBHOOK_URL"},
        ],
        "logConfiguration": {
            "logDriver": "awslogs",
            "options": {
                "awslogs-group": "/ecs/improve-automation-dev",
                "awslogs-region": "$AWS_REGION",
                "awslogs-stream-prefix": "ecs"
            }
        }
    }]
}

print(json.dumps(task_def))
PYEOF
)

TMPFILE=$(mktemp /tmp/task-def-XXXXXX.json)
echo "$TASK_DEF_JSON" > "$TMPFILE"

REVISION=$(aws ecs register-task-definition \
    --cli-input-json "file://$TMPFILE" \
    --region "$AWS_REGION" \
    --query 'taskDefinition.revision' \
    --output text 2>&1)

rm -f "$TMPFILE"

if ! echo "$REVISION" | grep -qE '^[0-9]+$'; then
    error "Falló el registro de la task definition: $REVISION"
    exit 1
fi
success "Task definition registrada: ${ECS_FAMILY}:${REVISION} (1 vCPU / 2 GB RAM) [$(echo "$DEPLOY_ENV" | tr '[:lower:]' '[:upper:]')]"

# ─── Paso 5: (Opcional) Lanzar la task ───────────────────────────────────────
echo ""
echo "================================================================"
success "Nueva task definition lista: ${ECS_FAMILY}:${REVISION} [$(echo "$DEPLOY_ENV" | tr '[:lower:]' '[:upper:]')]"
echo "================================================================"
echo ""
echo "  Para lanzar la task en Fargate ejecuta:"
echo ""
echo "  aws ecs run-task \\"
echo "    --cluster ${ECS_CLUSTER} \\"
echo "    --task-definition ${ECS_FAMILY}:${REVISION} \\"
echo "    --launch-type FARGATE \\"
echo "    --region ${AWS_REGION} \\"
echo "    --network-configuration 'awsvpcConfiguration={subnets=[\"${ECS_SUBNET}\"],securityGroups=[\"${ECS_SG}\"],assignPublicIp=\"ENABLED\"}'"
echo ""

if [ -n "${RUN_TASK:-}" ]; then
    info "RUN_TASK definido — lanzando task automáticamente..."
    TASK_ARN=$(aws ecs run-task \
        --cluster "$ECS_CLUSTER" \
        --task-definition "${ECS_FAMILY}:${REVISION}" \
        --launch-type FARGATE \
        --region "$AWS_REGION" \
        --network-configuration "awsvpcConfiguration={subnets=[\"${ECS_SUBNET}\"],securityGroups=[\"${ECS_SG}\"],assignPublicIp=\"ENABLED\"}" \
        --query 'tasks[0].taskArn' \
        --output text 2>&1)

    TASK_ID="${TASK_ARN##*/}"
    success "Task lanzada: $TASK_ID"
    echo ""
    echo "  Ver logs en CloudWatch:"
    echo "  aws logs get-log-events \\"
    echo "    --log-group-name /ecs/improve-automation-dev \\"
    echo "    --log-stream-name \"ecs/app-web/${TASK_ID}\" \\"
    echo "    --region ${AWS_REGION} \\"
    echo "    --no-start-from-head --limit 50"
    echo ""
fi
