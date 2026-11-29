from pathlib import Path
import pandas as pd


carpeta = Path(__file__).resolve().parent / "csv"

for nombre in ["entrenamiento", "prueba"]:
    entrada = carpeta / nombre / f"{nombre}.csv"
    salida = carpeta / nombre / f"{nombre}_barajado.csv"
    datos = pd.read_csv(entrada, encoding="utf-8-sig", keep_default_na=False)
    barajados = datos.sample(frac=1, random_state=42).reset_index(drop=True)
    barajados.to_csv(salida, index=False, encoding="utf-8-sig")
    print(f"Guardadas {len(barajados)} filas en: {salida}")
