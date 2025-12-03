import psycopg2
from neo4j import GraphDatabase
import json
import sys
import os
from datetime import datetime
from pathlib import Path

try:
    from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QMessageBox
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False

with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

PG_CONFIG = config['postgres']
NEO4J_CONFIG = config['neo4j']
MIGRACION_CONFIG = config.get('migracion', {
    'generar_reporte': True,
    'exportar_backup': True,
    'validar_integridad': True,
    'log_detallado': True,
    'archivo_reporte': 'reportes/migration_report.json',
    'archivo_backup': 'backups/backup_postgres.json',
    'archivo_log': 'logs/migration_log.json'
})

if 'limpiar_on_start' not in NEO4J_CONFIG:
    NEO4J_CONFIG['limpiar_on_start'] = False


class MigradorPoliglota:
    def __init__(self):
        try:
            self.pg_conn = psycopg2.connect(**PG_CONFIG)
            self.neo_driver = GraphDatabase.driver(NEO4J_CONFIG['uri'], auth=(NEO4J_CONFIG['user'], NEO4J_CONFIG['password']))
            if NEO4J_CONFIG.get('limpiar_on_start', False):
                self.limpiar_neo4j()

            self.log_eventos = []
            self.estadisticas = {
                'inicio': datetime.now().isoformat(),
                'usuarios_migrados': 0,
                'publicaciones_migradas': 0,
                'comentarios_migrados': 0,
                'amistades_migradas': 0,
                'relaciones_publico': 0,
                'errores': []
            }
            self._crear_directorios()
        except Exception as e:
            print(f"Error de conexión: {e}")
            sys.exit(1)

    def _crear_directorios(self):
        """Crea directorios necesarios para reportes, backups y logs"""
        for path in [MIGRACION_CONFIG['archivo_reporte'],
                     MIGRACION_CONFIG['archivo_backup'],
                     MIGRACION_CONFIG['archivo_log']]:
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    def _log_evento(self, tipo, mensaje, detalles=None):
        """Registra eventos durante la migración"""
        evento = {
            'timestamp': datetime.now().isoformat(),
            'tipo': tipo,
            'mensaje': mensaje
        }
        if detalles:
            evento['detalles'] = detalles
        self.log_eventos.append(evento)
        if MIGRACION_CONFIG.get('log_detallado', True):
            print(f"[{tipo.upper()}] {mensaje}")

    def limpiar_neo4j(self):
        with self.neo_driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("Neo4j limpiado")

    def obtener_datos_pg(self, query):
        with self.pg_conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def exportar_backup_json(self):
        """Exporta todos los datos de PostgreSQL a JSON como backup"""
        if not MIGRACION_CONFIG.get('exportar_backup', True):
            return

        try:
            self._log_evento('info', 'Iniciando exportación de backup a JSON')
            backup_data = {
                'metadata': {
                    'fecha_exportacion': datetime.now().isoformat(),
                    'base_datos': PG_CONFIG['dbname'],
                    'version': '1.0'
                },
                'usuarios': [],
                'publicaciones': [],
                'comentarios': [],
                'amistades': []
            }

            usuarios = self.obtener_datos_pg(
                "SELECT id_usuario, nombre, email, fecha_registro, pais FROM usuarios"
            )
            for u in usuarios:
                backup_data['usuarios'].append({
                    'id_usuario': u[0],
                    'nombre': u[1],
                    'email': u[2],
                    'fecha_registro': str(u[3]) if u[3] else None,
                    'pais': u[4]
                })

            publicaciones = self.obtener_datos_pg(
                "SELECT id_publicacion, texto_contenido, fecha_publicacion, likes_contador, autor_id FROM publicaciones"
            )
            for p in publicaciones:
                backup_data['publicaciones'].append({
                    'id_publicacion': p[0],
                    'texto_contenido': p[1],
                    'fecha_publicacion': str(p[2]) if p[2] else None,
                    'likes_contador': p[3],
                    'autor_id': p[4]
                })

            comentarios = self.obtener_datos_pg(
                "SELECT id_comentario, contenido, fecha_comentario, usuario_id, publicacion_id FROM comentarios"
            )
            for c in comentarios:
                backup_data['comentarios'].append({
                    'id_comentario': c[0],
                    'contenido': c[1],
                    'fecha_comentario': str(c[2]) if c[2] else None,
                    'usuario_id': c[3],
                    'publicacion_id': c[4]
                })

            amistades = self.obtener_datos_pg(
                "SELECT id_amistad, fecha_amistad, estado, usuario_solicitante_id, usuario_receptor_id FROM amistades"
            )
            for a in amistades:
                backup_data['amistades'].append({
                    'id_amistad': a[0],
                    'fecha_amistad': str(a[1]) if a[1] else None,
                    'estado': a[2],
                    'usuario_solicitante_id': a[3],
                    'usuario_receptor_id': a[4]
                })

            archivo = MIGRACION_CONFIG['archivo_backup']
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, ensure_ascii=False, indent=2)

            self._log_evento('success', f'Backup exportado exitosamente a {archivo}', {
                'usuarios': len(backup_data['usuarios']),
                'publicaciones': len(backup_data['publicaciones']),
                'comentarios': len(backup_data['comentarios']),
                'amistades': len(backup_data['amistades'])
            })
        except Exception as e:
            self._log_evento('error', f'Error al exportar backup: {str(e)}')
            self.estadisticas['errores'].append({
                'tipo': 'backup_export',
                'mensaje': str(e)
            })

    def validar_integridad_neo4j(self):
        """Valida la integridad de los datos migrados en Neo4j"""
        if not MIGRACION_CONFIG.get('validar_integridad', True):
            return {}

        try:
            self._log_evento('info', 'Validando integridad en Neo4j')
            validacion = {}

            with self.neo_driver.session() as session:
                result = session.run("MATCH (p:Persona) RETURN count(p) as count")
                validacion['total_personas'] = result.single()['count']

                result = session.run("MATCH (p:Post) RETURN count(p) as count")
                validacion['total_posts'] = result.single()['count']

                result = session.run("MATCH ()-[r:AMIGO_DE]->() RETURN count(r) as count")
                validacion['total_amistades'] = result.single()['count']

                result = session.run("MATCH ()-[r:PUBLICO]->() RETURN count(r) as count")
                validacion['total_publico'] = result.single()['count']

                result = session.run("""
                    MATCH (p:Persona)
                    WHERE NOT (p)-[:AMIGO_DE]-()
                    RETURN count(p) as count
                """)
                validacion['personas_sin_amigos'] = result.single()['count']

            self._log_evento('success', 'Validación completada', validacion)
            return validacion
        except Exception as e:
            self._log_evento('error', f'Error en validación: {str(e)}')
            return {}

    def generar_reporte_json(self):
        """Genera un reporte completo de la migración en JSON"""
        if not MIGRACION_CONFIG.get('generar_reporte', True):
            return

        try:
            self._log_evento('info', 'Generando reporte de migración')

            self.estadisticas['fin'] = datetime.now().isoformat()

            validacion = self.validar_integridad_neo4j()

            reporte = {
                'informacion_general': {
                    'fecha_migracion': self.estadisticas['inicio'],
                    'fecha_fin': self.estadisticas['fin'],
                    'base_origen': PG_CONFIG['dbname'],
                    'base_destino': NEO4J_CONFIG['uri']
                },
                'estadisticas_migracion': {
                    'usuarios_migrados': self.estadisticas['usuarios_migrados'],
                    'publicaciones_migradas': self.estadisticas['publicaciones_migradas'],
                    'comentarios_migrados': self.estadisticas['comentarios_migrados'],
                    'amistades_migradas': self.estadisticas['amistades_migradas'],
                    'relaciones_publico': self.estadisticas['relaciones_publico']
                },
                'validacion_integridad': validacion,
                'errores': self.estadisticas['errores'],
                'logs': self.log_eventos
            }

            archivo = MIGRACION_CONFIG['archivo_reporte']
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump(reporte, f, ensure_ascii=False, indent=2)

            self._log_evento('success', f'Reporte generado exitosamente en {archivo}')
            print(f"\n✓ Reporte de migración guardado en: {archivo}")
        except Exception as e:
            self._log_evento('error', f'Error al generar reporte: {str(e)}')
            print(f"✗ Error al generar reporte: {e}")

    def guardar_logs_json(self):
        """Guarda el log detallado de eventos en JSON"""
        try:
            archivo = MIGRACION_CONFIG['archivo_log']
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump({
                    'fecha': datetime.now().isoformat(),
                    'eventos': self.log_eventos
                }, f, ensure_ascii=False, indent=2)
            print(f"✓ Log detallado guardado en: {archivo}")
        except Exception as e:
            print(f"✗ Error al guardar logs: {e}")

    def crear_nodos_neo4j(self, tx, query, records, label):
        for record in records:
            tx.run(query, **record)
        print(f"Nodos :{label} creados")

    def crear_relaciones_neo4j(self, tx, query, records, rel_type):
        for record in records:
            tx.run(query, **record)
        print(f"Relaciones :{rel_type} creadas")

    def ejecutar_migracion(self):
        self._log_evento('info', '=== INICIANDO MIGRACIÓN POLÍGLOTA ===')

        self.exportar_backup_json()

        self._log_evento('info', 'Migrando datos a Neo4j')
        with self.neo_driver.session() as session:
            usuarios = self.obtener_datos_pg("SELECT id_usuario as id, nombre, email FROM usuarios")
            usuarios_records = [{"id": u[0], "nombre": u[1], "email": u[2]} for u in usuarios]
            self.estadisticas['usuarios_migrados'] = len(usuarios_records)
            query_usuarios = "MERGE (p:Persona {id_sql: $id}) SET p.nombre = $nombre, p.email = $email"
            session.execute_write(self.crear_nodos_neo4j, query_usuarios, usuarios_records, "Persona")
            self._log_evento('success', f'Migrados {len(usuarios_records)} usuarios')

            publicaciones = self.obtener_datos_pg("SELECT id_publicacion as id, texto_contenido as texto FROM publicaciones")
            publicaciones_records = [{"id": p[0], "texto": p[1]} for p in publicaciones]
            self.estadisticas['publicaciones_migradas'] = len(publicaciones_records)
            query_posts = "MERGE (p:Post {id_sql: $id}) SET p.texto = $texto"
            session.execute_write(self.crear_nodos_neo4j, query_posts, publicaciones_records, "Post")
            self._log_evento('success', f'Migradas {len(publicaciones_records)} publicaciones')

            amistades = self.obtener_datos_pg("SELECT usuario_solicitante_id as id1, usuario_receptor_id as id2 FROM amistades WHERE estado = 'ACEPTADA'")
            amistades_records = [{"id1": a[0], "id2": a[1]} for a in amistades]
            self.estadisticas['amistades_migradas'] = len(amistades_records)
            query_amistad = """
            MATCH (p1:Persona {id_sql: $id1})
            MATCH (p2:Persona {id_sql: $id2})
            MERGE (p1)-[:AMIGO_DE]->(p2)
            """
            session.execute_write(self.crear_relaciones_neo4j, query_amistad, amistades_records, "AMIGO_DE")
            self._log_evento('success', f'Migradas {len(amistades_records)} amistades')

            publico = self.obtener_datos_pg("SELECT autor_id as autor, id_publicacion as post FROM publicaciones")
            publico_records = [{"autor": p[0], "post": p[1]} for p in publico]
            self.estadisticas['relaciones_publico'] = len(publico_records)
            query_publico = """
            MATCH (p:Persona {id_sql: $autor})
            MATCH (post:Post {id_sql: $post})
            MERGE (p)-[:PUBLICO]->(post)
            """
            session.execute_write(self.crear_relaciones_neo4j, query_publico, publico_records, "PUBLICO")
            self._log_evento('success', f'Migradas {len(publico_records)} relaciones PUBLICO')

        self.generar_reporte_json()
        self.guardar_logs_json()

        self._log_evento('success', '=== MIGRACIÓN COMPLETADA EXITOSAMENTE ===')
        print("\n" + "="*60)
        print("RESUMEN DE MIGRACIÓN")
        print("="*60)
        print(f"✓ Usuarios migrados: {self.estadisticas['usuarios_migrados']}")
        print(f"✓ Publicaciones migradas: {self.estadisticas['publicaciones_migradas']}")
        print(f"✓ Amistades migradas: {self.estadisticas['amistades_migradas']}")
        print(f"✓ Relaciones PUBLICO: {self.estadisticas['relaciones_publico']}")
        print("="*60)

        return "Migración completada exitosamente"

    def cerrar(self):
        if self.pg_conn:
            self.pg_conn.close()
        if self.neo_driver:
            self.neo_driver.close()
        print("Conexiones cerradas.")

