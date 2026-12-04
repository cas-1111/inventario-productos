import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "inventario.db")


def conectar():
    """Establece la conexion con la base de datos sqlite."""
    return sqlite3.connect(DB_NAME)


def inicializar_db():
    """Crea la tabla de los productos, si es que no existe una."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    cantidad INTEGER NOT NULL,
    precio REAL NOT NULL,
    categoria TEXT
)
        """)
        conn.commit()


def agregar_producto(nombre, descripcion, cantidad, precio, categoria):
    """Inserta un nuevo producto en la tabla."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
            VALUES (?, ?, ?, ?, ?)
        """,
            (nombre, descripcion, cantidad, precio, categoria),
        )
        conn.commit()


def obtener_todos():
    """Devuelve una lista con todos los productos registrados."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos")
        return cursor.fetchall()


def buscar_por_id(id_producto):
    """Busca un producto por su id. Devuelve una tupla o none."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE id = ?", (id_producto,))
        return cursor.fetchone()


def buscar_por_texto(campo, valor):
    """Busca coincidencias parciales por nombre o categoria."""
    if campo not in ("nombre", "categoria"):
        return []
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM productos WHERE {campo} LIKE ?", (f"%{valor}%",))
        return cursor.fetchall()


def actualizar_producto(id_producto, nombre, descripcion, cantidad, precio, categoria):
    """Actualiza los datos de un producto existente segun su id."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE productos
            SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
            WHERE id = ?
        """,
            (nombre, descripcion, cantidad, precio, categoria, id_producto),
        )
        conn.commit()
        return cursor.rowcount > 0


def eliminar_producto(id_producto):
    """Elimina un producto de la tabla segun su id."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
        conn.commit()
        return cursor.rowcount > 0


def reporte_bajo_stock(limite):
    """Devuelve productos con cantidad menor o igual al límite indicado."""
    with conectar() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad ASC",
            (limite,),
        )
        return cursor.fetchall()
