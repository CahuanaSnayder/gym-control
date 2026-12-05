from dataclasses import dataclass
from datetime import date

@dataclass
class Pago:
    id_cliente: int
    id_plan: int
    monto: float
    metodo_pago: str
    estado_pago: str = "Pagado"
    fecha_pagado: str = ""
    id: int | None = None
    
    def __post_init__(self):
        if not self.fecha_pagado or not self.fecha_pagado.strip():
            self.fecha_pagado = date.today().isoformat()