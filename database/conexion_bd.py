import sqlite3
from contextlib import contextmanager

from config import DB_PATH, PLANES_INICIALES

SCHEMA = """
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombres TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    dni TEXT NOT NULL UNIQUE,
    telefono TEXT,
    correo TEXT,
    fecha_registro TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS planes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    meses INTEGER NOT NULL CHECK (meses > 0),
    precio REAL NOT NULL CHECK (precio > 0)
);
CREATE TABLE IF NOT EXISTS membresias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
    id_plan INTEGER NOT NULL REFERENCES planes(id),
    fecha_inicio TEXT NOT NULL,
    fecha_vencimiento TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pagos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
    id_plan INTEGER NOT NULL REFERENCES planes(id),
    monto REAL NOT NULL CHECK (monto > 0),
    fecha_pago TEXT NOT NULL,
    metodo_pago TEXT NOT NULL,
    estado_pago TEXT NOT NULL CHECK (estado_pago IN ('Pendiente', 'Pagado'))
);
CREATE INDEX IF NOT EXISTS idx_membresias_id_cliente ON membresias(id_cliente);
CREATE INDEX IF NOT EXISTS idx_pagos_cliente ON pagos(id_cliente);
"""

@contextmanager
def get_connection():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys = ON")
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def inicializar_bd():
    with get_connection() as con:
        con.executescript(SCHEMA)
        if con.execute("SELECT COUNT(*) FROM planes").fetchone()[0] == 0:
            con.executemany("INSERT INTO planes(nombre, meses, precio) VALUES (?, ?, ?)", PLANES_INICIALES)
        