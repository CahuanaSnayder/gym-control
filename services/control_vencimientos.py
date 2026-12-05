from datetime import date

from database.conexion_bd import get_connection as conexion
from models.membresia import estado_membresia
from services.gestion_pagos import total_ingresos

def verificar_vencimientos(filtro: str = "Todos") -> list[dict]:
    """Ultima memebresia de cada ciente con su estado calculdado con la fecha actual."""
    with conexion() as con:
        filas = con.execute(
            "SELECT c.dni, c.nombres || ' ' || c.apellidos AS cliente, p.nombre AS plan, "
            "m.fecha_inicio, m.fecha_vencimiento FROM clientes c "
            "LEFT JOIN membresias m ON m.id = ("
            "SELECT id FROM membresias WHERE id_cliente = c.id "
            "ORDER BY fecha_vencimiento DESC LIMIT 1) "
            "LEFT JOIN planes p ON p.id = m.id_plan "
            "ORDER BY m.fecha_vencimiento"
        ).fetchall()
        hoy, resultado = date.today(), []
        for f in filas:
            venc = date.fromisoformat(f["fecha_vencimiento"]) if f["fecha_vencimiento"] else None
            estado = estado_membresia(venc, hoy)
            if filtro != "Todos" and estado != filtro:
                continue
            resultado.append({
                "dni": f["dni"], "cliente": f["cliente"], "plan": f["plan"] or "-",
                "inicio": f["fecha_inicio"] or "-", "vencimiento": f["fecha_vencimiento"] or "-",
                "dias": (venc-hoy).days if venc else "-", "estado": estado,
            })
    return resultado
        
def consultar_socio(dni: str) -> dict | None:
    """Datos que el propio socio puede ver con su DNI (solo lectura)."""
    with conexion() as con:
        cliente = con.execute(
            "SELECT id, nombres, apellidos FROM clientes WHERE dni = ?", (dni,)).fetchone()
        if cliente is None:
            return None
        m = con.execute(
            "SELECT m.fecha_inicio, m.fecha_vencimiento, p.nombre AS plan "
            "FROM membresias m JOIN planes p ON p.id = m.id_plan "
            "WHERE m.id_cliente = ? ORDER BY m.fecha_vencimiento DESC LIMIT 1",
            (cliente["id"],)).fetchone()
        pendientes = con.execute(
            "SELECT COUNT(*) FROM pagos WHERE id_cliente = ? AND estado_pago = 'Pendiente'",
            (cliente["id"],)).fetchone()[0]
    venc = date.fromisoformat(m["fecha_vencimiento"]) if m else None
    return {
        "nombre": f"{cliente['nombres']} {cliente['apellidos']}",
        "plan": m["plan"] if m else "-",
        "inicio": m["fecha_inicio"] if m else "-",
        "vencimiento": m["fecha_vencimiento"] if m else "-",
        "dias": (venc - date.today()).days if venc else None,
        "estado": estado_membresia(venc),
        "pendientes": pendientes,
    }


def listar_membresias_vencidas():
    return verificar_vencimientos("Vencida")


def listar_proximos_vencimientos():
    return verificar_vencimientos("Próxima a vencer")


def resumen() -> dict:
    todos = verificar_vencimientos()

    def conteo(estado):
        return sum(1 for item in todos if item["estado"] == estado)

    return {
        "total_clientes": len(todos),
        "activas": conteo("Activa"),
        "proximas": conteo("Próxima a vencer"),
        "vencidas": conteo("Vencida"),
        "sin_membresia": conteo("Sin membresía"),
        "ingresos": total_ingresos(),
    }
            