from datetime import date
import sqlite3

from config import ESTADOS_PAGO, METODOS_PAGO
from database.conexion_bd import get_connection as conexion
from models.membresia import sumar_meses


def _activar_membresia(
    con: sqlite3.Connection, id_cliente: int, id_plan: int, meses: int, fecha_pago: date
) -> None:
    """Activa o renueva. Si renueva antes de vencer, suma desde el vencimiento anterior."""
    ultimo = con.execute(
        "SELECT MAX(fecha_vencimiento) FROM membresias WHERE id_cliente=?", (id_cliente,)
    ).fetchone()[0]
    inicio = fecha_pago
    if ultimo and date.fromisoformat(ultimo) > fecha_pago:
        inicio = date.fromisoformat(ultimo)
    vencimiento = sumar_meses(inicio, meses)
    con.execute(
        "INSERT INTO membresias(id_cliente, id_plan, fecha_inicio, fecha_vencimiento) "
        "VALUES (?, ?, ?, ?)",
        (id_cliente, id_plan, inicio.isoformat(), vencimiento.isoformat()),
    )


def registrar_pago(
    id_cliente: int,
    id_plan: int,
    metodo: str,
    estado: str = "Pagado",
    monto: float | None = None,
    fecha_pago: date | None = None,
) -> int:
    if metodo not in METODOS_PAGO:
        raise ValueError("Método de pago no válido.")
    if estado not in ESTADOS_PAGO:
        raise ValueError("Estado de pago no válido.")
    fecha_pago = fecha_pago or date.today()
    with conexion() as con:
        plan = con.execute("SELECT * FROM planes WHERE id = ?", (id_plan,)).fetchone()
        if plan is None:
            raise ValueError("El plan seleccionado no existe.")
        monto = plan["precio"] if monto is None else monto
        if monto <= 0:
            raise ValueError("El monto debe ser mayor que cero.")
        cur = con.execute(
            "INSERT INTO pagos(id_cliente, id_plan, monto, fecha_pago, metodo_pago, estado_pago) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (id_cliente, id_plan, monto, fecha_pago.isoformat(), metodo, estado),
        )
        if estado == "Pagado":
            _activar_membresia(con, id_cliente, id_plan, plan["meses"], fecha_pago)
        return cur.lastrowid


def confirmar_pago(id_pago: int) -> None:
    with conexion() as con:
        pago = con.execute(
            "SELECT p.*, pl.meses FROM pagos p "
            "JOIN planes pl ON pl.id = p.id_plan WHERE p.id = ?",
            (id_pago,),
        ).fetchone()
        if pago is None:
            raise ValueError("El pago no existe.")
        if pago["estado_pago"] == "Pagado":
            raise ValueError("Este pago ya está confirmado.")
        hoy = date.today()
        con.execute(
            "UPDATE pagos SET estado_pago = 'Pagado', fecha_pago = ? WHERE id = ?",
            (hoy.isoformat(), id_pago),
        )
        _activar_membresia(con, pago["id_cliente"], pago["id_plan"], pago["meses"], hoy)


def listar_historial(texto="", desde=None, hasta=None) -> list[tuple]:
    """(id, cliente, dni, plan, monto, fecha, metodo, estado)"""
    sql = (
        "SELECT p.id, c.nombres || ' ' || c.apellidos AS cliente, c.dni, pl.nombre AS plan, "
        "p.monto, p.fecha_pago, p.metodo_pago, p.estado_pago FROM pagos p "
        "JOIN clientes c ON c.id = p.id_cliente JOIN planes pl ON pl.id = p.id_plan "
        "WHERE (c.dni LIKE ? OR c.nombres LIKE ? OR c.apellidos LIKE ? "
        "OR (c.nombres || ' ' || c.apellidos) LIKE ?)"
    )
    like = f"%{texto.strip()}%"
    params = [like, like, like, like]
    if desde:
        sql += " AND p.fecha_pago >= ?"
        params.append(desde)
    if hasta:
        sql += " AND p.fecha_pago <= ?"
        params.append(hasta)
    sql += " ORDER BY p.fecha_pago DESC, p.id DESC"
    with conexion() as con:
        return [tuple(f) for f in con.execute(sql, params).fetchall()]


def total_ingresos(desde=None, hasta=None) -> float:
    sql, params = "SELECT COALESCE(SUM(monto), 0) FROM pagos WHERE estado_pago='Pagado'", []
    if desde:
        sql += " AND fecha_pago >= ?"
        params.append(desde)
    if hasta:
        sql += " AND fecha_pago <= ?"
        params.append(hasta)
    with conexion() as con:
        return con.execute(sql, params).fetchone()[0]