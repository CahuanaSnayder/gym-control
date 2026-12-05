# GYM CONTROL

Sistema de escritorio para gestionar los clientes, planes, pagos y vencimientos de un gimnasio. Proyecto final del curso Lenguajes de Programación (UTP, Ica, 2026).

## Requisitos

- Python 3.10 o superior, con Tkinter (viene en el instalador oficial de Python para Windows).
- No usa librerías externas.

## Cómo ejecutarlo

```
python main.py
```

La base de datos `gym_control.db` se crea sola en el primer arranque, con cuatro planes iniciales.

## Módulos

- **Clientes:** registrar, buscar, editar y eliminar socios. Al escribir el DNI se completan los nombres y apellidos.
- **Membresías:** crear y editar planes, y ver el historial.
- **Pagos:** registrar pagos (Efectivo, Yape, Plin o Tarjeta), dejarlos pendientes y confirmarlos.
- **Vencimientos:** estado de cada socio: Activa, Próxima a vencer, Vencida o Sin membresía.
- **Reportes:** indicadores e ingresos por periodo.
- **Consulta del socio:** el socio escribe su DNI y ve su membresía, sin poder modificar nada.

## Autocompletado por DNI (opcional)

Usa la API de [Decolecta](https://decolecta.gitbook.io/docs), que consulta RENIEC y necesita internet.

1. Genera un token en tu cuenta de Decolecta.
2. Crea el archivo `token_dni.txt` en la carpeta del proyecto y pega solo el token.

Sin token o sin internet, el sistema funciona igual y los nombres se escriben a mano. El archivo `token_dni.txt` está en `.gitignore`: no lo subas al repositorio.

## Estructura

```
main.py          punto de entrada
config.py        constantes, planes iniciales y dirección de la API
database/        conexión y creación de la base de datos SQLite
models/          entidades y validaciones
services/        reglas de negocio
ui/              ventana principal y pantallas (Tkinter)
```
