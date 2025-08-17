-- database/schema.sql
-- Esquema para Ark GesFinPro: Gestión Financiera de Proyectos de Software

PRAGMA foreign_keys = ON;

-- Categorías de gastos (Alimentación, Transporte, Oficina, etc.)
CREATE TABLE IF NOT EXISTS ark_categorias (
    cat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cat_codigo TEXT NOT NULL UNIQUE,
    cat_descripcion TEXT,
    cat_tipo TEXT CHECK(cat_tipo IN ('GASTO', 'COSTO')) DEFAULT 'GASTO',
    cat_cuenta TEXT,
    cat_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Proyectos de implementación
CREATE TABLE IF NOT EXISTS ark_project (
    imp_id INTEGER PRIMARY KEY AUTOINCREMENT,
    imp_nombre TEXT NOT NULL,
    imp_descripcion TEXT,
    imp_fecha_inicio TEXT,
    imp_fecha_fin TEXT,
    imp_estado TEXT CHECK(imp_estado IN ('Activo', 'Finalizado', 'Pausado')) DEFAULT 'Activo',
    imp_tarifa_hora REAL NOT NULL DEFAULT 0.0,
    imp_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Usuarios del sistema
CREATE TABLE IF NOT EXISTS ark_usuario (
    usr_id INTEGER PRIMARY KEY AUTOINCREMENT,
    usr_nombre TEXT NOT NULL,
    usr_email TEXT UNIQUE,
    usr_telefono TEXT,
    usr_rol TEXT DEFAULT 'Usuario',
    usr_status TEXT CHECK(usr_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    usr_cargo TEXT NOT NULL,
    usr_password TEXT NOT NULL,
    usr_cambio_clave_requerido BOOLEAN DEFAULT 1,
    usr_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Configuración global
CREATE TABLE IF NOT EXISTS ark_config (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);

-- Informacion Empresa
CREATE TABLE IF NOT EXISTS ark_empresa (
    emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_razon_social TEXT NOT NULL,
    emp_id_fiscal TEXT NOT NULL,
    emp_direccion TEXT NOT NULL,
    emp_telefono TEXT NOT NULL,
    emp_email TEXT NOT NULL,
    emp_representante TEXT NOT NULL,
    emp_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- incidencias
CREATE TABLE IF NOT EXISTS ark_incidencias (
    inc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    inc_usuario_id INTEGER NOT NULL,
    inc_descripcion TEXT NOT NULL,
    inc_fecha TEXT NOT NULL,
    inc_status TEXT CHECK(inc_status IN ('Abierta', 'Cerrada')) DEFAULT 'Abierta',
    inc_fecha_creacion TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (inc_usuario_id) REFERENCES ark_usuario(usr_id) ON DELETE CASCADE
);

-- frecuencias
CREATE TABLE IF NOT EXISTS ark_frecuencias (
    frc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    frc_descripcion TEXT NOT NULL,
    frc_tipo TEXT CHECK(frc_tipo IN ('Diaria', 'Semanal', 'Mensual')) DEFAULT 'Mensual',
    frc_status TEXT CHECK(frc_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    frc_dias INTEGER NOT NULL CHECK(frc_dias > 0),
    frc_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Monedas
CREATE TABLE IF NOT EXISTS ark_monedas (
    mon_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mon_codigo TEXT NOT NULL UNIQUE,
    mon_descripcion TEXT NOT NULL,
    mon_status TEXT CHECK(mon_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    mon_simbolo TEXT NOT NULL,
    mon_factor_cambio REAL NOT NULL DEFAULT 1.0,
    mon_factor_anterior REAL NOT NULL DEFAULT 1.0,
    mon_fecha_ultima TEXT DEFAULT (datetime('now')),
    mon_fecha_actual_operacion TEXT DEFAULT (datetime('now')),
    mon_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Variables
CREATE TABLE IF NOT EXISTS ark_variables (
    var_id INTEGER PRIMARY KEY AUTOINCREMENT,
    var_codigo TEXT NOT NULL UNIQUE,
    var_descripcion TEXT NOT NULL,
    var_valor TEXT NOT NULL,
    var_status TEXT CHECK(var_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    var_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Registro maestro de Clientes
CREATE TABLE IF NOT EXISTS ark_clientes (
    cli_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cli_codigo TEXT NOT NULL UNIQUE,
    cli_descripcion TEXT NOT NULL,
    cli_codigo_idfiscal TEXT NOT NULL UNIQUE,
    cli_status TEXT CHECK(cli_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    cli_email TEXT UNIQUE,
    cli_telefono_ppal TEXT,
    cli_telefono_alterno TEXT,
    cli_direccion_fiscal TEXT,
    cli_direccion_local TEXT,
    cli_contacto TEXT,
    cli_tipo TEXT CHECK(cli_tipo IN ('Ordinario', 'Especial')) DEFAULT 'Ordinario',
    cli_fecha_creacion TEXT DEFAULT (datetime('now'))
);

-- Registro de conceptos detallado de gastos y costos
CREATE TABLE IF NOT EXISTS ark_conceptos (
    con_id INTEGER PRIMARY KEY AUTOINCREMENT,
    con_categoria_id INTEGER NOT NULL,
    con_descripcion TEXT NOT NULL,
    con_status TEXT CHECK(con_status IN ('Activo', 'Inactivo')) DEFAULT 'Activo',
    con_frecuencia_id INTEGER NOT NULL,
    con_monto_concepto1 REAL NOT NULL DEFAULT 0.0,
    con_monto_concepto2 REAL NOT NULL DEFAULT 0.0,
    con_aplica_impuesto BOOLEAN DEFAULT 0,
    con_porcentaje_impuesto REAL DEFAULT 0.0,
    con_fecha_inicio TEXT DEFAULT (datetime('now')),
    con_fecha_fin TEXT DEFAULT (datetime('now')),
    con_factor_referencial REAL DEFAULT 1.0,
    con_moneda_id INTEGER NOT NULL,
    con_fecha_creacion TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (con_categoria_id) REFERENCES ark_categorias(cat_id) ON DELETE CASCADE,
    FOREIGN KEY (con_frecuencia_id) REFERENCES ark_frecuencias(frc_id) ON DELETE CASCADE,
    FOREIGN KEY (con_moneda_id) REFERENCES ark_monedas(mon_id) ON DELETE CASCADE
);