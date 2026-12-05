from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "gym_control.db"

DNI_API_URL = "https://api.decolecta.com/v1/reniec/dni"
DNI_TOKEN_PATH = BASE_DIR / "token_dni.txt" # aqui se pega el token de la API

DIAS_ALERTA = 7 #dias para cosniderar "Proximo a vencer"
METODOS_PAGO = ["Efectivo", "Yape", "Plin", "Tarjeta de Credito"]
ESTADOS_PAGO = ["Pendiente", "Pagado"]
PLANES_INICIALES = [
    ("Basico", 1, 60.0),
    ("Intermedio", 3, 150.0),
    ("Avanzado", 6, 280.0),
    ("Premium", 12, 500.0)
]