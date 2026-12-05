import sqlite3
from datetime import date

from database.conexion_bd import get_connection as conexion
from models.membresia import Plan, estado_membresia

def listar_planes() -> list[Plan]:
    with conexion() as con:
        filas = con.execute("SELECT * FROM planes ORDER BY meses").fetchall()
        return [Plan(**dict(fila))for fila in filas]
    
def guardar_plan(plan: Plan):
    plan.validar()
    try:
        with conexion() as con:
            if plan.id:
                con.execute("UPDATE planes SET nombre=?, meses=?, precio=? WHERE id=?", (plan.nombre, plan.meses, plan.precio, plan.id))
            else:
                con.execute("INSERT INTO planes (nombre, meses, precio) VALUES (?, ?, ?)", (plan.nombre, plan.meses, plan.precio))
    except sqlite3.IntegrityError:
        raise ValueError("El nombre del plan ya existe.")
    
def historial_membresias() -> list[tuple]:
    """(cliente, dni, plan, inicio, vencimiento, estado)"""
    with conexion() as con:
        filas = con.execute(
            "SELECT c.nombres || ' ' || c.apellidos AS cliente, c.dni, p.nombre AS plan, "
            "m.fecha_inicio, m.fecha_vencimiento FROM membresias m "
            "JOIN clientes c ON c.id = m.id_cliente "
            "JOIN planes p ON p.id = m.id_plan "
            "ORDER BY m.fecha_vencimiento DESC"
        ).fetchall()
        hoy = date.today()
        return [
            (
                f["cliente"], f["dni"], f["plan"], f["fecha_inicio"],
                f["fecha_vencimiento"],
                estado_membresia(date.fromisoformat(f["fecha_vencimiento"]), hoy),
            )
            for f in filas
        ]