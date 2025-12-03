# 🌐 Proyecto Políglota - Red Social AmigosDB

## 📋 Descripción

Proyecto de arquitectura políglota que migra datos de PostgreSQL a Neo4j con automatización completa usando JSON para configuración, backups, reportes y logs.

---

## 📁 Archivos del Proyecto

### Archivos Principales
- `config.json` - ⚙️ Configuración de credenciales y opciones
- `amigos_db.sql` - 📄 Script SQL con estructura y datos
- `ejecutar_sql.py` - 🔧 Crea/actualiza la base de datos PostgreSQL
- `migracion_poliglota.py` - 🚀 Migra datos de PostgreSQL a Neo4j
- `app_red_social_tk.py` - 🎨 Aplicación GUI para administrar la red social

### Archivos Generados Automáticamente
- `backups/backup_postgres.json` - 💾 Backup completo de PostgreSQL
- `reportes/migration_report.json` - 📊 Reporte detallado de migración
- `logs/migration_log.json` - 📋 Log de eventos con timestamp

### Documentación
- `GUIA_APP.md` - 📱 Guía de uso de la aplicación GUI
- `README.md` - 📖 Este archivo

## Ejecución

### Opción 1: Aplicación GUI Completa (Recomendado) 🎨

```bash
python app_red_social_tk.py
```


Esta aplicación incluye:
- ✅ Crear usuarios nuevos
- ✅ Enviar solicitudes de amistad
- ✅ Aceptar/Rechazar solicitudes pendientes
- ✅ Ver todas las amistades
- ✅ Migrar datos a Neo4j con un clic
- ✅ Limpiar Neo4j

### Opción 2: Scripts Individuales

1. Verificar que `config.json` este con tus credenciales

2. Crear base de datos PostgreSQL:
```bash
python ejecutar_sql.py
```

3. Migrar a Neo4j:
```bash
python migracion_poliglota.py
```

---

## 🎯 Automatización JSON

El proyecto implementa automatización completa con JSON:

### ⚙️ Configuración Centralizada
- Lee credenciales y opciones de `config.json`
- Control de features sin modificar código

### 💾 Backup Automático
- Exporta la BD PostgreSQL completa antes de migrar
- Formato portable y legible

### 📊 Reporte Detallado
- Estadísticas completas de migración
- Validación de integridad automática
- Timestamps de inicio y fin

### 📋 Sistema de Logs
- Cada evento registrado con timestamp
- Categorización: info, success, warning, error

### ✅ Validación de Integridad
- Queries automáticas en Neo4j post-migración
- Comparación de contadores

---

## ⚙️ Configuración

En `config.json` puedes cambiar:

```json
{
  "postgres": { ... },
  "neo4j": {
    "limpiar_on_start": false  // true para limpiar Neo4j al iniciar
  },
  "migracion": {
    "generar_reporte": true,    // Genera reporte JSON
    "exportar_backup": true,    // Exporta backup a JSON
    "validar_integridad": true, // Valida datos migrados
    "log_detallado": true       // Logs verbosos
  }
}
```

---

## ✨ Características

- ✅ Script idempotente: ejecutar múltiples veces sin problemas
- ✅ PostgreSQL: solo crea BD si no existe
- ✅ Neo4j: usa MERGE para evitar duplicados
- ✅ Backup automático antes de migrar
- ✅ Reportes y logs en JSON
- ✅ Validación de integridad post-migración
- ✅ GUI con Tkinter (sin instalaciones extra)

