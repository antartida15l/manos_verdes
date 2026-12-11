-- database.sql - Base de datos MANOS VERDES para MySQL/MariaDB (XAMPP)
-- Opción A: importar este archivo en phpMyAdmin (pestaña Importar).
-- Opción B (recomendada): ejecutar  python seed.py  que crea las tablas y los datos de prueba.

CREATE DATABASE IF NOT EXISTS manos_verdes CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE manos_verdes;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS herramientas;
DROP TABLE IF EXISTS parques;
DROP TABLE IF EXISTS usuarios;
DROP TABLE IF EXISTS notificaciones;
DROP TABLE IF EXISTS reportes;
DROP TABLE IF EXISTS jornadas;
DROP TABLE IF EXISTS inscripciones;
DROP TABLE IF EXISTS resultados_jornada;
DROP TABLE IF EXISTS solicitudes_herramientas;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE herramientas (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	nombre VARCHAR(100) NOT NULL, 
	tipo ENUM('herramienta','insumo'), 
	cantidad INTEGER, 
	descripcion VARCHAR(255), 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE parques (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	nombre VARCHAR(120) NOT NULL, 
	direccion VARCHAR(200), 
	descripcion TEXT, 
	latitud FLOAT, 
	longitud FLOAT, 
	estado ENUM('bueno','regular','malo'), 
	necesidades TEXT, 
	foto VARCHAR(255), 
	actualizado DATETIME, 
	PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE usuarios (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	nombre VARCHAR(100) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	telefono VARCHAR(20), 
	password_hash VARCHAR(255) NOT NULL, 
	rol ENUM('vecino','lider','admin') NOT NULL, 
	activo BOOL, 
	creado DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notificaciones (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	usuario_id INTEGER NOT NULL, 
	mensaje VARCHAR(255) NOT NULL, 
	enlace VARCHAR(255), 
	leida BOOL, 
	creado DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE reportes (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	usuario_id INTEGER NOT NULL, 
	parque_id INTEGER NOT NULL, 
	tipo VARCHAR(20) NOT NULL, 
	descripcion TEXT NOT NULL, 
	foto VARCHAR(255), 
	latitud FLOAT, 
	longitud FLOAT, 
	estado ENUM('pendiente','en_revision','atendido'), 
	respuesta TEXT, 
	creado DATETIME, 
	actualizado DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id), 
	FOREIGN KEY(parque_id) REFERENCES parques (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE jornadas (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	parque_id INTEGER NOT NULL, 
	lider_id INTEGER NOT NULL, 
	reporte_id INTEGER, 
	titulo VARCHAR(150) NOT NULL, 
	descripcion TEXT, 
	fecha DATE NOT NULL, 
	hora_inicio TIME NOT NULL, 
	hora_fin TIME NOT NULL, 
	cupos INTEGER NOT NULL, 
	estado ENUM('programada','realizada','cancelada'), 
	creado DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(parque_id) REFERENCES parques (id), 
	FOREIGN KEY(lider_id) REFERENCES usuarios (id), 
	FOREIGN KEY(reporte_id) REFERENCES reportes (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE inscripciones (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	jornada_id INTEGER NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	tarea ENUM('limpieza','riego','poda','plantacion') NOT NULL, 
	asistio BOOL, 
	completada BOOL, 
	creado DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_jornada_usuario UNIQUE (jornada_id, usuario_id), 
	FOREIGN KEY(jornada_id) REFERENCES jornadas (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE resultados_jornada (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	jornada_id INTEGER NOT NULL, 
	resumen TEXT NOT NULL, 
	foto_antes VARCHAR(255), 
	foto_despues VARCHAR(255), 
	nuevo_estado_parque VARCHAR(10), 
	registrado DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (jornada_id), 
	FOREIGN KEY(jornada_id) REFERENCES jornadas (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE solicitudes_herramientas (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	jornada_id INTEGER NOT NULL, 
	herramienta_id INTEGER NOT NULL, 
	solicitante_id INTEGER NOT NULL, 
	cantidad INTEGER NOT NULL, 
	estado ENUM('pendiente','aprobada','rechazada'), 
	creado DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(jornada_id) REFERENCES jornadas (id), 
	FOREIGN KEY(herramienta_id) REFERENCES herramientas (id), 
	FOREIGN KEY(solicitante_id) REFERENCES usuarios (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Usuario administrador inicial (contraseña: 123456)
INSERT INTO usuarios (nombre, email, telefono, password_hash, rol, activo, creado) VALUES
('Municipalidad de Puno', 'admin@manosverdes.pe', '951000001',
 'scrypt:32768:8:1$kt5RWIpaCYZVYHAv$89c664fdf98afc4bf5ebd3bda4a0c0e862b140c799ea881924fe4d6447259644fd55d89f3e97b5c41d10e80f6509e47ddd83341592a65a835e72f794f8ce0c96', 'admin', 1, NOW());
