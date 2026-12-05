import re
from dataclasses import dataclass, field
from datetime import date

@dataclass
class Cliente:
    nombres: str
    apellidos: str
    dni: str
    telefono: str = ""
    correo: str = ""
    fecha_registro: str = field(default_factory=lambda: date.today().isoformat())
    id: int | None = None
    
    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}"
    
    def validar(self):
        if not self.nombres.strip() or not self.apellidos.strip():
            raise ValueError("Los nombres y apellidos no pueden estar vacíos.")
        if not re.fullmatch(r"\d{8}", self.dni):
            raise ValueError("El DNI debe tener 8 dígitos.")
        if self.telefono and not re.fullmatch(r"\+?\d{9}", self.telefono):
            raise ValueError("El teléfono debe tener entre 9 dígitos, opcionalmente con un '+' al inicio.")
        if self.correo and not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", self.correo):
            raise ValueError("El correo electrónico no es válido.")