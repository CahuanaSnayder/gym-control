import sqlite3

from database.conexion_bd import get_connection as conexion
from models.cliente import Cliente

def registrar_cliente(cliente: Cliente) -> int:
    cliente.validar()
    try:
        with conexion() as con:
            cur = con.execute(
                "INSERT INTO clientes (nombres, apellidos, dni, telefono, correo, fecha_registro) VALUES (?, ?, ?, ?, ?, ?)",
                (cliente.nombres, cliente.apellidos, cliente.dni, cliente.telefono, cliente.correo, cliente.fecha_registro
                 )
            )
            return cur.lastrowid
    except sqlite3.IntegrityError as error:
        raise ValueError("Ya existe un cliente con ese DNI") from error
    
def modificar_cliente(cliente: Cliente) -> None:
    cliente.validar()
    try:
        with conexion() as con:
            con.execute(
                "UPDATE clientes SET nombres = ?, apellidos = ?, dni = ?, telefono = ?, correo = ? WHERE id = ?",
                (cliente.nombres, cliente.apellidos, cliente.dni, cliente.telefono.strip(), cliente.correo, cliente.id)
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("Ya existe un cliente con ese DNI") from error


def eliminar_cliente(id_cliente: int) -> None:
    with conexion() as con:
        con.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))


def buscar_cliente(texto: str = "") -> list[Cliente]:
    like = f"%{texto.strip()}%"
    with conexion() as con:
        filas = con.execute(
            "SELECT * FROM clientes WHERE dni LIKE ? OR nombres LIKE ? OR apellidos LIKE ? "
            "OR (nombres || ' ' || apellidos) LIKE ? ORDER BY apellidos, nombres",
            (like, like, like, like),
        ).fetchall()
        return [Cliente(**dict(fila)) for fila in filas]