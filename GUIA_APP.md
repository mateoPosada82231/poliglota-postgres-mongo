# 🎨 Guía de Uso - Aplicación GUI Red Social

## 📦 Requisitos

**No necesitas instalar nada extra.** La aplicación usa Tkinter que viene incluido con Python.

## 🚀 Inicio Rápido

```bash
python app_red_social_tk.py
```

## 📋 Funcionalidades

### 1️⃣ Tab "Usuarios"

**Crear Nuevos Usuarios:**
1. Ingresa el nombre completo
2. Ingresa el email (debe ser único)
3. Ingresa el país (opcional)
4. Click en "➕ Crear Usuario"

**Ver Usuarios Registrados:**
- La tabla muestra todos los usuarios con ID, nombre, email y país
- Click en "🔄 Actualizar" para refrescar la lista

---

### 2️⃣ Tab "Publicaciones" 📝

**Crear Nueva Publicación:**
1. Selecciona el usuario que publicará (Usuario:)
2. Escribe el contenido de la publicación (hasta 280 caracteres recomendados)
3. Click en "📝 Publicar"

**Ver Publicaciones Recientes:**
- La tabla muestra todas las publicaciones con ID, autor, contenido, fecha y likes
- Las publicaciones están ordenadas de más reciente a más antigua
- El contenido se muestra truncado si es muy largo
- Click en "🔄 Actualizar" para refrescar la lista

---

### 3️⃣ Tab "Solicitudes"

**Enviar Solicitud de Amistad:**
1. Selecciona el usuario que envía (De:)
2. Selecciona el usuario que recibe (Para:)
3. Click en "📤 Enviar Solicitud"

**Gestionar Solicitudes Pendientes:**
1. Selecciona una solicitud de la tabla
2. Click en "✓ Aceptar" para aceptarla
3. Click en "✗ Rechazar" para eliminarla

---

### 4️⃣ Tab "Amistades"

**Ver Amistades Aceptadas:**
- Muestra todas las amistades confirmadas
- Incluye fecha de aceptación
- Click en "🔄 Actualizar" para refrescar

---

### 5️⃣ Tab "Migración"

**Migrar Datos a Neo4j:**
1. Click en "🚀 Migrar a Neo4j"
2. El log mostrará el progreso:
   - Usuarios migrados como nodos `:Persona`
   - Publicaciones migradas como nodos `:Post`
   - Amistades migradas como relaciones `:AMIGO_DE`
   - Relaciones `:PUBLICO` creadas

**Limpiar Neo4j:**
1. Click en "🗑️ Limpiar Neo4j"
2. Confirma la acción (ELIMINA TODO)

