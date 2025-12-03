import sys
import psycopg2
from neo4j import GraphDatabase
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime

class RedSocialApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Red Social AmigosDB - Administración")
        self.root.geometry("1000x700")
        
        self.load_config()
        self.connect_db()
        self.create_ui()
        self.cargar_datos()

    def load_config(self):
        with open('config.json', 'r') as f:
            config = json.load(f)
        self.pg_config = config['postgres']
        self.neo4j_config = config['neo4j']

    def connect_db(self):
        try:
            self.pg_conn = psycopg2.connect(**self.pg_config)
            self.neo_driver = GraphDatabase.driver(
                self.neo4j_config['uri'], 
                auth=(self.neo4j_config['user'], self.neo4j_config['password'])
            )
        except Exception as e:
            messagebox.showerror('Error de Conexión', f'No se pudo conectar a las bases de datos:\n{e}')
            sys.exit(1)

    def create_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.tab_usuarios = ttk.Frame(notebook)
        self.tab_publicaciones = ttk.Frame(notebook)
        self.tab_solicitudes = ttk.Frame(notebook)
        self.tab_amistades = ttk.Frame(notebook)
        self.tab_migracion = ttk.Frame(notebook)

        notebook.add(self.tab_usuarios, text='👤 Usuarios')
        notebook.add(self.tab_publicaciones, text='📝 Publicaciones')
        notebook.add(self.tab_solicitudes, text='📨 Solicitudes')
        notebook.add(self.tab_amistades, text='👥 Amistades')
        notebook.add(self.tab_migracion, text='🔄 Migración')

        self.create_usuarios_tab()
        self.create_publicaciones_tab()
        self.create_solicitudes_tab()
        self.create_amistades_tab()
        self.create_migracion_tab()

    def create_usuarios_tab(self):
        frame = ttk.LabelFrame(self.tab_usuarios, text="Crear Nuevo Usuario", padding=10)
        frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(frame, text="Nombre:").grid(row=0, column=0, sticky='w', pady=5)
        self.nombre_entry = ttk.Entry(frame, width=40)
        self.nombre_entry.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Email:").grid(row=1, column=0, sticky='w', pady=5)
        self.email_entry = ttk.Entry(frame, width=40)
        self.email_entry.grid(row=1, column=1, pady=5, padx=5)

        ttk.Label(frame, text="País:").grid(row=2, column=0, sticky='w', pady=5)
        self.pais_entry = ttk.Entry(frame, width=40)
        self.pais_entry.grid(row=2, column=1, pady=5, padx=5)

        ttk.Button(frame, text="➕ Crear Usuario", command=self.crear_usuario).grid(row=3, column=0, columnspan=2, pady=10)

        list_frame = ttk.LabelFrame(self.tab_usuarios, text="Usuarios Registrados", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('ID', 'Nombre', 'Email', 'País')
        self.tree_usuarios = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree_usuarios.heading(col, text=col)
            self.tree_usuarios.column(col, width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree_usuarios.yview)
        self.tree_usuarios.configure(yscrollcommand=scrollbar.set)
        
        self.tree_usuarios.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ttk.Button(self.tab_usuarios, text="🔄 Actualizar", command=self.cargar_usuarios).pack(pady=5)

    def create_publicaciones_tab(self):
        frame = ttk.LabelFrame(self.tab_publicaciones, text="Crear Nueva Publicación", padding=10)
        frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(frame, text="Usuario:").grid(row=0, column=0, sticky='w', pady=5)
        self.autor_combo = ttk.Combobox(frame, width=35, state='readonly')
        self.autor_combo.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Contenido:").grid(row=1, column=0, sticky='nw', pady=5)
        self.contenido_text = tk.Text(frame, width=40, height=4)
        self.contenido_text.grid(row=1, column=1, pady=5, padx=5)

        ttk.Button(frame, text="📝 Publicar", command=self.crear_publicacion).grid(row=2, column=0, columnspan=2, pady=10)

        list_frame = ttk.LabelFrame(self.tab_publicaciones, text="Publicaciones Recientes", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('ID', 'Autor', 'Contenido', 'Fecha', 'Likes')
        self.tree_publicaciones = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        self.tree_publicaciones.heading('ID', text='ID')
        self.tree_publicaciones.heading('Autor', text='Autor')
        self.tree_publicaciones.heading('Contenido', text='Contenido')
        self.tree_publicaciones.heading('Fecha', text='Fecha')
        self.tree_publicaciones.heading('Likes', text='Likes')

        self.tree_publicaciones.column('ID', width=50)
        self.tree_publicaciones.column('Autor', width=150)
        self.tree_publicaciones.column('Contenido', width=400)
        self.tree_publicaciones.column('Fecha', width=150)
        self.tree_publicaciones.column('Likes', width=50)

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree_publicaciones.yview)
        self.tree_publicaciones.configure(yscrollcommand=scrollbar.set)

        self.tree_publicaciones.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ttk.Button(self.tab_publicaciones, text="🔄 Actualizar", command=self.cargar_publicaciones).pack(pady=5)

    def create_solicitudes_tab(self):
        frame = ttk.LabelFrame(self.tab_solicitudes, text="Enviar Solicitud de Amistad", padding=10)
        frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(frame, text="De:").grid(row=0, column=0, sticky='w', pady=5)
        self.solicitante_combo = ttk.Combobox(frame, width=35, state='readonly')
        self.solicitante_combo.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Para:").grid(row=1, column=0, sticky='w', pady=5)
        self.receptor_combo = ttk.Combobox(frame, width=35, state='readonly')
        self.receptor_combo.grid(row=1, column=1, pady=5, padx=5)

        ttk.Button(frame, text="📤 Enviar Solicitud", command=self.enviar_solicitud).grid(row=2, column=0, columnspan=2, pady=10)

        list_frame = ttk.LabelFrame(self.tab_solicitudes, text="Solicitudes Pendientes", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('ID', 'De', 'Para', 'Fecha')
        self.tree_pendientes = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.tree_pendientes.heading(col, text=col)
            self.tree_pendientes.column(col, width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree_pendientes.yview)
        self.tree_pendientes.configure(yscrollcommand=scrollbar.set)
        
        self.tree_pendientes.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        btn_frame = ttk.Frame(self.tab_solicitudes)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="✓ Aceptar", command=self.aceptar_solicitud).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="✗ Rechazar", command=self.rechazar_solicitud).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🔄 Actualizar", command=self.cargar_solicitudes).pack(side='left', padx=5)

    def create_amistades_tab(self):
        list_frame = ttk.LabelFrame(self.tab_amistades, text="Amistades Aceptadas", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)

        columns = ('Usuario 1', 'Usuario 2', 'Fecha', 'Estado')
        self.tree_amistades = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.tree_amistades.heading(col, text=col)
            self.tree_amistades.column(col, width=220)

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree_amistades.yview)
        self.tree_amistades.configure(yscrollcommand=scrollbar.set)
        
        self.tree_amistades.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ttk.Button(self.tab_amistades, text="🔄 Actualizar", command=self.cargar_amistades).pack(pady=5)

    def create_migracion_tab(self):
        frame = ttk.LabelFrame(self.tab_migracion, text="Log de Migración", padding=10)
        frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.log_text = scrolledtext.ScrolledText(frame, height=25, width=80)
        self.log_text.pack(fill='both', expand=True)

        btn_frame = ttk.Frame(self.tab_migracion)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="🚀 Migrar a Neo4j", command=self.migrar_neo4j).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Limpiar Neo4j", command=self.limpiar_neo4j).pack(side='left', padx=5)

    def cargar_datos(self):
        self.cargar_usuarios()
        self.cargar_publicaciones()
        self.cargar_solicitudes()
        self.cargar_amistades()
        self.cargar_combos()

    def cargar_usuarios(self):
        for item in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(item)

        cursor = self.pg_conn.cursor()
        cursor.execute("SELECT id_usuario, nombre, email, pais FROM usuarios ORDER BY id_usuario")
        usuarios = cursor.fetchall()
        
        for usuario in usuarios:
            self.tree_usuarios.insert('', 'end', values=usuario)
        
        cursor.close()

    def cargar_publicaciones(self):
        for item in self.tree_publicaciones.get_children():
            self.tree_publicaciones.delete(item)

        cursor = self.pg_conn.cursor()
        cursor.execute("""
            SELECT p.id_publicacion, u.nombre, p.texto_contenido, p.fecha_publicacion, p.likes_contador
            FROM publicaciones p
            JOIN usuarios u ON p.autor_id = u.id_usuario
            ORDER BY p.fecha_publicacion DESC
        """)
        publicaciones = cursor.fetchall()

        for pub in publicaciones:
            id_pub, autor, contenido, fecha, likes = pub
            contenido_corto = (contenido[:50] + '...') if len(contenido) > 50 else contenido
            fecha_str = fecha.strftime('%Y-%m-%d %H:%M') if fecha else ''
            self.tree_publicaciones.insert('', 'end', values=(id_pub, autor, contenido_corto, fecha_str, likes))

        cursor.close()

    def cargar_combos(self):
        cursor = self.pg_conn.cursor()
        cursor.execute("SELECT id_usuario, nombre FROM usuarios ORDER BY nombre")
        usuarios = cursor.fetchall()
        
        self.usuarios_dict = {f"{nombre} (ID: {id_u})": id_u for id_u, nombre in usuarios}
        nombres = list(self.usuarios_dict.keys())
        
        self.solicitante_combo['values'] = nombres
        self.receptor_combo['values'] = nombres
        self.autor_combo['values'] = nombres

        if nombres:
            self.solicitante_combo.current(0)
            self.receptor_combo.current(0)
            self.autor_combo.current(0)

        cursor.close()

    def cargar_solicitudes(self):
        for item in self.tree_pendientes.get_children():
            self.tree_pendientes.delete(item)

        cursor = self.pg_conn.cursor()
        cursor.execute("""
            SELECT a.id_amistad, u1.nombre, u2.nombre, a.fecha_amistad
            FROM amistades a
            JOIN usuarios u1 ON a.usuario_solicitante_id = u1.id_usuario
            JOIN usuarios u2 ON a.usuario_receptor_id = u2.id_usuario
            WHERE a.estado = 'PENDIENTE'
            ORDER BY a.fecha_amistad DESC
        """)
        solicitudes = cursor.fetchall()
        
        for solicitud in solicitudes:
            self.tree_pendientes.insert('', 'end', values=solicitud)
        
        cursor.close()

    def cargar_amistades(self):
        for item in self.tree_amistades.get_children():
            self.tree_amistades.delete(item)

        cursor = self.pg_conn.cursor()
        cursor.execute("""
            SELECT u1.nombre, u2.nombre, a.fecha_amistad, a.estado
            FROM amistades a
            JOIN usuarios u1 ON a.usuario_solicitante_id = u1.id_usuario
            JOIN usuarios u2 ON a.usuario_receptor_id = u2.id_usuario
            WHERE a.estado = 'ACEPTADA'
            ORDER BY a.fecha_amistad DESC
        """)
        amistades = cursor.fetchall()
        
        for amistad in amistades:
            self.tree_amistades.insert('', 'end', values=amistad)
        
        cursor.close()

    def crear_usuario(self):
        nombre = self.nombre_entry.get().strip()
        email = self.email_entry.get().strip()
        pais = self.pais_entry.get().strip()
        
        if not nombre or not email:
            messagebox.showwarning('Error', 'Nombre y email son obligatorios')
            return
        
        try:
            cursor = self.pg_conn.cursor()
            cursor.execute(
                "INSERT INTO usuarios (nombre, email, pais) VALUES (%s, %s, %s)",
                (nombre, email, pais if pais else None)
            )
            self.pg_conn.commit()
            cursor.close()
            
            messagebox.showinfo('Éxito', f'Usuario "{nombre}" creado correctamente')
            
            self.nombre_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.pais_entry.delete(0, tk.END)
            
            self.cargar_usuarios()
            self.cargar_combos()
            
        except psycopg2.IntegrityError:
            self.pg_conn.rollback()
            messagebox.showwarning('Error', 'El email ya está registrado')
        except Exception as e:
            self.pg_conn.rollback()
            messagebox.showerror('Error', f'Error al crear usuario:\n{e}')

    def crear_publicacion(self):
        autor_key = self.autor_combo.get()
        contenido = self.contenido_text.get("1.0", tk.END).strip()

        if not autor_key:
            messagebox.showwarning('Error', 'Selecciona un usuario')
            return

        if not contenido:
            messagebox.showwarning('Error', 'El contenido no puede estar vacío')
            return

        id_autor = self.usuarios_dict[autor_key]

        try:
            cursor = self.pg_conn.cursor()
            cursor.execute(
                "INSERT INTO publicaciones (texto_contenido, autor_id) VALUES (%s, %s)",
                (contenido, id_autor)
            )
            self.pg_conn.commit()
            cursor.close()

            messagebox.showinfo('Éxito', 'Publicación creada correctamente')

            self.contenido_text.delete("1.0", tk.END)

            self.cargar_publicaciones()

        except Exception as e:
            self.pg_conn.rollback()
            messagebox.showerror('Error', f'Error al crear publicación:\n{e}')

    def enviar_solicitud(self):
        solicitante_key = self.solicitante_combo.get()
        receptor_key = self.receptor_combo.get()
        
        if not solicitante_key or not receptor_key:
            messagebox.showwarning('Error', 'Selecciona ambos usuarios')
            return
        
        id_solicitante = self.usuarios_dict[solicitante_key]
        id_receptor = self.usuarios_dict[receptor_key]
        
        if id_solicitante == id_receptor:
            messagebox.showwarning('Error', 'No puedes enviarte una solicitud a ti mismo')
            return
        
        try:
            cursor = self.pg_conn.cursor()
            cursor.execute("CALL crear_amistad(%s, %s)", (id_solicitante, id_receptor))
            self.pg_conn.commit()
            cursor.close()
            
            messagebox.showinfo('Éxito', 'Solicitud de amistad enviada')
            self.cargar_solicitudes()
            
        except Exception as e:
            self.pg_conn.rollback()
            if 'ya existe' in str(e).lower():
                messagebox.showwarning('Aviso', 'Ya existe una solicitud entre estos usuarios')
            else:
                messagebox.showerror('Error', f'Error al enviar solicitud:\n{e}')

    def aceptar_solicitud(self):
        selected = self.tree_pendientes.selection()
        if not selected:
            messagebox.showwarning('Error', 'Selecciona una solicitud')
            return
        
        item = self.tree_pendientes.item(selected[0])
        id_amistad = item['values'][0]
        
        try:
            cursor = self.pg_conn.cursor()
            cursor.execute(
                "UPDATE amistades SET estado = 'ACEPTADA' WHERE id_amistad = %s",
                (id_amistad,)
            )
            self.pg_conn.commit()
            cursor.close()
            
            messagebox.showinfo('Éxito', 'Solicitud aceptada')
            self.cargar_solicitudes()
            self.cargar_amistades()
            
        except Exception as e:
            self.pg_conn.rollback()
            messagebox.showerror('Error', f'Error al aceptar solicitud:\n{e}')

    def rechazar_solicitud(self):
        selected = self.tree_pendientes.selection()
        if not selected:
            messagebox.showwarning('Error', 'Selecciona una solicitud')
            return
        
        item = self.tree_pendientes.item(selected[0])
        id_amistad = item['values'][0]
        
        if messagebox.askyesno('Confirmar', '¿Estás seguro de rechazar esta solicitud?'):
            try:
                cursor = self.pg_conn.cursor()
                cursor.execute("DELETE FROM amistades WHERE id_amistad = %s", (id_amistad,))
                self.pg_conn.commit()
                cursor.close()
                
                messagebox.showinfo('Éxito', 'Solicitud rechazada')
                self.cargar_solicitudes()
                
            except Exception as e:
                self.pg_conn.rollback()
                messagebox.showerror('Error', f'Error al rechazar solicitud:\n{e}')

    def migrar_neo4j(self):
        self.log_text.delete(1.0, tk.END)
        self.log("Iniciando migración a Neo4j...")
        
        try:
            with self.neo_driver.session() as session:
                cursor = self.pg_conn.cursor()
                
                cursor.execute("SELECT id_usuario, nombre, email FROM usuarios")
                usuarios = cursor.fetchall()
                self.log(f"Migrando {len(usuarios)} usuarios...")
                
                for id_u, nombre, email in usuarios:
                    session.run(
                        "MERGE (p:Persona {id_sql: $id}) SET p.nombre = $nombre, p.email = $email",
                        id=id_u, nombre=nombre, email=email
                    )
                
                self.log("✓ Usuarios migrados")
                
                cursor.execute("SELECT id_publicacion, texto_contenido FROM publicaciones")
                posts = cursor.fetchall()
                self.log(f"Migrando {len(posts)} publicaciones...")
                
                for id_p, texto in posts:
                    session.run(
                        "MERGE (p:Post {id_sql: $id}) SET p.texto = $texto",
                        id=id_p, texto=texto
                    )
                
                self.log("✓ Publicaciones migradas")
                
                cursor.execute("""
                    SELECT usuario_solicitante_id, usuario_receptor_id 
                    FROM amistades WHERE estado = 'ACEPTADA'
                """)
                amistades = cursor.fetchall()
                self.log(f"Migrando {len(amistades)} amistades...")
                
                for id1, id2 in amistades:
                    session.run("""
                        MATCH (p1:Persona {id_sql: $id1})
                        MATCH (p2:Persona {id_sql: $id2})
                        MERGE (p1)-[:AMIGO_DE]->(p2)
                    """, id1=id1, id2=id2)
                
                self.log("✓ Amistades migradas")
                
                cursor.execute("SELECT autor_id, id_publicacion FROM publicaciones")
                publico = cursor.fetchall()
                
                for autor, post in publico:
                    session.run("""
                        MATCH (p:Persona {id_sql: $autor})
                        MATCH (post:Post {id_sql: $post})
                        MERGE (p)-[:PUBLICO]->(post)
                    """, autor=autor, post=post)
                
                self.log("✓ Relaciones PUBLICO migradas")
                
                cursor.close()
            
            self.log("\n✅ Migración completada exitosamente")
            messagebox.showinfo('Éxito', 'Migración a Neo4j completada')
            
        except Exception as e:
            self.log(f"\n❌ Error: {e}")
            messagebox.showerror('Error', f'Error en la migración:\n{e}')

    def limpiar_neo4j(self):
        if messagebox.askyesno('Confirmar', '¿Estás seguro de eliminar TODOS los datos de Neo4j?'):
            try:
                with self.neo_driver.session() as session:
                    session.run("MATCH (n) DETACH DELETE n")
                
                self.log_text.delete(1.0, tk.END)
                self.log("✓ Neo4j limpiado correctamente")
                messagebox.showinfo('Éxito', 'Neo4j limpiado')
                
            except Exception as e:
                messagebox.showerror('Error', f'Error al limpiar Neo4j:\n{e}')

    def log(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.update()

    def on_closing(self):
        if self.pg_conn:
            self.pg_conn.close()
        if self.neo_driver:
            self.neo_driver.close()
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = RedSocialApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

