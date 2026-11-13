from pathlib import Path
import random
import pandas as pd

carpeta = Path(__file__).resolve().parent
datos = pd.read_csv(carpeta / "dataset_latex.csv", encoding="utf-8-sig",
                    keep_default_na=False)

if list(datos.columns) != ["texto", "compila"]:
    raise ValueError("El CSV debe tener las columnas texto y compila.")
if len(datos) < 4 or len(datos) % 2 or datos["compila"].tolist() != [1, 0] * (len(datos) // 2):
    raise ValueError("Usa el CSV original sin barajar, con parejas consecutivas 1, 0.")

parejas = [datos.iloc[i:i + 2] for i in range(0, len(datos), 2)]

random.Random(42).shuffle(parejas)

corte = int(len(parejas) * 0.8)
entrenamiento = pd.concat(parejas[:corte], ignore_index=True)
prueba = pd.concat(parejas[corte:], ignore_index=True)

entrenamiento.to_csv(carpeta / "entrenamiento.csv", index=False, encoding="utf-8-sig")
prueba.to_csv(carpeta / "prueba.csv", index=False, encoding="utf-8-sig")

print(f"Entrenamiento: {len(entrenamiento)} filas")
print(f"Prueba: {len(prueba)} filas")
