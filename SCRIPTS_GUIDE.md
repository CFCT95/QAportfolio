# 📚 Guía de Scripts - iM-PROVE QA Automation

## 🎯 Introducción

Esta guía explica de forma sencilla qué hace cada script del proyecto y cómo usarlo. Está diseñada para personas no técnicas que necesitan ejecutar las pruebas automatizadas.

---

## 📋 Scripts Principales

### **1. `ejecutar_qa.sh` - Prueba Principal de QA**

**¿Qué hace?**
Ejecuta la suite completa de pruebas de verificación para el ambiente QA. Verifica que todos los módulos principales funcionen correctamente.

**¿Cuándo usarlo?**
- Después de un despliegue a QA
- Para verificar que el ambiente está funcionando
- Antes de una presentación o demo

**¿Cómo ejecutarlo?**
```bash
./ejecutar_qa.sh
```

**¿Qué resultado entrega?**
- Un reporte HTML en `reports/report_qa.html`
- Screenshots organizados por usuario en `reports/screenshots/`
- Resumen en la consola con estadísticas

**⏱️ Tiempo estimado:** 5-10 minutos

---

### **2. `ejecutar_multicalendario.sh` - Prueba Multicalendario**

**¿Qué hace?**
Ejecuta pruebas exhaustivas que navegan por todos los calendarios disponibles para cada usuario y verifica todos los módulos en cada calendario.

**¿Cuándo usarlo?**
- Para validación completa antes de releases importantes
- Cuando necesitas verificar que todos los períodos académicos funcionan
- Para generar evidencias completas por calendario

**¿Cómo ejecutarlo?**
```bash
./scripts/ejecutar_multicalendario.sh
```

**¿Qué resultado entrega?**
- Reporte HTML en `reports/report_multicalendario.html`
- Screenshots organizados por: `usuario/calendario/modulo.png`
- Resumen detallado por calendario

**⏱️ Tiempo estimado:** 15-25 minutos (depende del número de calendarios)

---

### **3. `ejecutar_smoke_test.sh` - Prueba Rápida (Smoke Test)**

**¿Qué hace?**
Ejecuta una prueba rápida y esencial para verificar que los 3 usuarios principales pueden hacer login y acceder a los módulos básicos.

**¿Cuándo usarlo?**
- Para verificación rápida después de cambios pequeños
- Antes de ejecutar pruebas más largas
- Para validación inicial de un despliegue

**¿Cómo ejecutarlo?**
```bash
./scripts/ejecutar_smoke_test.sh
```

**¿Qué resultado entrega?**
- Reporte HTML en `reports/report_smoke_test_definitivo.html`
- Screenshots básicos por usuario
- Resumen rápido de éxito/fallo

**⏱️ Tiempo estimado:** 3-5 minutos

---

### **4. `ejecutar_usuarios_modulos.sh` - Prueba de Usuarios y Módulos**

**¿Qué hace?**
Ejecuta pruebas que verifican que cada usuario puede navegar por todos los módulos principales de la plataforma.

**¿Cuándo usarlo?**
- Para verificar navegación completa por módulos
- Cuando necesitas evidencias de cada módulo por usuario
- Para validar permisos y accesos

**¿Cómo ejecutarlo?**
```bash
./ejecutar_usuarios_modulos.sh
```

**¿Qué resultado entrega?**
- Reporte HTML en `reports/report_usuarios_modulos.html`
- Screenshots por usuario y módulo
- Evidencias de navegación exitosa

**⏱️ Tiempo estimado:** 8-12 minutos

---

## 🔧 Scripts de Utilidad

### **5. `scripts/ejecutar_platform_usuario.sh` - Prueba de Platform por Usuario**

**¿Qué hace?**
Ejecuta pruebas de Platform para un usuario específico.

**¿Cuándo usarlo?**
- Cuando necesitas probar solo un usuario
- Para debugging de problemas específicos de usuario
- Para pruebas rápidas de un perfil

**¿Cómo ejecutarlo?**
```bash
./scripts/ejecutar_platform_usuario.sh <USER_KEY> <ENVIRONMENT>
```

**Ejemplo:**
```bash
./scripts/ejecutar_platform_usuario.sh cristian qa
```

**⏱️ Tiempo estimado:** 2-4 minutos

---

### **6. `scripts/ejecutar_backoffice_usuario.sh` - Prueba de Backoffice por Usuario**

