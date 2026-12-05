from datetime import date
from tkinter import ttk

from services import control_vencimientos as cv
from services import gestion_pagos as gp
from ui.estilos import (ACCENT, DANGER, INFO, OK, WARN, Kpi, Vista, boton,
                        crear_campo, crear_tabla, llenar, tarjeta)


class VistaReportes(Vista):
    def __init__(self, padre):
        super().__init__(padre)

        # ── Indicadores ──
        fila = ttk.Frame(self)
        fila.pack(fill="x", pady=(0, 16))
        self.kpis = {}
        indicadores = [("Clientes", INFO), ("Activas", OK),
                       ("Próximas a vencer", WARN), ("Vencidas", DANGER),
                       ("Ingresos totales", ACCENT)]
        for i, (clave, color) in enumerate(indicadores):
            fila.columnconfigure(i, weight=1, uniform="kpi")
            kpi = Kpi(fila, clave, color)
            kpi.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 16, 0))
            self.kpis[clave] = kpi

        # Consulta por periodo
        panel = tarjeta(self, "Pagos por periodo", expand=True, pady=0)
        filtro = ttk.Frame(panel, style="Card.TFrame")
        filtro.pack(fill="x")
        self.v_desde = crear_campo(filtro, "Desde (AAAA-MM-DD)", 0, 0, 14)
        self.v_hasta = crear_campo(filtro, "Hasta (AAAA-MM-DD)", 0, 1, 14)
        boton(filtro, "Consultar", self.consultar).grid(
            row=1, column=2, sticky="ew", padx=(16, 0), pady=(0, 14))

        resumen = ttk.Frame(filtro, style="Card.TFrame")
        resumen.grid(row=0, column=3, rowspan=2, sticky="e", padx=(16, 0))
        filtro.columnconfigure(3, weight=2, uniform="")
        ttk.Label(resumen, text="Ingresos del periodo",
                  style="CardMuted.TLabel").pack(anchor="e")
        self.lbl_total = ttk.Label(resumen, text="S/ 0.00", style="CardValor.TLabel")
        self.lbl_total.pack(anchor="e")

        self.tabla = crear_tabla(panel, [
            ("id", "Cód.", 55), ("cliente", "Cliente", 200), ("dni", "DNI", 90), ("plan", "Membresía", 110),
            ("monto", "Monto (S/)", 90), ("fecha", "Fecha", 100), ("metodo", "Método", 90), ("estado", "Estado", 100),
        ])

    def refrescar(self):
        r = cv.resumen()
        valores = {"Clientes": r["total_clientes"], "Activas": r["activas"],
                   "Próximas a vencer": r["proximas"], "Vencidas": r["vencidas"],
                   "Ingresos totales": f"S/ {r['ingresos']:.2f}"}
        for clave, kpi in self.kpis.items():
            kpi.set(valores[clave])
        if not self.v_desde.get():
            self.v_desde.set(date.today().replace(day=1).isoformat())
            self.v_hasta.set(date.today().isoformat())
        self.consultar()

    def consultar(self):
        desde, hasta = self.v_desde.get().strip() or None, self.v_hasta.get().strip() or None
        filas = [(f[0], f[1], f[2], f[3], f"{f[4]:.2f}", f[5], f[6], f[7])
                 for f in gp.listar_historial("", desde, hasta)]
        llenar(self.tabla, filas, col_estado=7)
        self.lbl_total.configure(text=f"S/ {gp.total_ingresos(desde, hasta):.2f}")