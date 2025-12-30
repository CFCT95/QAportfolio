# 🔧 Configuración del Repositorio Bitbucket

Guía paso a paso para configurar el repositorio remoto de Bitbucket y hacer el primer push del código.

## 📋 Prerrequisitos

1. Tener acceso al repositorio: `https://bitbucket.org/project-tools-santillana/improve-automation`
2. Tener Git instalado
3. Tener credenciales de Bitbucket configuradas (usuario y contraseña/token)

---

## 🚀 Paso 1: Inicializar Git (si no está inicializado)

```bash
# Navegar al directorio del proyecto
cd /Users/cristiancastano/Documents/improve-automation

# Inicializar repositorio Git
git init

# Verificar que se creó correctamente
ls -la .git
```

---

## 🔗 Paso 2: Configurar el Repositorio Remoto

```bash
# Agregar el repositorio remoto de Bitbucket
git remote add origin https://bitbucket.org/project-tools-santillana/improve-automation.git

# Verificar que se configuró correctamente
git remote -v
```

**Salida esperada:**
```
origin  https://bitbucket.org/project-tools-santillana/improve-automation.git (fetch)
origin  https://bitbucket.org/project-tools-santillana/improve-automation.git (push)
```

---

## 📝 Paso 3: Verificar/Crear .gitignore

Asegúrate de que el archivo `.gitignore` existe y contiene lo siguiente:

```bash
# Verificar si existe
cat .gitignore
```

Si no existe o está incompleto, crear/actualizar con:

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# Pytest
.pytest_cache/
.coverage
htmlcov/
*.cover

# Playwright
.playwright/
test-results/

# Reportes y screenshots (NO subir a git)
reports/
*.html
*.png
*.jpg
*.jpeg
QUICK_*/
IMPR_*/

# Variables de entorno
.env
.env.local
.env.*.local

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Archivos temporales
*.tmp
*.temp
EOF
```

---

## 📦 Paso 4: Agregar Archivos al Staging

```bash
# Ver qué archivos se van a agregar
git status

# Agregar todos los archivos (excepto los del .gitignore)
git add .

# Verificar qué se agregó
git status
```

---

## 💾 Paso 5: Hacer el Primer Commit

```bash
# Crear el commit inicial
git commit -m "Initial commit: Sistema de automatización de pruebas iM-PROVE

- Page Objects para Platform y Backoffice
- Pruebas automatizadas con Playwright y pytest
- Manejo de CAPTCHA
- Screenshots automáticos
- Integración con S3
- Scripts de ejecución
- Documentación completa"
```

---

## 🌿 Paso 6: Configurar la Rama Principal

```bash
# Verificar la rama actual
git branch

# Si no estás en main/master, crear y cambiar a main
git branch -M main

# O si el repositorio remoto usa 'master':
# git branch -M master
```

---

## 📤 Paso 7: Hacer Push al Repositorio Remoto

```bash
# Hacer push de la rama main al repositorio remoto
git push -u origin main

# Si el repositorio remoto usa 'master' en lugar de 'main':
# git push -u origin master
```

**Nota:** Si es la primera vez, Git te pedirá credenciales de Bitbucket.

---

## ⚙️ Paso 8: Configurar Bitbucket Pipelines (CI/CD)

### 8.1. Crear el archivo de configuración

```bash
# Copiar el archivo de ejemplo
cp bitbucket-pipelines.example.yml bitbucket-pipelines.yml

# Verificar que se creó
cat bitbucket-pipelines.yml
```

### 8.2. Actualizar bitbucket-pipelines.yml

El archivo ya está configurado, pero puedes ajustarlo según tus necesidades. Asegúrate de que:

- Usa Python 3.9
- Instala Firefox (no solo Chromium) si es necesario
- Configura las variables de entorno necesarias

### 8.3. Configurar Variables de Entorno en Bitbucket

1. Ve a: **Bitbucket > Repository Settings > Pipelines > Repository variables**
2. Agrega las siguientes variables (marcadas como **Secured**):

```
PLATFORM_URL_PRO=<tu_url_produccion>
BACKOFFICE_URL_PRO=<tu_url_backoffice_produccion>
PLATFORM_URL_QA=<tu_url_qa>
BACKOFFICE_URL_QA=<tu_url_backoffice_qa>