if GUI_AVAILABLE:
    class AppGUI(QWidget):
        def __init__(self):
            super().__init__()
            self.migrador = None
            self.initUI()

        def initUI(self):
            self.setWindowTitle('Migración Políglota')
            self.layout = QVBoxLayout()
            self.label = QLabel('Presiona el botón para migrar datos de PostgreSQL a Neo4j')
            self.layout.addWidget(self.label)
            self.migrate_button = QPushButton('Iniciar Migración')
            self.migrate_button.clicked.connect(self.run_migration)
            self.layout.addWidget(self.migrate_button)
            self.setLayout(self.layout)

        def run_migration(self):
            try:
                self.migrador = MigradorPoliglota()
                resultado = self.migrador.ejecutar_migracion()
                self.migrador.cerrar()
                QMessageBox.information(self, 'Éxito', resultado)
            except Exception as e:
                QMessageBox.critical(self, 'Error', str(e))
            finally:
                if self.migrador:
                    self.migrador.cerrar()

if __name__ == "__main__":
    if GUI_AVAILABLE:
        app = QApplication(sys.argv)
        gui = AppGUI()
        gui.show()
        sys.exit(app.exec_())
    else:
        migrador = None
        try:
            migrador = MigradorPoliglota()
            resultado = migrador.ejecutar_migracion()
            print(resultado)
        except Exception as e:
            print(f"Error: {e}")
        finally:
            if migrador:
                migrador.cerrar()
