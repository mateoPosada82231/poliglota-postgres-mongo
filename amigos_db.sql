-- =============================================
-- SCRIPT INICIAL: RED SOCIAL (SIN RELACIONES)
-- =============================================
DROP DATABASE IF EXISTS red_social_db;
CREATE DATABASE red_social_db;
\c red_social_db;
-- 1. Tabla de Usuarios
CREATE TABLE usuarios (
 id_usuario SERIAL PRIMARY KEY,
 nombre VARCHAR(100) NOT NULL,
 email VARCHAR(100) UNIQUE NOT NULL,
 fecha_registro DATE DEFAULT CURRENT_DATE,
 pais VARCHAR(50)
);
-- 2. Tabla de Publicaciones (Posts)
CREATE TABLE publicaciones (
 id_publicacion SERIAL PRIMARY KEY,
 texto_contenido TEXT,
 fecha_publicacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 likes_contador INT DEFAULT 0,
 -- Campo huerfano de relación
 autor_id INT NOT NULL
);
-- 3. Tabla de Comentarios
CREATE TABLE comentarios (
 id_comentario SERIAL PRIMARY KEY,
 contenido VARCHAR(255),
 fecha_comentario TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 -- Campos huerfanos de relación
 usuario_id INT NOT NULL,
 publicacion_id INT NOT NULL
);
-- 4. Tabla de Amistades (Relación Muchos a Muchos)
CREATE TABLE amistades (
 id_amistad SERIAL PRIMARY KEY,
 fecha_amistad DATE DEFAULT CURRENT_DATE,
 estado VARCHAR(20), -- Ej: 'ACEPTADA', 'PENDIENTE'
 -- Campos huerfanos de relación
 usuario_solicitante_id INT NOT NULL,
 usuario_receptor_id INT NOT NULL
);
-- FASE 1: INGENIERÍA Y NORMALIZACIÓN
-- =============================================

-- 1. Agregar llaves foráneas
ALTER TABLE publicaciones
ADD CONSTRAINT fk_autor
FOREIGN KEY (autor_id) REFERENCES usuarios(id_usuario);

ALTER TABLE comentarios
ADD CONSTRAINT fk_usuario
FOREIGN KEY (usuario_id) REFERENCES usuarios(id_usuario),
ADD CONSTRAINT fk_publicacion
FOREIGN KEY (publicacion_id) REFERENCES publicaciones(id_publicacion);

ALTER TABLE amistades
ADD CONSTRAINT fk_usuario_solicitante
FOREIGN KEY (usuario_solicitante_id) REFERENCES usuarios(id_usuario),
ADD CONSTRAINT fk_usuario_receptor
FOREIGN KEY (usuario_receptor_id) REFERENCES usuarios(id_usuario);

-- 2. Restricción para evitar auto-amistad
ALTER TABLE amistades
ADD CONSTRAINT chk_no_auto_amistad
CHECK (usuario_solicitante_id <> usuario_receptor_id);

