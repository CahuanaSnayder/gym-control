import queue
import re
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from models.cliente import Cliente
from services import gestion_clientes as gc
from services.consulta_dni import consultar_dni
from ui.estilos import Vista, boton, crear_campo, crear_tabla, llenar, tarjeta


class VistaClientes(Vista):
    def __init__(self, padre):
        super().__init__(padre)
        self.id_sel = None
        self._cache = {}

        # Formulario 
        self.panel = tarjeta(self, "Nuevo cliente")
        form = ttk.Frame(self.panel, style="Card.TFrame")
        form.pack(fill="x")

        self.v_nombres = crear_campo(form, "Nombres", 0, 0)
        self.v_apellidos = crear_campo(form, "Apellidos", 0, 1)
        self.v_dni = crear_campo(form, "DNI", 0, 2, 14)
        self.v_telefono = crear_campo(form, "Celular", 1, 0)
        self.v_correo = crear_campo(form, "Correo electrónico", 1, 1)

        # Autocompletado por DNI: se consulta al escribir 8 dígitos o con Enter
        self._respuestas = queue.Queue()
        self._autocompletado = None  # (nombres, apellidos) que puso la API
        self.lbl_dni = ttk.Label(form, text="Escriba el DNI para autocompletar el nombre.",
                                 style="CardMuted.TLabel")
        self.lbl_dni.grid(row=4, column=0, columnspan=3, sticky="w")
        self.v_dni.trace_add("write", lambda *_: self._dni_cambiado())
        form.grid_slaves(row=1, column=2)[0].bind("<Return>", lambda _e: self._buscar_dni())

        acciones = ttk.Frame(form, style="Card.TFrame")
        acciones.grid(row=3, column=2, sticky="ew", padx=(16, 0), pady=(0, 14))
        boton(acciones, "Guardar", self.guardar).pack(
            side="left", fill="x", expand=True)
        boton(acciones, "Nuevo", self.limpiar, "Secundario.TButton").pack(
            side="left", fill="x", expand=True, padx=(8, 0))

        # Listado 
        lista = tarjeta(self, "Clientes registrados", expand=True, pady=0)
        ttk.Label(lista, text="Buscar por DNI o nombre",
                  style="Campo.TLabel").pack(anchor="w", pady=(0, 4))

        barra = ttk.Frame(lista, style="Card.TFrame")
        barra.pack(fill="x", pady=(0, 14))
        boton(barra, "Eliminar", self.eliminar, "PeligroSuave.TButton").pack(side="right")
        self.lbl_total = ttk.Label(barra, text="0 clientes", style="CardMuted.TLabel")
        self.lbl_total.pack(side="right", padx=16)
        self.v_buscar = tk.StringVar()
        self.v_buscar.trace_add("write", lambda *_: self._cargar())
        ttk.Entry(barra, textvariable=self.v_buscar).pack(
            side="left", fill="x", expand=True)

        self.tabla = crear_tabla(lista, [
            ("id", "Cód.", 60), ("dni", "DNI", 100), ("nombres", "Nombres", 170),
            ("apellidos", "Apellidos", 170), ("telefono", "Celular", 110),
            ("correo", "Correo electrónico", 220), ("fecha", "Inscripción", 110),
        ])
        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

    def refrescar(self):
        self._cargar()

    def _dni_cambiado(self):
        if self.id_sel:  # al editar no se sobrescriben los datos guardados
            return
        # Si cambia el DNI, se borra el nombre que había puesto la API
        if self._autocompletado == (self.v_nombres.get(), self.v_apellidos.get()):
            self.v_nombres.set("")
            self.v_apellidos.set("")
        self._autocompletado = None
        self.lbl_dni.config(text="Escriba el DNI para autocompletar el nombre.")
        if re.fullmatch(r"[0-9]{8}", self.v_dni.get().strip()):
            self._buscar_dni()

    def _buscar_dni(self):
        dni = self.v_dni.get().strip()
        if self.id_sel:
            return
        if any(c.dni == dni for c in gc.buscar_cliente(dni)):
            self.lbl_dni.config(text="Ese DNI ya está registrado.")
            return
        self.lbl_dni.config(text="Consultando DNI...")

        def tarea():  # en otro hilo para que la ventana no se congele
            try:
                self._respuestas.put((dni, consultar_dni(dni), None))
            except Exception as e:
                self._respuestas.put((dni, None, str(e)))

        threading.Thread(target=tarea, daemon=True).start()
        self.after(100, self._revisar_respuesta)

    def _revisar_respuesta(self):
        try:
            dni, datos, error = self._respuestas.get_nowait()
        except queue.Empty:
            self.after(100, self._revisar_respuesta)
            return
        if self.id_sel or dni != self.v_dni.get().strip():
            return  # respuesta antigua
        if error:
            self.lbl_dni.config(text=f"{error} Puede escribir el nombre a mano.")
            return
        self.v_nombres.set(datos[0])
        self.v_apellidos.set(datos[1])
        self._autocompletado = datos
        self.lbl_dni.config(text="Datos completados desde la API.")

    def _cargar(self):
        clientes = gc.buscar_cliente(self.v_buscar.get())
        self._cache = {c.id: c for c in clientes}
        llenar(self.tabla, [(c.id, c.dni, c.nombres, c.apellidos, c.telefono,
                             c.correo, c.fecha_registro) for c in clientes])
        cantidad = len(clientes)
        self.lbl_total.config(text=f"{cantidad} cliente{'s' if cantidad != 1 else ''}")

    def _seleccionar(self, _evento=None):
        sel = self.tabla.selection()
        if not sel:
            return
        c = self._cache[int(self.tabla.item(sel[0], "values")[0])]  # evita perder ceros del DNI
        self.id_sel = c.id
        self.v_dni.set(c.dni)
        self.v_nombres.set(c.nombres)
        self.v_apellidos.set(c.apellidos)
        self.v_telefono.set(c.telefono or "")
        self.v_correo.set(c.correo or "")
        self.panel.titulo.configure(text="Editar cliente")

    def limpiar(self):
        self.id_sel = None
        for var in (self.v_nombres, self.v_apellidos, self.v_dni, self.v_telefono, self.v_correo):
            var.set("")
        self._autocompletado = None
        self.lbl_dni.config(text="Escriba el DNI para autocompletar el nombre.")
        self.tabla.selection_remove(self.tabla.selection())
        self.panel.titulo.configure(text="Nuevo cliente")

    def guardar(self):
        cliente = Cliente(self.v_nombres.get(), self.v_apellidos.get(), self.v_dni.get().strip(),
                          self.v_telefono.get().strip(), self.v_correo.get().strip(), id=self.id_sel)
        try:
            if self.id_sel:
                gc.modificar_cliente(cliente)
            else:
                gc.registrar_cliente(cliente)
        except ValueError as e:
            messagebox.showwarning("Datos no válidos", str(e))
            return
        messagebox.showinfo("Clientes", "Cliente guardado correctamente.")
        self.limpiar()
        self._cargar()

    def eliminar(self):
        if not self.id_sel:
            messagebox.showinfo("Clientes", "Seleccione un cliente de la tabla.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar al cliente junto con sus pagos y membresías?"):
            gc.eliminar_cliente(self.id_sel)
            self.limpiar()
            self._cargar()