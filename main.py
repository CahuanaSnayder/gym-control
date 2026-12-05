from database.conexion_bd import inicializar_bd
from ui.menu_principal import MenuPrincipal

def main():
    inicializar_bd()
    MenuPrincipal().mainloop()
    
if __name__ == "__main__":
    main()