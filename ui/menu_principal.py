import tkinter as tk
from datetime import date
from tkinter import ttk

from ui.estilos import (ACCENT, BORDE, CARD, FUENTE, MUTED, SIDEBAR,
                        SIDEBAR_ACTIVO, SIDEBAR_HOVER, SIDEBAR_TEXTO, TEXT,
                        aplicar_tema, boton)
from ui.vista_clientes import VistaClientes
from ui.vista_membresias import VistaMembresias
from ui.vista_pagos import VistaPagos
from ui.vista_reportes import VistaReportes
from ui.vista_socio import VistaSocio
from ui.vista_vencimientos import VistaVencimientos

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# (nombre, icono, descripción, clase de la vista)
SECCIONES = [
    ("Clientes", "☻", "Registra y consulta a los socios del gimnasio", VistaClientes),
    ("Membresías", "★", "Administra los planes y las membresías asignadas", VistaMembresias),
    ("Pagos", "$", "Registra pagos y confirma los pendientes", VistaPagos),
    ("Vencimientos", "◷", "Controla quién está al día y quién está por vencer", VistaVencimientos),
    ("Reportes", "▥", "Resumen general e ingresos por periodo", VistaReportes),
    ("Consulta del socio", "◉", "El socio consulta su membresía con su DNI (solo lectura)", VistaSocio),
]


class ItemNavegacion(tk.Frame):
    """Opción del menú lateral con indicador, icono y efecto hover."""

    def __init__(self, padre, texto, icono, comando):
        super().__init__(padre, bg=SIDEBAR, cursor="hand2")
        self._activo = False

        self.barra = tk.Frame(self, bg=SIDEBAR, width=4)
        self.barra.pack(side="left", fill="y")
        self.icono = tk.Label(self, text=icono, bg=SIDEBAR, fg=SIDEBAR_TEXTO,
                              font=(FUENTE, 13), width=2)
        self.icono.pack(side="left", padx=(14, 4), pady=11)
        self.texto = tk.Label(self, text=texto, bg=SIDEBAR, fg=SIDEBAR_TEXTO,
                              font=(FUENTE, 11), anchor="w")
        self.texto.pack(side="left", fill="x", expand=True)

        for w in (self, self.icono, self.texto):
            w.bind("<Enter>", lambda _e: self._pintar(True))
            w.bind("<Leave>", lambda _e: self._pintar(False))
            w.bind("<Button-1>", lambda _e: comando())

    def activar(self, activo: bool) -> None:
        self._activo = activo
        self._pintar(False)

    def _pintar(self, hover: bool) -> None:
        if self._activo:
            fondo, fg, fg_icono, peso = SIDEBAR_ACTIVO, "#FFFFFF", ACCENT, "bold"
        elif hover:
            fondo, fg, fg_icono, peso = SIDEBAR_HOVER, "#E2E8F0", "#E2E8F0", "normal"
        else:
            fondo, fg, fg_icono, peso = SIDEBAR, SIDEBAR_TEXTO, SIDEBAR_TEXTO, "normal"

        self.configure(bg=fondo)
        self.barra.configure(bg=ACCENT if self._activo else fondo)
        self.icono.configure(bg=fondo, fg=fg_icono)
        self.texto.configure(bg=fondo, fg=fg, font=(FUENTE, 11, peso))


class MenuPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GYM CONTROL - Sistema de Gestión de Gimnasio")
        self.minsize(1000, 640)
        self._centrar(1180, 720)
        aplicar_tema(self)

        # Barra lateral 
        lateral = tk.Frame(self, bg=SIDEBAR, width=250)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)

        marca = tk.Frame(lateral, bg=SIDEBAR)
        marca.pack(fill="x", padx=20, pady=(26, 28))
        logo = tk.Canvas(marca, width=40, height=40, bg=SIDEBAR,
                         highlightthickness=0)
        logo.pack(side="left")
        logo.create_rectangle(1, 13, 5, 27, fill=ACCENT, outline="")
        logo.create_rectangle(35, 13, 39, 27, fill=ACCENT, outline="")
        logo.create_rectangle(6, 8, 12, 32, fill="#FFFFFF", outline="")
        logo.create_rectangle(28, 8, 34, 32, fill="#FFFFFF", outline="")
        logo.create_rectangle(12, 18, 28, 22, fill=ACCENT, outline="")

        textos = tk.Frame(marca, bg=SIDEBAR)
        textos.pack(side="left", padx=(12, 0))
        tk.Label(textos, text="GYM CONTROL", bg=SIDEBAR, fg="#FFFFFF",
                 font=(FUENTE, 14, "bold"), anchor="w").pack(anchor="w")
        tk.Label(textos, text="Gestión de gimnasio", bg=SIDEBAR,
                 fg=SIDEBAR_TEXTO, font=(FUENTE, 9), anchor="w").pack(anchor="w")

        # Área principal 
        principal = ttk.Frame(self)
        principal.pack(side="right", fill="both", expand=True)

        cabecera = tk.Frame(principal, height=78, bg=CARD)
        cabecera.pack(fill="x")
        cabecera.pack_propagate(False)
        tk.Frame(principal, height=1, bg=BORDE).pack(fill="x")

        izquierda = tk.Frame(cabecera, bg=CARD)
        izquierda.pack(side="left", padx=28, fill="y")
        self.titulo_vista = tk.Label(izquierda, text="", bg=CARD, fg=TEXT,
                                     font=(FUENTE, 18, "bold"), anchor="w")
        self.titulo_vista.pack(anchor="w", pady=(14, 0))
        self.desc_vista = tk.Label(izquierda, text="", bg=CARD, fg=MUTED,
                                   font=(FUENTE, 10), anchor="w")
        self.desc_vista.pack(anchor="w")

        hoy = date.today()
        fecha = f"{DIAS[hoy.weekday()]}, {hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}"
        tk.Label(cabecera, text=fecha, bg=CARD, fg=MUTED,
                 font=(FUENTE, 10)).pack(side="right", padx=28)

        self.contenedor = ttk.Frame(principal, padding=(26, 22, 26, 22))
        self.contenedor.pack(fill="both", expand=True)

        # Vistas y navegación 
        self.vistas = {}
        self.botones_menu = {}
        self.descripciones = {}
        for nombre, icono, descripcion, clase in SECCIONES:
            vista = clase(self.contenedor)
            vista.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.vistas[nombre] = vista
            self.descripciones[nombre] = descripcion

            item = ItemNavegacion(lateral, nombre, icono,
                                  lambda n=nombre: self.mostrar(n))
            item.pack(fill="x", padx=(0, 12), pady=2)
            self.botones_menu[nombre] = item

        # Pie de la barra lateral
        pie = tk.Frame(lateral, bg=SIDEBAR)
        pie.pack(side="bottom", fill="x", pady=(0, 20))
        tk.Frame(pie, bg=SIDEBAR_ACTIVO, height=1).pack(fill="x", padx=20, pady=(0, 16))
        boton(pie, "Salir", self.destroy, "Salir.TButton").pack(fill="x", padx=20)
        tk.Label(pie, text="Versión 1.0", bg=SIDEBAR, fg=SIDEBAR_TEXTO,
                 font=(FUENTE, 8)).pack(pady=(12, 0))

        self.mostrar("Clientes")

    def _centrar(self, ancho, alto):
        x = (self.winfo_screenwidth() - ancho) // 2
        y = max(0, (self.winfo_screenheight() - alto) // 2 - 20)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def mostrar(self, nombre):
        vista = self.vistas[nombre]
        vista.refrescar()
        vista.tkraise()
        self.titulo_vista.configure(text=nombre)
        self.desc_vista.configure(text=self.descripciones[nombre])

        for nombre_boton, item in self.botones_menu.items():
            item.activar(nombre_boton == nombre)