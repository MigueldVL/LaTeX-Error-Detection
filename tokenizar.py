from pathlib import Path
import json
import re
import pandas as pd


def tokenizar_latex(texto):
    tokens = []
    i = 0
    while i < len(texto):
        caracter = texto[i]

        if caracter == "%":
            fin = texto.find("\n", i)
            i = len(texto) if fin == -1 else fin + 1
            continue

        if caracter.isspace():
            if caracter in "\r\n":
                tokens.append("<SALTO_LINEA>")
                i += 2 if texto[i:i + 2] == "\r\n" else 1
            else:
                tokens.append("<ESPACIO>")
                i += 1
                while i < len(texto) and texto[i].isspace() and texto[i] not in "\r\n":
                    i += 1
            continue

        if caracter == "\\":
            inicio = i
            i += 1
            if i < len(texto) and texto[i] in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
                while i < len(texto) and texto[i] in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ":
                    i += 1
            elif i < len(texto):
                i += 1
            comando = texto[inicio:i]
            tokens.append(comando)

            if comando == r"\verb":
                if i < len(texto) and texto[i] == "*":
                    tokens.append("*")
                    i += 1
                if i < len(texto) and not texto[i].isspace():
                    delimitador = texto[i]
                    tokens.append(delimitador)
                    inicio_literal = i + 1
                    fin_linea = texto.find("\n", inicio_literal)
                    limite = len(texto) if fin_linea == -1 else fin_linea
                    fin = texto.find(delimitador, inicio_literal, limite)
                    if fin == -1:
                        if inicio_literal < limite:
                            tokens.append(texto[inicio_literal:limite])
                        i = limite
                    else:
                        if fin > inicio_literal:
                            tokens.append(texto[inicio_literal:fin])
                        tokens.append(delimitador)
                        i = fin + 1

            elif comando == r"\begin":
                entorno = re.match(r"\s*\{(verbatim\*?)\}", texto[i:])
                if entorno:
                    nombre = entorno.group(1)
                    tokens.extend(["{", nombre, "}"])
                    i += entorno.end()
                    cierre = r"\end{" + nombre + "}"
                    fin = texto.find(cierre, i)
                    if fin == -1:
                        if i < len(texto):
                            tokens.append(texto[i:])
                        i = len(texto)
                    else:
                        if fin > i:
                            tokens.append(texto[i:fin])
                        tokens.extend([r"\end", "{", nombre, "}"])
                        i = fin + len(cierre)
            continue

        if caracter.isalpha() or caracter.isdigit():
            inicio = i
            if caracter.isalpha():
                while i < len(texto) and texto[i].isalpha():
                    i += 1
            else:
                while i < len(texto) and texto[i].isdigit():
                    i += 1
            tokens.append(texto[inicio:i])
            continue

        tokens.append(caracter)
        i += 1

    return tokens


def main():
    carpeta = Path(__file__).resolve().parent
    nombres = ["entrenamiento", "prueba"]
    conjuntos = {}
    for nombre in nombres:
        datos = pd.read_csv(carpeta / f"{nombre}_barajado.csv",
                           encoding="utf-8-sig", keep_default_na=False)
        if list(datos.columns) != ["texto", "compila"] or not datos["compila"].isin([0, 1]).all():
            raise ValueError(f"Revisa las columnas texto y compila de {nombre}_barajado.csv")
        conjuntos[nombre] = datos

    for nombre, datos in conjuntos.items():
        listas_tokens = datos["texto"].apply(tokenizar_latex)
        salida = pd.DataFrame({
            "tokens": listas_tokens.apply(lambda lista: json.dumps(lista, ensure_ascii=False)),
            "compila": datos["compila"],
        })
        ruta = carpeta / f"{nombre}_tokenizado.csv"
        salida.to_csv(ruta, index=False, encoding="utf-8-sig")
        print(f"Guardado {ruta.name}: {len(salida)} filas")

    ejemplo = r"$x_{\hat{z}}$"
    print("Ejemplo:", ejemplo)
    print("Tokens:", tokenizar_latex(ejemplo))


if __name__ == "__main__":
    main()
