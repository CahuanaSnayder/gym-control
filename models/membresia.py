import calendar
from dataclasses import dataclass
from datetime import date

from config import DIAS_ALERTA

def sumar_meses(fecha: date, meses: int) -> date:
    """Suma meses calendario (01/11 + 1 mes = 01/12; 31/01 + 1 mes = 28/02)."""
    if not isinstance(fecha, date):
        raise TypeError("fecha debe ser una instancia de date")

    indice = fecha.month - 1 + meses
    anio = fecha.year + indice // 12
    mes = indice % 12 + 1
    dia = min(fecha.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)

def estado_membresia(vencimiento: date | None, hoy: date | None = None) -> str:
    hoy = hoy or date.today()
    if vencimiento is None:
        return "Sin membresía"
    if vencimiento < hoy:
        return "Vencida"
    if (vencimiento - hoy).days <= DIAS_ALERTA:
        return "Próxima a vencer"
    return "Activa"

@dataclass
class Plan:
    nombre: str
    meses: int
    precio: float
    id: int | None = None
    
    def validar (self):
        if not self.nombre.strip():
            raise ValueError("El nombre del plan no puede estar vacío.")
        if self.meses <= 0:
            raise ValueError("La duración del plan debe ser mayor a 0 meses.")
        if self.precio <= 0:
            raise ValueError("El precio del plan debe ser mayor a 0.")
        
@dataclass
class Membresia:
    id_cliente: int
    id_plan: int
    fecha_inicio: str
    fecha_vencimiento: str
    id: int | None = None

    @property
    def estado(self) -> str:
        vencimiento = None
        if self.fecha_vencimiento:
            vencimiento = date.fromisoformat(self.fecha_vencimiento)
        return estado_membresia(vencimiento)