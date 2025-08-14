-- database/schema.sql
-- Esquema para Ark GesFinPro: Gestión Financiera de Proyectos de Software

PRAGMA foreign_keys = ON;

-- Categorías de gastos (Alimentación, Transporte, Oficina, etc.)
CREATE TABLE IF NOT EXISTS ark_categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    descripcion TEXT,
    tipo TEXT CHECK(tipo IN ('GASTO', 'COSTO')) DEFAULT 'GASTO'
);

-- Registro detallado de gastos y costos
CREATE TABLE IF NOT EXISTS ark_gastoscostos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id INTEGER NOT NULL,
    descripcion TEXT NOT NULL,
    monto REAL NOT NULL,
    fecha DATE NOT NULL,
    FOREIGN KEY (categoria_id) REFERENCES ark_categorias(id) ON DELETE CASCADE
);

-- Proyectos de implementación
CREATE TABLE IF NOT EXISTS ark_project (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    fecha_inicio DATE,
    fecha_fin DATE,
    estado TEXT CHECK(estado IN ('Activo', 'Finalizado', 'Pausado')) DEFAULT 'Activo',
    tarifa_hora REAL NOT NULL DEFAULT 0.0
);

-- Usuarios del sistema
CREATE TABLE IF NOT EXISTS ark_usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    email TEXT UNIQUE,
    rol TEXT DEFAULT 'Usuario',
    activo BOOLEAN DEFAULT 1
);

-- Configuración global
CREATE TABLE IF NOT EXISTS ark_config (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);