# database/db_manager.py
import sqlite3
import os

# Ruta: ahora dentro de la carpeta database/
DB_PATH = os.path.join(os.path.dirname(__file__), "ark_gesfinpro.db")
DB_PATH = os.path.abspath(DB_PATH)

print(f"🔧 [db_manager] Base de datos ubicada en: {DB_PATH}")

def conectar():
    """
    Retorna una conexión a la base de datos SQLite.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    except sqlite3.Error as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        return None

def inicializar_db():
    """
    Crea la base de datos y las tablas si no existen.
    """
    if not os.path.exists(DB_PATH):
        try:
            conn = conectar()
            cursor = conn.cursor()
            # Leer el script SQL
            schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
            with open(schema_path, "r", encoding="utf-8") as f:
                script = f.read()
            cursor.executescript(script)
            conn.commit()
            conn.close()
            print(f"✅ Base de datos creada: {DB_PATH}")
        except Exception as e:
            print(f"❌ Error al inicializar la base de datos: {e}")
    else:
        print(f"ℹ️  Base de datos ya existe: {DB_PATH}")