**¿Qué hace?**
Ejecuta pruebas de Backoffice para un usuario específico.

**¿Cuándo usarlo?**
- Para probar funcionalidades de Backoffice
- Cuando necesitas verificar secciones administrativas
- Para debugging de Backoffice

**¿Cómo ejecutarlo?**
```bash
./scripts/ejecutar_backoffice_usuario.sh <USER_KEY> <ENVIRONMENT>
```

**⏱️ Tiempo estimado:** 2-4 minutos

---

### **7. `scripts/ejecutar_todos_usuarios.sh` - Ejecutar Todas las Pruebas**

**¿Qué hace?**
Ejecuta todas las pruebas para todos los usuarios configurados en paralelo.

**¿Cuándo usarlo?**
- Para ejecución completa de todas las pruebas
- Cuando tienes tiempo y necesitas cobertura total
- Para generación de evidencias completas

**¿Cómo ejecutarlo?**
```bash
./scripts/ejecutar_todos_usuarios.sh
```

**⏱️ Tiempo estimado:** 20-30 minutos

---

### **8. `scripts/limpiar_repositorio.sh` - Limpieza del Proyecto**

**¿Qué hace?**
Elimina archivos temporales, caché y organiza el proyecto.

**¿Cuándo usarlo?**
- Antes de hacer commit
- Cuando el proyecto tiene muchos archivos temporales
- Para preparar el proyecto para entrega

**¿Cómo ejecutarlo?**
```bash
./scripts/limpiar_repositorio.sh
```

**⚠️ Nota:** Este script pregunta antes de eliminar archivos importantes.

---

## 📊 Entendiendo los Resultados

### **Reporte HTML**

Todos los scripts generan un reporte HTML que puedes abrir en tu navegador:

```bash
open reports/report_qa.html
```

El reporte incluye:
- ✅ **Resumen de resultados:** Cuántas pruebas pasaron/fallaron
- 📸 **Screenshots:** Evidencias visuales de cada prueba
- 📋 **Detalles:** Información detallada de cada prueba ejecutada

### **Screenshots**

Los screenshots se organizan en:
```
reports/screenshots/
├── cristian/              # Usuario Profesor
│   ├── [calendario]/      # Por calendario (si aplica)
│   │   └── modulo.png
│   └── modulo.png
├── rector_torres/         # Usuario Rector
└── coordinador_torres/    # Usuario Coordinador
```

---

## ⚙️ Configuración

### **Variables de Entorno**

Los scripts usan estas variables (ya están configuradas):

- `ENVIRONMENT=qa` - Ambiente a probar (qa o pro)
- `HEADLESS=True` - Ejecutar sin mostrar el navegador
- `RELEASE_NAME` - Nombre del release (se genera automáticamente)

### **Usuarios Configurados**

Los scripts prueban estos usuarios automáticamente:

- **Profesor:** cristian.profesor
- **Rector Torres:** cristian.torres.rector
- **Coordinador Torres:** cristian.torres.coordinador

---

## 🚨 Solución de Problemas

### **El script no se ejecuta**

```bash
# Dar permisos de ejecución
chmod +x ejecutar_qa.sh
```

### **No se encuentra el entorno virtual**

```bash
# Crear entorno virtual (solo la primera vez)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### **Las pruebas fallan**

1. Verifica que el ambiente QA esté disponible
2. Revisa los screenshots de error en `reports/screenshots/[usuario]/FAIL_*.png`
3. Consulta el reporte HTML para detalles

---

## 📞 Soporte

Si tienes dudas o problemas:

1. Revisa el reporte HTML generado
2. Consulta los screenshots de error
3. Verifica que el ambiente esté disponible
4. Contacta al equipo de QA Automation

---

## ✅ Checklist de Uso

Antes de ejecutar cualquier script:

- [ ] El ambiente QA está disponible
- [ ] El entorno virtual está activado (`source venv/bin/activate`)
- [ ] Las variables de entorno están configuradas
- [ ] Tienes tiempo suficiente para la ejecución

Después de ejecutar:

- [ ] Revisar el reporte HTML
- [ ] Verificar screenshots generados
- [ ] Revisar resumen en consola
- [ ] Guardar evidencias si es necesario

---

**✨ Esta guía te ayudará a usar los scripts de forma efectiva**

---

**Última actualización:** Enero 2025

