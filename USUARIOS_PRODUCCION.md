# 👥 Usuarios de Producción Configurados por Ambiente

## 📋 Separación por Ambiente

Los usuarios están separados según el ambiente donde deben usarse:

---

## 🏢 BACKOFFICE

Usuarios configurados para pruebas en **Backoffice** (`https://backoffice.edu21-improve.com`):

### 1. **Edgar Hernández**
- **Usuario:** `edgar.hernandez@pleno.digital`
- **Contraseña:** `qwpozxmn09`
- **Key en código:** `"edgar"`
- **Diccionario:** `PROD_USERS_BACKOFFICE`

### 2. **Claudia Admin**
- **Usuario:** `Claudia.admin@improve.com`
- **Contraseña:** `improve123`
- **Key en código:** `"claudia"`
- **Diccionario:** `PROD_USERS_BACKOFFICE`

### 3. **Cristian Castaño**
- **Usuario:** `ccastanot@clb.improvecolombia.com`
- **Contraseña:** `2yp2VoVsxKv6JX`
- **Key en código:** `"cristian"`
- **Diccionario:** `PROD_USERS_BACKOFFICE`

---

## 🌐 PLATFORM

Usuarios configurados para pruebas en **Platform** (`https://platform.edu21-improve.com`):

### 1. **Cristian Profesor**
- **Usuario:** `cristian.profesor.pro`
- **Contraseña:** `Improve01`
- **Key en código:** `"cristian_profesor"`
- **Diccionario:** `PROD_USERS_PLATFORM`

---

## 🚀 Cómo Usar los Usuarios en las Pruebas

### **Usuarios Actualmente en las Pruebas**

Las pruebas están configuradas para usar usuarios específicos por ambiente:

#### **Pruebas de Backoffice:**
- `edgar` (PROD_USERS_BACKOFFICE)
- `claudia` (PROD_USERS_BACKOFFICE)
- `cristian` (PROD_USERS_BACKOFFICE)

#### **Pruebas de Platform:**
- `cristian_profesor` (PROD_USERS_PLATFORM)

### **Uso en el Código**

```python
# Para pruebas de Backoffice
from config.settings import PROD_USERS_BACKOFFICE
user = PROD_USERS_BACKOFFICE["edgar"]

# Para pruebas de Platform
from config.settings import PROD_USERS_PLATFORM
user = PROD_USERS_PLATFORM["cristian_profesor"]
```

### **Ejecutar Pruebas por Ambiente**

```bash
# Solo pruebas de Backoffice
pytest tests/test_produccion.py -v -k "backoffice"

# Solo pruebas de Platform
pytest tests/test_produccion.py -v -k "platform"
pytest tests/test_produccion_reportes.py -v
```

---

## 🔧 Configuración en Variables de Entorno

Puedes configurar las credenciales en el archivo `.env`:

```bash
# Usuario Cristian Profesor
PROD_USER_CRISTIAN_PROFESOR=cristian.profesor.pro
PROD_PASS_CRISTIAN_PROFESOR=Improve01
```

---

## 📊 Número de Pruebas por Ambiente

### **Pruebas de Backoffice:**
- Accesibilidad: 1 prueba
- Login: 3 usuarios = 3 pruebas
- Errores críticos: 3 usuarios = 3 pruebas
- **Total Backoffice:** 7 pruebas

### **Pruebas de Platform:**
- Accesibilidad: 1 prueba
- Login: 1 usuario = 1 prueba
- Errores críticos: 1 usuario = 1 prueba
- Reportes (todas las pruebas): 1 usuario = ~25 pruebas
- **Total Platform:** ~28 pruebas

### **Total General:** ~35 pruebas

---

## ✅ Estado Actual

- ✅ Usuarios separados por ambiente en `config/settings.py`
- ✅ `PROD_USERS_BACKOFFICE` configurado con 3 usuarios
- ✅ `PROD_USERS_PLATFORM` configurado con 1 usuario
- ✅ Pruebas de Backoffice usan `PROD_USERS_BACKOFFICE`
- ✅ Pruebas de Platform usan `PROD_USERS_PLATFORM`
- ✅ Todas las pruebas actualizadas para usar el diccionario correcto

---

## 💡 Recomendación

Si quieres usar este usuario en todas las pruebas, puedo actualizar los archivos de prueba para incluirlo. Solo dime si quieres que lo haga.

---

**Última actualización:** Diciembre 2025

