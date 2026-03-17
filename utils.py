import os
import pandas as pd

def limpiar_texto(texto):
    return " ".join(texto.split())

def guardar_a_csv(datos, nombre_archivo):
    if not os.path.exists("Data"):
        os.makedirs("Data")
    ruta = os.path.join("Data", nombre_archivo)
    df = pd.DataFrame(datos)
    df.to_csv(ruta, index=False)
    print(f"[ARCHIVO] Guardado en: {ruta}")