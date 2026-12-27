from datetime import date
import json
import requests

def extraer_farmacias(poblacion="Ronda", archivo_salida="farmacias.json"):
    hoy = date.today().isoformat()  # Formato YYYY-MM-DD
    url = f"https://www.icofma.es/wp-json/icofma-guardias/v1/buscar?fecha={hoy}&tipo=poblacion&valor={poblacion}"
    
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
    
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    datos = response.json()
    
    paquete = {
        "fecha": hoy,
        "poblacion": poblacion,
        "datos": datos
    }
    
    with open(archivo_salida, "w", encoding="utf-8") as f:
        json.dump(paquete, f, ensure_ascii=False, indent=2)
    
    print(f"OK: Datos guardados en '{archivo_salida}' para el {hoy}.")

if __name__ == "__main__":
    extraer_farmacias()