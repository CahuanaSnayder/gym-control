import tkinter as tk
from tkinter import messagebox, ttk

from config import ESTADOS_PAGO, METODOS_PAGO
from services import gestion_clientes as gc
from services import gestion_membresia as gm
from services import gestion_pagos as gp
from ui.estilos import (Vista, boton, crear_campo, crear_combo, crear_tabla,
                        llenar, tarjeta)


class VistaPagos(Vista):
    def __init__(self, padre):
        super().__init__(padre)
        self.clientes, self.planes = {}, {}

        # Formulario 
        panel = tarjeta(self, "Registrar pago")
        form = ttk.Frame(panel, style="Card.TFrame")
        form.pack(fill="x")
        self.v_cliente, self.c_cliente = crear_combo(form, "Cliente", 0, 0, ancho=34)
        self.v_plan, self.c_plan = crear_combo(form, "Membresía", 0, 1, ancho=24)
        self.v_monto = crear_campo(form, "Monto (S/)", 0, 2, 10)
        self.v_metodo, _ = crear_combo(form, "Método", 1, 0, METODOS_PAGO, 20)
        self.v_estado, _ = crear_combo(form, "Estado", 1, 1, ESTADOS_PAGO, 20)
        self.v_metodo.set(METODOS_PAGO[0])
        self.v_estado.set(ESTADOS_PAGO[0])
        self.c_plan.bind("<<ComboboxSelected>>", self._autocompletar_monto)
        boton(form, "Registrar pago", self.registrar).grid(
            row=3, column=2, sticky="ew", padx=(16, 0), pady=(0, 14))

        # Historial 
        historial = tarjeta(self, "Historial de pagos", expand=True, pady=0)
        ttk.Label(historial, text="Buscar por DNI o nombre",
                  style="Campo.TLabel").pack(anchor="w", pady=(0, 4))

        buscador = ttk.Frame(historial, style="Card.TFrame")
        buscador.pack(fill="x", pady=(0, 14))
        boton(buscador, "Confirmar pago pendiente", self.confirmar,
              "Secundario.TButton").pack(side="right", padx=(16, 0))
        self.v_buscar = tk.StringVar()
        self.v_buscar.trace_add("write", lambda *_: self._cargar_historial())
        ttk.Entry(buscador, textvariable=self.v_buscar).pack(
            side="left", fill="x", expand=True)

        self.tabla = crear_tabla(historial, [
            ("id", "Cód.", 55), ("cliente", "Cliente", 190), ("dni", "DNI", 90), ("plan", "Membresía", 110),
            ("monto", "Monto (S/)", 90), ("fecha", "Fecha", 100), ("metodo", "Método", 90), ("estado", "Estado", 100),
        ])

    def refrescar(self):
        self.clientes = {f"{c.dni} - {c.nombre_completo}": c.id for c in gc.buscar_cliente("")}
        self.planes = {f"{p.nombre} ({p.meses} m)": p for p in gm.listar_planes()}
        self.c_cliente["values"] = list(self.clientes)
        self.c_plan["values"] = list(self.planes)
        self._cargar_historial()

    def _cargar_historial(self):
        filas = [(f[0], f[1], f[2], f[3], f"{f[4]:.2f}", f[5], f[6], f[7])
                 for f in gp.listar_historial(self.v_buscar.get())]
        llenar(self.tabla, filas, col_estado=7)

    def _autocompletar_monto(self, evento):
        plan = self.planes.get(evento.widget.get())
        if plan:
            self.v_monto.set(f"{plan.precio:.2f}")

    def registrar(self):
        id_cliente = self.clientes.get(self.v_cliente.get())
        plan = self.planes.get(self.v_plan.get())
        if id_cliente is None or plan is None:
            messagebox.showwarning("Pagos", "Seleccione un cliente y una membresía.")
            return
        try:
            monto = float(self.v_monto.get()) if self.v_monto.get().strip() else None
            gp.registrar_pago(id_cliente, plan.id, self.v_metodo.get(), self.v_estado.get(), monto)
        except ValueError as e:
            messagebox.showwarning("Pagos", str(e))
            return
        messagebox.showinfo("Pagos", "Pago registrado correctamente.")
        self.v_monto.set("")
        self._cargar_historial()

    def confirmar(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showinfo("Pagos", "Seleccione un pago pendiente en la tabla.")
            return
        try:
            gp.confirmar_pago(int(self.tabla.item(sel[0], "values")[0]))
        except ValueError as e:
            messagebox.showwarning("Pagos", str(e))
            return
        messagebox.showinfo("Pagos", "Pago confirmado y membresía activada.")
        self._cargar_historial()