# Usuarios de producción (marcar como Secured)
PROD_USER_CRISTIAN_PROFESOR=<usuario>
PROD_PASS_CRISTIAN_PROFESOR=<contraseña>
PROD_USER_EDGAR=<usuario>
PROD_PASS_EDGAR=<contraseña>
# ... agregar todos los usuarios necesarios

# S3 (opcional, si usas S3)
S3_BUCKET_NAME=<nombre_bucket>
S3_REGION=<region>
AWS_ACCESS_KEY_ID=<access_key>
AWS_SECRET_ACCESS_KEY=<secret_key>
UPLOAD_TO_S3=true
```

### 8.4. Hacer Commit y Push del Pipeline

```bash
# Agregar el archivo de pipeline
git add bitbucket-pipelines.yml

# Commit
git commit -m "Add Bitbucket Pipelines configuration for CI/CD"

# Push
git push origin main
```

---

## ✅ Paso 9: Verificar la Configuración

### 9.1. Verificar el Repositorio Remoto

```bash
# Ver información del remoto
git remote show origin
```

### 9.2. Verificar que el Pipeline Funciona

1. Ve a Bitbucket: `https://bitbucket.org/project-tools-santillana/improve-automation`
2. Navega a: **Pipelines**
3. Deberías ver el pipeline ejecutándose automáticamente después del push

---

## 🔄 Comandos Útiles para el Día a Día

### Ver el estado del repositorio
```bash
git status
```

### Ver los cambios
```bash
git diff
```

### Agregar cambios específicos
```bash
git add <archivo>
# o
git add pages/
git add tests/
```

### Hacer commit
```bash
git commit -m "Descripción del cambio"
```

### Hacer push
```bash
git push origin main
```

### Actualizar desde el remoto
```bash
git pull origin main
```

### Ver el historial
```bash
git log --oneline
```

---

## 🛠️ Solución de Problemas

### Error: "remote origin already exists"
```bash
# Eliminar el remoto existente
git remote remove origin

# Agregar nuevamente
git remote add origin https://bitbucket.org/project-tools-santillana/improve-automation.git
```

### Error: "Authentication failed"
```bash
# Usar App Password de Bitbucket en lugar de contraseña
# 1. Ve a: Bitbucket > Personal Settings > App Passwords
# 2. Crea un nuevo App Password
# 3. Úsalo cuando Git te pida la contraseña
```

### Error: "Permission denied"
- Verifica que tienes permisos de escritura en el repositorio
- Contacta al administrador del repositorio si es necesario

### Error: "Branch 'main' does not exist on remote"
```bash
# Si el remoto usa 'master' en lugar de 'main'
git push -u origin main:master
```

---

## 📚 Estructura Recomendada de Ramas

```bash
# Rama principal (producción)
main / master

# Rama de desarrollo
develop

# Ramas de feature (para nuevas funcionalidades)
feature/nombre-funcionalidad

# Ramas de hotfix (para correcciones urgentes)
hotfix/nombre-correccion
```

### Crear una rama de desarrollo
```bash
git checkout -b develop
git push -u origin develop
```

---

## 🔐 Seguridad

### ⚠️ IMPORTANTE: Nunca subas a Git:

- Archivos `.env` con credenciales
- Screenshots con información sensible
- Reportes con datos de producción
- Tokens o API keys

**Todo esto ya está en `.gitignore`, pero verifica antes de hacer commit.**

### Verificar antes de commit
```bash
# Ver qué archivos se van a agregar
git status

# Si ves algún archivo sensible, agregarlo al .gitignore
echo "archivo_sensible.txt" >> .gitignore
```

---

## 📝 Checklist de Configuración

- [ ] Git inicializado
- [ ] Repositorio remoto configurado
- [ ] `.gitignore` creado y verificado
- [ ] Primer commit realizado
- [ ] Push al repositorio remoto exitoso
- [ ] `bitbucket-pipelines.yml` creado
- [ ] Variables de entorno configuradas en Bitbucket
- [ ] Pipeline ejecutándose correctamente

---

## 🎯 Próximos Pasos

1. **Configurar Webhooks** (opcional): Para notificaciones automáticas
2. **Configurar Branch Permissions**: Para proteger la rama main
3. **Configurar Code Review**: Para revisar cambios antes de merge
4. **Configurar Notificaciones**: Para recibir alertas de fallos en pipelines

---

**Última actualización**: Diciembre 2025

