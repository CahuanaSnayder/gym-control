"""Tema visual y componentes reutilizables para la interfaz Tkinter."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Iterable, Sequence
from tkinter import ttk

#  Paleta 
FUENTE = "Segoe UI"

BG = "#F3F4F8"            # fondo del área de contenido
CARD = "#FFFFFF"          # tarjetas y tablas
BORDE = "#E3E6EE"         # bordes suaves
BORDE_CAMPO = "#CBD1DE"   # borde de campos de texto
TEXT = "#171B26"
MUTED = "#6B7385"

ACCENT = "#E8470F"        # naranja energía
ACCENT_HOVER = "#C93A08"
ACCENT_SOFT = "#FFE8DE"

SIDEBAR = "#11141C"
SIDEBAR_HOVER = "#1A1F2C"
SIDEBAR_ACTIVO = "#232A3D"
SIDEBAR_TEXTO = "#9AA3B8"

OK = "#16A34A"
WARN = "#D97706"
DANGER = "#DC2626"
DANGER_HOVER = "#B91C1C"
INFO = "#2563EB"

COLOR_ESTADO = {
    "Activa": OK,
    "Pagado": OK,
    "Próxima a vencer": WARN,
    "Pendiente": WARN,
    "Vencida": DANGER,
    "Sin membresía": MUTED,
}

_ANCLAS = {
    "id": "center", "dias": "center", "meses": "center",
    "monto": "e", "precio": "e",
}


# Tema global 
def _boton(e: ttk.Style, nombre: str, fondo: str, texto: str,
           hover: str, borde: str, borde_hover: str) -> None:
    e.configure(nombre, background=fondo, foreground=texto, bordercolor=borde,
                lightcolor=fondo, darkcolor=fondo, focuscolor=fondo,
                font=(FUENTE, 10, "bold"), padding=(16, 9), relief="flat",
                borderwidth=1)
    e.map(nombre,
          background=[("pressed", hover), ("active", hover)],
          bordercolor=[("pressed", borde_hover), ("active", borde_hover)],
          lightcolor=[("pressed", hover), ("active", hover)],
          darkcolor=[("pressed", hover), ("active", hover)],
          foreground=[("active", texto)])


def aplicar_tema(root: tk.Misc) -> ttk.Style:
    """Aplica el tema global y devuelve el objeto de estilos."""
    e = ttk.Style(root)
    if "clam" in e.theme_names():
        e.theme_use("clam")

    root.configure(bg=BG)
    root.option_add("*TCombobox*Listbox.background", CARD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_SOFT)
    root.option_add("*TCombobox*Listbox.selectForeground", TEXT)
    root.option_add("*TCombobox*Listbox.font", (FUENTE, 10))
    root.option_add("*TCombobox*Listbox.borderWidth", 0)

    e.configure(".", background=BG, foreground=TEXT, fieldbackground=CARD,
                font=(FUENTE, 10))

    # Contenedores y etiquetas
    e.configure("TFrame", background=BG)
    e.configure("Card.TFrame", background=CARD)
    e.configure("TLabel", background=BG, foreground=TEXT)
    e.configure("Titulo.TLabel", font=(FUENTE, 20, "bold"))
    e.configure("Card.TLabel", background=CARD)
    e.configure("CardTitulo.TLabel", background=CARD, font=(FUENTE, 13, "bold"))
    e.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
    e.configure("CardValor.TLabel", background=CARD, foreground=ACCENT,
                font=(FUENTE, 20, "bold"))
    e.configure("Campo.TLabel", background=CARD, foreground=MUTED,
                font=(FUENTE, 9, "bold"))
    e.configure("TSeparator", background=BORDE)

    # Campos de texto
    e.configure("TEntry", fieldbackground=CARD, foreground=TEXT,
                insertcolor=TEXT, bordercolor=BORDE_CAMPO,
                lightcolor=BORDE_CAMPO, darkcolor=BORDE_CAMPO,
                selectbackground=ACCENT, selectforeground="white",
                padding=(8, 7))
    e.map("TEntry",
          bordercolor=[("focus", ACCENT)],
          lightcolor=[("focus", ACCENT)],
          darkcolor=[("focus", ACCENT)])

    e.configure("TCombobox", fieldbackground=CARD, background=CARD,
                foreground=TEXT, bordercolor=BORDE_CAMPO,
                lightcolor=BORDE_CAMPO, darkcolor=BORDE_CAMPO,
                arrowcolor=MUTED, arrowsize=14, padding=(8, 7))
    e.map("TCombobox",
          fieldbackground=[("readonly", CARD)],
          background=[("readonly", CARD), ("active", CARD)],
          foreground=[("readonly", TEXT)],
          selectbackground=[("readonly", CARD)],
          selectforeground=[("readonly", TEXT)],
          bordercolor=[("focus", ACCENT)],
          lightcolor=[("focus", ACCENT)],
          darkcolor=[("focus", ACCENT)],
          arrowcolor=[("focus", ACCENT)])

    # Botones
    _boton(e, "TButton", ACCENT, "white", ACCENT_HOVER, ACCENT, ACCENT_HOVER)
    _boton(e, "Primario.TButton", ACCENT, "white", ACCENT_HOVER,
           ACCENT, ACCENT_HOVER)
    _boton(e, "Secundario.TButton", CARD, TEXT, BG, BORDE_CAMPO, MUTED)
    _boton(e, "Peligro.TButton", DANGER, "white", DANGER_HOVER,
           DANGER, DANGER_HOVER)
    _boton(e, "PeligroSuave.TButton", "#FEE2E2", DANGER, "#FECACA",
           "#FEE2E2", "#FECACA")
    _boton(e, "Salir.TButton", "#1E2433", "#E2E8F0", DANGER, "#1E2433", DANGER)

    # Tablas
    e.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    e.configure("Treeview", background=CARD, fieldbackground=CARD,
                foreground=TEXT, rowheight=36, borderwidth=0,
                font=(FUENTE, 10))
    e.map("Treeview",
          background=[("selected", ACCENT_SOFT)],
          foreground=[("selected", TEXT)])
    e.configure("Treeview.Heading", background="#F0F2F7", foreground="#4B5366",
                font=(FUENTE, 9, "bold"), padding=(10, 10), relief="flat",
                borderwidth=0, bordercolor="#F0F2F7", lightcolor="#F0F2F7",
                darkcolor="#F0F2F7")
    e.map("Treeview.Heading", background=[("active", "#E6E9F1")])

    # Barra de desplazamiento fina
    e.layout("Fino.Vertical.TScrollbar", [
        ("Vertical.Scrollbar.trough", {
            "sticky": "ns",
            "children": [("Vertical.Scrollbar.thumb",
                          {"expand": "1", "sticky": "nswe"})],
        })
    ])
    e.configure("Fino.Vertical.TScrollbar", background="#C9CFDC",
                troughcolor=CARD, bordercolor=CARD, lightcolor="#C9CFDC",
                darkcolor="#C9CFDC", gripcount=0, width=10)
    e.map("Fino.Vertical.TScrollbar", background=[("active", "#A9B1C4")])
    return e


#  Componentes 
class Vista(ttk.Frame):
    """Clase base para las pantallas que pueden actualizar su contenido."""

    def refrescar(self) -> None:
        """Las subclases pueden implementar este método."""


class Kpi(tk.Frame):
    """Indicador numérico con franja de color lateral."""

    def __init__(self, padre: tk.Misc, titulo_texto: str, color: str):
        super().__init__(padre, bg=BORDE)
        interior = tk.Frame(self, bg=CARD)
        interior.pack(fill="both", expand=True, padx=1, pady=1)
        tk.Frame(interior, bg=color, width=5).pack(side="left", fill="y")

        caja = tk.Frame(interior, bg=CARD)
        caja.pack(side="left", fill="both", expand=True, padx=16, pady=14)
        tk.Label(caja, text=titulo_texto, bg=CARD, fg=MUTED,
                 font=(FUENTE, 10), anchor="w").pack(fill="x")
        self.lbl_valor = tk.Label(caja, text="0", bg=CARD, fg=TEXT,
                                  font=(FUENTE, 20, "bold"), anchor="w")
        self.lbl_valor.pack(fill="x", pady=(4, 0))

    def set(self, valor: object) -> None:
        self.lbl_valor.configure(text=str(valor))


def titulo(padre: tk.Misc, texto: str) -> ttk.Label:
    """Crea un título estándar dentro del contenedor indicado."""
    etiqueta = ttk.Label(padre, text=texto, style="Titulo.TLabel")
    etiqueta.pack(anchor="w", pady=(0, 12))
    return etiqueta


def tarjeta(padre: tk.Misc, texto: str | None = None, expand: bool = False,
            pady: int | tuple[int, int] = (0, 16)) -> ttk.Frame:
    """Crea una tarjeta blanca con borde y devuelve su área de contenido.

    Si se indica `texto`, el título queda en `contenido.titulo`.
    """
    borde = tk.Frame(padre, bg=BORDE)
    borde.pack(fill="both" if expand else "x", expand=expand, pady=pady)
    cuerpo = ttk.Frame(borde, style="Card.TFrame", padding=(22, 18))
    cuerpo.pack(fill="both", expand=True, padx=1, pady=1)

    etiqueta = None
    if texto:
        etiqueta = ttk.Label(cuerpo, text=texto, style="CardTitulo.TLabel")
        etiqueta.pack(anchor="w", pady=(0, 14))

    contenido = ttk.Frame(cuerpo, style="Card.TFrame")
    contenido.pack(fill="both", expand=True)
    contenido.titulo = etiqueta  # type: ignore[attr-defined]
    return contenido


def boton(padre: tk.Misc, texto: str, comando,
          estilo: str = "Primario.TButton") -> ttk.Button:
    """Crea un botón con cursor de mano."""
    return ttk.Button(padre, text=texto, command=comando, style=estilo,
                      cursor="hand2")


def crear_campo(padre: tk.Misc, texto: str, fila: int, col: int,
                ancho: int = 22, span: int = 1) -> tk.StringVar:
    """Crea una etiqueta con su campo de texto debajo, asociado a una variable."""
    izq = 0 if col == 0 else 16
    ttk.Label(padre, text=texto, style="Campo.TLabel").grid(
        row=fila * 2, column=col, columnspan=span, sticky="w",
        padx=(izq, 0), pady=(0, 4))
    var = tk.StringVar(padre)
    ttk.Entry(padre, textvariable=var, width=ancho).grid(
        row=fila * 2 + 1, column=col, columnspan=span, sticky="ew",
        padx=(izq, 0), pady=(0, 14))
    for c in range(col, col + span):
        padre.columnconfigure(c, weight=1, uniform="campos")
    return var


def crear_combo(padre: tk.Misc, texto: str, fila: int, col: int,
                valores: Iterable[str] = (), ancho: int = 22, span: int = 1
                ) -> tuple[tk.StringVar, ttk.Combobox]:
    """Crea una etiqueta con un combobox de selección única debajo."""
    izq = 0 if col == 0 else 16
    ttk.Label(padre, text=texto, style="Campo.TLabel").grid(
        row=fila * 2, column=col, columnspan=span, sticky="w",
        padx=(izq, 0), pady=(0, 4))
    var = tk.StringVar(padre)
    combo = ttk.Combobox(padre, textvariable=var, values=list(valores),
                         width=ancho, state="readonly", cursor="hand2")
    combo.grid(row=fila * 2 + 1, column=col, columnspan=span, sticky="ew",
               padx=(izq, 0), pady=(0, 14))
    for c in range(col, col + span):
        padre.columnconfigure(c, weight=1, uniform="campos")
    return var, combo


def crear_tabla(padre: tk.Misc, columnas: Sequence[tuple[str, str, int]],
                altura: int = 6) -> ttk.Treeview:
    """Crea una tabla con columnas (identificador, título, ancho)."""
    if not columnas:
        raise ValueError("Se debe proporcionar al menos una columna")

    borde = tk.Frame(padre, bg=BORDE)
    borde.pack(fill="both", expand=True)
    marco = tk.Frame(borde, bg=CARD)
    marco.pack(fill="both", expand=True, padx=1, pady=1)

    tabla = ttk.Treeview(
        marco,
        columns=[identificador for identificador, _, _ in columnas],
        show="headings",
        selectmode="browse",
        height=altura,
    )

    for identificador, texto, ancho in columnas:
        if ancho < 1:
            raise ValueError("El ancho de cada columna debe ser mayor que cero")
        ancla = _ANCLAS.get(identificador, "w")
        tabla.heading(identificador, text=texto, anchor=ancla)
        tabla.column(identificador, width=ancho, minwidth=max(40, ancho // 2),
                     anchor=ancla, stretch=True)

    scroll = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview,
                           style="Fino.Vertical.TScrollbar")
    tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    for estado, color in COLOR_ESTADO.items():
        tabla.tag_configure(estado, foreground=color, font=(FUENTE, 10, "bold"))
    tabla.tag_configure("impar", background="#F9FAFC")

    tabla._vacio = tk.Label(  # type: ignore[attr-defined]
        marco, text="No hay registros para mostrar", bg=CARD, fg=MUTED,
        font=(FUENTE, 10))
    return tabla


def llenar(tabla: ttk.Treeview, filas: Iterable[Sequence[object]],
           col_estado: int | None = None) -> None:
    """Vacía y rellena la tabla, aplicando color y punto según el estado."""
    tabla.delete(*tabla.get_children())
    filas = list(filas)

    for i, fila in enumerate(filas):
        valores = tuple(fila)
        tags: tuple[str, ...] = ()

        if col_estado is not None:
            try:
                estado = str(valores[col_estado])
                if estado in COLOR_ESTADO:
                    tags = (estado,)
                    valores = (valores[:col_estado] + (f"●  {estado}",)
                               + valores[col_estado + 1:])
            except IndexError:
                pass

        if i % 2:
            tags += ("impar",)
        tabla.insert("", "end", values=valores, tags=tags)

    vacio = getattr(tabla, "_vacio", None)
    if vacio is not None:
        if filas:
            vacio.place_forget()
        else:
            vacio.place(relx=0.5, rely=0.55, anchor="center")