-- DATOS SEMILLA (Para que tengan algo que migrar)
INSERT INTO usuarios (nombre, email, pais) VALUES
('Ana Garcia', 'ana@mail.com', 'Colombia'),
('Carlos Perez', 'carlos@mail.com', 'Mexico'),
('Beatriz Lopez', 'bea@mail.com', 'Argentina'),
('David Ruiz', 'david@mail.com', 'Colombia'),
('Elena Rodriguez', 'elena@mail.com', 'España'),
('Francisco Gomez', 'francisco@mail.com', 'Chile'),
('Gabriela Hernandez', 'gabriela@mail.com', 'Peru'),
('Hector Jimenez', 'hector@mail.com', 'Ecuador'),
('Irene Morales', 'irene@mail.com', 'Bolivia'),
('Javier Castillo', 'javier@mail.com', 'Uruguay'),
('Karla Ortiz', 'karla@mail.com', 'Paraguay'),
('Luis Mendoza', 'luis@mail.com', 'Venezuela'),
('Maria Flores', 'maria@mail.com', 'Colombia'),
('Nestor Vargas', 'nestor@mail.com', 'Mexico'),
('Olivia Paredes', 'olivia@mail.com', 'Argentina'),
('Pedro Guzman', 'pedro@mail.com', 'Colombia'),
('Quintina Soto', 'quintina@mail.com', 'Chile'),
('Roberto Acuña', 'roberto@mail.com', 'Peru'),
('Sofia Navarro', 'sofia@mail.com', 'Ecuador'),
('Tomas Vidal', 'tomas@mail.com', 'Bolivia'),
('Ursula Ponce', 'ursula@mail.com', 'Uruguay'),
('Victor Rivas', 'victor@mail.com', 'Paraguay'),
('Wendy Salazar', 'wendy@mail.com', 'Venezuela'),
('Ximena Correa', 'ximena@mail.com', 'Colombia');
INSERT INTO publicaciones (texto_contenido, autor_id) VALUES
('Hola mundo, este es mi primer post', 1),
('Me encanta el café de Colombia', 2),
('Buscando recomendaciones de libros', 3),
('El fútbol argentino es el mejor del mundo', 3),
('Alguien sabe dónde comprar empanadas en Madrid?', 5),
('Acabo de terminar de leer Cien Años de Soledad, increíble!', 4),
('Recomendaciones de restaurantes en Santiago?', 6),
('Mi primer día en la universidad, nervioso pero emocionado', 7),
('El ceviche peruano es patrimonio de la humanidad', 7),
('Buscando compañeros para jugar al fútbol los domingos', 10),
('Las montañas de Bolivia son espectaculares', 9),
('Consejos para aprender a programar desde cero?', 12),
('Hoy probé arepas por primera vez, deliciosas!', 13),
('Alguien más viendo la serie nueva de Netflix?', 14),
('El tango es música del alma', 15),
('Fotos del atardecer en Cartagena, hermoso!', 16),
('Recién llegué a Perú, todo es increíble aquí', 18),
('Buscando grupo de estudio para matemáticas', 19),
('El mate es la mejor bebida del mundo', 20),
('Consejos para viajar con poco presupuesto?', 22);
INSERT INTO amistades (usuario_solicitante_id, usuario_receptor_id, estado) VALUES
(1, 2, 'ACEPTADA'),
(2, 3, 'ACEPTADA'),
(3, 4, 'ACEPTADA'),
(1, 3, 'ACEPTADA'),
(1, 4, 'ACEPTADA'),
(2, 4, 'ACEPTADA'),
(5, 6, 'ACEPTADA'),
(5, 7, 'PENDIENTE'),
(6, 8, 'ACEPTADA'),
(7, 9, 'ACEPTADA'),
(8, 10, 'ACEPTADA'),
(9, 11, 'ACEPTADA'),
(10, 12, 'PENDIENTE'),
(11, 13, 'ACEPTADA'),
(12, 14, 'ACEPTADA'),
(13, 15, 'ACEPTADA'),
(14, 16, 'ACEPTADA'),
(15, 17, 'PENDIENTE'),
(16, 18, 'ACEPTADA'),
(17, 19, 'ACEPTADA'),
(18, 20, 'ACEPTADA'),
(19, 21, 'ACEPTADA'),
(20, 22, 'PENDIENTE'),
(21, 23, 'ACEPTADA'),
(22, 24, 'ACEPTADA');
-- FASE 2: LÓGICA DE NEGOCIO
-- =============================================

-- 1. Procedimiento almacenado para crear amistad
CREATE OR REPLACE PROCEDURE crear_amistad(id1 INT, id2 INT)
LANGUAGE plpgsql
AS $$
BEGIN
    -- Verificar que no sean el mismo usuario
    IF id1 = id2 THEN
        RAISE EXCEPTION 'Un usuario no puede ser amigo de sí mismo.';
    END IF;

    -- Verificar si ya existe una amistad (en cualquier dirección)
    IF EXISTS (
        SELECT 1 FROM amistades
        WHERE (usuario_solicitante_id = id1 AND usuario_receptor_id = id2)
           OR (usuario_solicitante_id = id2 AND usuario_receptor_id = id1)
    ) THEN
        RAISE NOTICE 'La amistad entre el usuario % y % ya existe.', id1, id2;
    ELSE
        -- Insertar la nueva solicitud de amistad
        INSERT INTO amistades (usuario_solicitante_id, usuario_receptor_id, estado)
        VALUES (id1, id2, 'PENDIENTE');
        RAISE NOTICE 'Solicitud de amistad enviada del usuario % al usuario %.', id1, id2;
    END IF;
END;
$$;

-- 2. Vista para el feed de noticias
CREATE OR REPLACE VIEW feed_noticias AS
SELECT
    u.nombre AS nombre_usuario,
    p.texto_contenido AS contenido_post,
    p.fecha_publicacion,
    (SELECT COUNT(*) FROM comentarios c WHERE c.publicacion_id = p.id_publicacion) AS cantidad_comentarios
FROM
    publicaciones p
JOIN
    usuarios u ON p.autor_id = u.id_usuario
ORDER BY
    p.fecha_publicacion DESC;
