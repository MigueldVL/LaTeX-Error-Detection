import argparse
from collections import Counter
from pathlib import Path, PurePosixPath
import tarfile
import pandas as pd


def crear_csv(entrada, salida):
    nombres = ["texse_train.jsonl", "texse_heldout.jsonl",
               "texse2_train.jsonl", "texse2_heldout.jsonl"]
    registros = pd.concat(
        [pd.read_json(entrada / nombre, lines=True, encoding="utf-8")
         for nombre in nombres], ignore_index=True
    )
    if registros["id"].duplicated().any():
        raise ValueError("Hay identificadores de caso repetidos")

    ids = set(registros["id"])
    codigos, cantidades = {}, Counter()
    with tarfile.open(entrada / "projects.tar.gz", "r|gz") as comprimido:
        for miembro in comprimido:
            partes = PurePosixPath(miembro.name).parts
            if (not miembro.isfile() or len(partes) < 3
                    or partes[0] != "projects" or partes[1] not in ids):
                continue
            caso = partes[1]
            cantidades[caso] += 1
            if len(partes) == 3 and partes[2] == "main.tex":
                with comprimido.extractfile(miembro) as archivo:
                    codigos[caso] = archivo.read().decode("utf-8")

    filas, descartados = [], 0
    for registro in registros.sort_values("id").to_dict("records"):
        caso = registro["id"]
        if cantidades[caso] != 1 or caso not in codigos:
            descartados += 1
            continue
        correcto = codigos[caso]
        erroneo = correcto
        try:
            for edicion in registro["break_edits"]:
                buscar, reemplazar = edicion["search"], edicion["replace"]
                if not buscar or erroneo.count(buscar) != 1:
                    raise ValueError("Edición ambigua o ausente")
                erroneo = erroneo.replace(buscar, reemplazar, 1)
            recuperado = erroneo
            for edicion in reversed(registro["break_edits"]):
                buscar, reemplazar = edicion["replace"], edicion["search"]
                if not buscar or recuperado.count(buscar) != 1:
                    raise ValueError("Edición inversa ambigua o ausente")
                recuperado = recuperado.replace(buscar, reemplazar, 1)
            if recuperado != correcto or erroneo == correcto:
                raise ValueError("La reconstrucción no es reversible")
        except ValueError:
            descartados += 1
            continue
        filas.extend([{"texto": correcto, "compila": 1},
                      {"texto": erroneo, "compila": 0}])

    datos = pd.DataFrame(filas, columns=["texto", "compila"])
    if datos.empty or datos["texto"].duplicated().any():
        raise ValueError("El resultado está vacío o contiene textos duplicados")
    salida.parent.mkdir(parents=True, exist_ok=True)
    datos.to_csv(salida, index=False, encoding="utf-8-sig")
    print(f"CSV creado: {salida} ({len(datos)} filas). Casos descartados: {descartados}.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    carpeta_script = Path(__file__).resolve().parent

    parser.add_argument("--entrada", type=Path, default=carpeta_script / "documentos")
    parser.add_argument(
        "--salida",
        type=Path,
        default=carpeta_script / "csv" / "dataset_latex.csv"
    )
    argumentos = parser.parse_args()

    crear_csv(argumentos.entrada, argumentos.salida)
