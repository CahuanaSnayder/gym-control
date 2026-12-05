from tkinter import messagebox, ttk

from models.membresia import Plan
from services import gestion_membresia as gm
from ui.estilos import Vista, boton, crear_campo, crear_tabla, llenar, tarjeta


class VistaMembresias(Vista):
    def __init__(self, padre):
        super().__init__(padre)
        self.id_sel = None

        # Fila superior: formulario + planes 
        arriba = ttk.Frame(self)
        arriba.pack(fill="x")
        arriba.columnconfigure(0, weight=2, uniform="arriba")
        arriba.columnconfigure(1, weight=3, uniform="arriba")

        izq = ttk.Frame(arriba)
        izq.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        der = ttk.Frame(arriba)
        der.grid(row=0, column=1, sticky="nsew")

        self.panel = tarjeta(izq, "Nuevo plan", expand=True)
        form = ttk.Frame(self.panel, style="Card.TFrame")
        form.pack(fill="x")
        self.v_nombre = crear_campo(form, "Plan", 0, 0, span=2)
        self.v_meses = crear_campo(form, "Duración (meses)", 1, 0, 8)
        self.v_precio = crear_campo(form, "Precio (S/)", 1, 1, 10)

        acciones = ttk.Frame(form, style="Card.TFrame")
        acciones.grid(row=4, column=0, columnspan=2, sticky="ew")
        boton(acciones, "Guardar plan", self.guardar).pack(
            side="left", fill="x", expand=True)
        boton(acciones, "Nuevo", self.limpiar, "Secundario.TButton").pack(
            side="left", fill="x", expand=True, padx=(8, 0))

        planes = tarjeta(der, "Planes disponibles", expand=True)
        self.t_planes = crear_tabla(planes, [
            ("id", "Cód.", 60), ("nombre", "Plan", 200),
            ("meses", "Duración (meses)", 140), ("precio", "Precio (S/)", 120),
        ], altura=5)
        self.t_planes.bind("<<TreeviewSelect>>", self._seleccionar)

        # Membresías asignadas
        asignadas = tarjeta(self, "Membresías asignadas", expand=True, pady=0)
        self.t_membresias = crear_tabla(asignadas, [
            ("cliente", "Cliente", 200), ("dni", "DNI", 100), ("plan", "Plan", 120),
            ("inicio", "Inicio", 110), ("venc", "Vencimiento", 110), ("estado", "Estado", 130),
        ])

    def refrescar(self):
        planes = gm.listar_planes()
        llenar(self.t_planes, [(p.id, p.nombre, p.meses, f"{p.precio:.2f}") for p in planes])
        llenar(self.t_membresias, gm.historial_membresias(), col_estado=5)

    def _seleccionar(self, _evento=None):
        sel = self.t_planes.selection()
        if sel:
            v = self.t_planes.item(sel[0], "values")
            self.id_sel = int(v[0])
            self.v_nombre.set(v[1]); self.v_meses.set(v[2]); self.v_precio.set(v[3])
            self.panel.titulo.configure(text="Editar plan")

    def limpiar(self):
        self.id_sel = None
        for var in (self.v_nombre, self.v_meses, self.v_precio):
            var.set("")
        self.t_planes.selection_remove(self.t_planes.selection())
        self.panel.titulo.configure(text="Nuevo plan")

    def guardar(self):
        try:
            meses, precio = int(self.v_meses.get()), float(self.v_precio.get())
        except ValueError:
            messagebox.showwarning("Datos no válidos", "Ingrese números válidos en duración y precio.")
            return
        try:
            gm.guardar_plan(Plan(self.v_nombre.get(), meses, precio, self.id_sel))
        except ValueError as e:
            messagebox.showwarning("Datos no válidos", str(e))
            return
        self.limpiar()
        self.refrescar()