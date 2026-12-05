"""Pantalla de consulta para el socio: escribe su DNI y ve su membresía (solo lectura)."""

import re
import tkinter as tk
from datetime import date
from tkinter import ttk

from services import control_vencimientos as cv
from ui.estilos import CARD, COLOR_ESTADO, FUENTE, MUTED, TEXT, Vista, boton, tarjeta

SEGUNDOS_VISIBLE = 20  # luego se borra para que el siguiente socio no vea los datos


class VistaSocio(Vista):
    def __init__(self, padre):
        super().__init__(padre)
        self._temporizador = None

        # Ingreso del DNI
        caja = tarjeta(self, "Consulta tu membresía")
        ttk.Label(caja, text="Escribe tu DNI y presiona Consultar (o Enter).",
                  style="CardMuted.TLabel").pack(anchor="w", pady=(0, 10))
        fila = ttk.Frame(caja, style="Card.TFrame")
        fila.pack(fill="x")
        self.v_dni = tk.StringVar()
        self.entrada = ttk.Entry(fila, textvariable=self.v_dni, width=16,
                                 font=(FUENTE, 16))
        self.entrada.pack(side="left")
        self.entrada.bind("<Return>", lambda _e: self.consultar())
        boton(fila, "Consultar", self.consultar).pack(side="left", padx=(12, 0))
        boton(fila, "Limpiar", self.limpiar, "Secundario.TButton").pack(
            side="left", padx=(8, 0))

        # Resultado
        resultado = tarjeta(self, expand=True, pady=0)
        self.lbl_nombre = tk.Label(resultado, bg=CARD, fg=TEXT, anchor="w",
                                   font=(FUENTE, 18, "bold"))
        self.lbl_nombre.pack(fill="x")
        self.lbl_estado = tk.Label(resultado, bg=CARD, anchor="w",
                                   font=(FUENTE, 26, "bold"))
        self.lbl_estado.pack(fill="x", pady=(6, 2))
        self.lbl_dias = tk.Label(resultado, bg=CARD, fg=TEXT, anchor="w",
                                 font=(FUENTE, 13))
        self.lbl_dias.pack(fill="x", pady=(0, 14))
        self.lbl_detalle = tk.Label(resultado, bg=CARD, fg=MUTED, anchor="w",
                                    justify="left", font=(FUENTE, 11))
        self.lbl_detalle.pack(fill="x")
        self.limpiar()

    def refrescar(self):
        self.limpiar()

    def _mostrar(self, nombre="", estado="", color=TEXT, dias="", detalle=""):
        self.lbl_nombre.config(text=nombre)
        self.lbl_estado.config(text=estado, fg=color)
        self.lbl_dias.config(text=dias)
        self.lbl_detalle.config(text=detalle)

    def limpiar(self):
        if self._temporizador:
            self.after_cancel(self._temporizador)
            self._temporizador = None
        self.v_dni.set("")
        self._mostrar(detalle="Aquí aparecerá el estado de tu membresía.")
        self.entrada.focus_set()

    def consultar(self):
        dni = self.v_dni.get().strip()
        if not re.fullmatch(r"[0-9]{8}", dni):
            self._mostrar(estado="DNI no válido", color=COLOR_ESTADO["Vencida"],
                          detalle="El DNI debe tener 8 dígitos.")
            return
        socio = cv.consultar_socio(dni)
        if socio is None:
            self._mostrar(estado="No registrado", color=MUTED,
                          detalle="No encontramos ese DNI. Acércate a recepción para inscribirte.")
        else:
            self._mostrar_socio(socio)
        self.v_dni.set("")  # el DNI no queda escrito en pantalla
        if self._temporizador:
            self.after_cancel(self._temporizador)
        self._temporizador = self.after(SEGUNDOS_VISIBLE * 1000, self.limpiar)

    def _mostrar_socio(self, s):
        estado, dias = s["estado"], s["dias"]
        if dias is None:
            texto_dias = "Aún no tienes una membresía activa."
        elif dias > 1:
            texto_dias = f"Te quedan {dias} días."
        elif dias == 1:
            texto_dias = "Tu membresía vence mañana."
        elif dias == 0:
            texto_dias = "Tu membresía vence hoy."
        else:
            atraso = -dias
            texto_dias = f"Venció hace {atraso} día{'s' if atraso != 1 else ''}."
        if estado == "Sin membresía":
            texto_dias += " Acércate a recepción para activar tu plan."
        elif estado in ("Próxima a vencer", "Vencida"):
            texto_dias += " Acércate a recepción para renovar."

        detalle = (f"Plan: {s['plan']}\n"
                   f"Inicio: {_fecha(s['inicio'])}\n"
                   f"Vencimiento: {_fecha(s['vencimiento'])}")
        if s["pendientes"]:
            detalle += (f"\nTienes {s['pendientes']} pago(s) pendiente(s) de confirmar "
                        "en recepción.")
        self._mostrar(f"Hola, {s['nombre']}", f"●  {estado}",
                      COLOR_ESTADO.get(estado, TEXT), texto_dias, detalle)


def _fecha(iso: str) -> str:
    try:
        return date.fromisoformat(iso).strftime("%d/%m/%Y")
    except ValueError:
        return iso
