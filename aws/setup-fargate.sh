#!/bin/bash
# Script para configurar AWS Fargate para QA Automation
# Ejecutar este script una vez para crear todos los recursos necesarios

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}║     🚀 AWS Fargate Setup - QA Automation                ║${NC}"
echo -e "${CYAN}║                                                          ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Variables configurables
AWS_REGION="${AWS_REGION:-us-east-1}"
CLUSTER_NAME="${CLUSTER_NAME:-qa-automation-cluster}"
ECR_REPO_NAME="${ECR_REPO_NAME:-qa-automation}"
S3_BUCKET_NAME="${S3_BUCKET_NAME:-qa-automation-reports}"

# Obtener Account ID
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REPOSITORY_URI="${ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${ECR_REPO_NAME}"

echo -e "${GREEN}Configuración:${NC}"
echo -e "   • Región: ${CYAN}${AWS_REGION}${NC}"
echo -e "   • Cluster: ${CYAN}${CLUSTER_NAME}${NC}"
echo -e "   • ECR Repo: ${CYAN}${ECR_REPO_NAME}${NC}"
echo -e "   • S3 Bucket: ${CYAN}${S3_BUCKET_NAME}${NC}"
echo ""

read -p "¿Continuar con la configuración? (s/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Ss]$ ]]; then
    echo "Cancelado."
    exit 0
fi

# 1. Crear ECR Repository
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}1. Creando ECR Repository...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

aws ecr describe-repositories --repository-names $ECR_REPO_NAME --region $AWS_REGION 2>/dev/null || \
aws ecr create-repository \
    --repository-name $ECR_REPO_NAME \
    --region $AWS_REGION \
    --image-scanning-configuration scanOnPush=true \
    --encryption-configuration encryptionType=AES256

echo -e "${GREEN}✅ ECR Repository creado: ${ECR_REPOSITORY_URI}${NC}"

# 2. Crear ECS Cluster
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}2. Creando ECS Cluster...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

aws ecs describe-clusters --clusters $CLUSTER_NAME --region $AWS_REGION 2>/dev/null || \
aws ecs create-cluster \
    --cluster-name $CLUSTER_NAME \
    --region $AWS_REGION \
    --capacity-providers FARGATE FARGATE_SPOT \
    --default-capacity-provider-strategy capacityProvider=FARGATE_SPOT,weight=1

echo -e "${GREEN}✅ ECS Cluster creado: ${CLUSTER_NAME}${NC}"

# 3. Crear S3 Bucket para reportes
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}3. Creando S3 Bucket para reportes...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

aws s3api head-bucket --bucket $S3_BUCKET_NAME --region $AWS_REGION 2>/dev/null || \
aws s3api create-bucket \
    --bucket $S3_BUCKET_NAME \
    --region $AWS_REGION \
    --create-bucket-configuration LocationConstraint=$AWS_REGION 2>/dev/null || \
aws s3api create-bucket \
    --bucket $S3_BUCKET_NAME \
    --region $AWS_REGION

# Habilitar versionado
aws s3api put-bucket-versioning \
    --bucket $S3_BUCKET_NAME \
    --versioning-configuration Status=Enabled

echo -e "${GREEN}✅ S3 Bucket creado: ${S3_BUCKET_NAME}${NC}"

# 4. Crear CloudWatch Log Group
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}4. Creando CloudWatch Log Group...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

aws logs create-log-group \
    --log-group-name /ecs/qa-automation \
    --region $AWS_REGION 2>/dev/null || echo "Log group ya existe"

echo -e "${GREEN}✅ CloudWatch Log Group creado${NC}"

# 5. Crear IAM Roles (si no existen)
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}5. Verificando IAM Roles...${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Nota: Los roles deben crearse manualmente o con CloudFormation/Terraform
echo -e "${YELLOW}⚠️  Asegúrate de tener los siguientes IAM Roles:${NC}"
echo -e "   • ecsTaskExecutionRole (para ejecutar tareas)"
echo -e "   • ecsTaskRole (para acceso a S3 y otros servicios)"
echo ""

# 6. Resumen final
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✅ Configuración completada${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${CYAN}Próximos pasos:${NC}"
echo ""
echo -e "1. ${GREEN}Construir y subir imagen Docker:${NC}"
echo -e "   ${CYAN}aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REPOSITORY_URI}${NC}"
echo -e "   ${CYAN}docker build -t ${ECR_REPO_NAME}:latest .${NC}"
echo -e "   ${CYAN}docker tag ${ECR_REPO_NAME}:latest ${ECR_REPOSITORY_URI}:latest${NC}"
echo -e "   ${CYAN}docker push ${ECR_REPOSITORY_URI}:latest${NC}"
echo ""
echo -e "2. ${GREEN}Registrar Task Definition:${NC}"
echo -e "   ${CYAN}aws ecs register-task-definition --cli-input-json file://aws/ecs-task-definition.json --region ${AWS_REGION}${NC}"
echo ""
echo -e "3. ${GREEN}Configurar variables en Bitbucket Pipelines:${NC}"
echo -e "   • AWS_REGION=${CYAN}${AWS_REGION}${NC}"
echo -e "   • ECR_REPOSITORY_URI=${CYAN}${ECR_REPOSITORY_URI}${NC}"
echo -e "   • ECS_CLUSTER_NAME=${CYAN}${CLUSTER_NAME}${NC}"
echo -e "   • S3_BUCKET_NAME=${CYAN}${S3_BUCKET_NAME}${NC}"
echo ""
echo -e "4. ${GREEN}Configurar Secrets Manager para credenciales:${NC}"
echo -e "   ${CYAN}aws secretsmanager create-secret --name qa-automation/users --secret-string file://secrets.json --region ${AWS_REGION}${NC}"
echo ""

