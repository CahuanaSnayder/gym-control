from tkinter import ttk

from services import control_vencimientos as cv
from ui.estilos import Vista, crear_combo, crear_tabla, llenar, tarjeta

FILTROS = ["Todos", "Activa", "Próxima a vencer", "Vencida", "Sin membresía"]


class VistaVencimientos(Vista):
    def __init__(self, padre):
        super().__init__(padre)

        panel = tarjeta(self, "Estado de las membresías", expand=True, pady=0)

        barra = ttk.Frame(panel, style="Card.TFrame")
        barra.pack(fill="x")
        self.v_filtro, combo = crear_combo(barra, "Filtrar por estado", 0, 0, FILTROS, 20)
        self.v_filtro.set("Todos")
        combo.bind("<<ComboboxSelected>>", self._cambio_filtro)

        barra.columnconfigure(1, weight=2)
        self.lbl_total = ttk.Label(barra, text="0 registros", style="CardMuted.TLabel")
        self.lbl_total.grid(row=1, column=1, sticky="e", pady=(0, 14))

        self.tabla = crear_tabla(panel, [
            ("cliente", "Cliente", 200),
            ("dni", "DNI", 100),
            ("plan", "Plan", 110),
            ("inicio", "Inicio", 100),
            ("venc", "Vencimiento", 110),
            ("dias", "Días restantes", 110),
            ("estado", "Estado", 140),
        ])

    def _cambio_filtro(self, event):
        if event:
            self.refrescar()

    def refrescar(self):
        datos = cv.verificar_vencimientos(self.v_filtro.get())
        filas = [
            (
                d["cliente"], d["dni"], d["plan"], d["inicio"],
                d["vencimiento"], d["dias"], d["estado"],
            )
            for d in datos
        ]
        llenar(self.tabla, filas, col_estado=6)
        cantidad = len(filas)
        self.lbl_total.configure(text=f"{cantidad} registro{'s' if cantidad != 1 else ''}")