"""Validaciones básicas: valores vacíos y registros duplicados."""

import pandas as pd

# Reutilizamos la función que ya creamos en el Paso 2
from loader import load_file


def find_missing_values(df: pd.DataFrame) -> list[dict]:
    """
    Detecta celdas nulas (NaN) o con texto vacío/solo espacios.

    Retorna una lista de diccionarios con el detalle de cada hallazgo.
    """
    issues = []

    # Recorremos cada columna del DataFrame
    for col in df.columns:
        # 1. df[col].isna() detecta celdas realmente vacías (NaN/None)
        # 2. fillna("").str.strip() == "" detecta celdas que solo tienen espacios ("   ")
        empty_mask = df[col].isna() | (df[col].fillna("").str.strip() == "")

        # df.index[empty_mask] nos da los índices internos (0, 1, 2...) donde la condición fue True
        for idx in df.index[empty_mask]:
            issues.append(
                {
                    "tipo": "valor_vacio",
                    "columna": col,
                    # Sumamos 2: +1 porque Pandas empieza en 0 y +1 por la fila de encabezados
                    "fila_archivo": int(idx) + 2,
                    "valor": "",
                    "mensaje": f"El campo '{col}' está vacío.",
                }
            )

    return issues


def find_duplicates(df: pd.DataFrame, key_columns: list[str] | None = None) -> list[dict]:
    """
    Detecta filas completamente duplicadas y, opcionalmente, duplicados por columnas clave.
    """
    issues = []

    # A) Filas 100% idénticas (keep="first" marca como duplicada la 2da aparición en adelante)
    exact_mask = df.duplicated(keep="first")
    for idx in df.index[exact_mask]:
        issues.append(
            {
                "tipo": "fila_duplicada",
                "columna": "__FILA__",
                "fila_archivo": int(idx) + 2,
                "valor": "",
                "mensaje": "Fila exactamente duplicada.",
            }
        )

    # B) Duplicados por columnas clave (por ejemplo: mismo id o mismo email)
    if key_columns:
        # Solo usamos columnas que realmente existan en el archivo
        valid_keys = [c for c in key_columns if c in df.columns]

        if valid_keys:
            # Normalizamos quitando espacios y pasando a minúsculas para que
            # "Ana@Ejemplo.com" y "ana@ejemplo.com" se detecten como el mismo valor
            normalized = df[valid_keys].apply(
                lambda s: s.fillna("").str.strip().str.lower()
            )
            key_mask = normalized.duplicated(keep="first")

            for idx in df.index[key_mask]:
                key_value = " | ".join(f"{k}={df.loc[idx, k]}" for k in valid_keys)
                issues.append(
                    {
                        "tipo": "clave_duplicada",
                        "columna": ",".join(valid_keys),
                        "fila_archivo": int(idx) + 2,
                        "valor": key_value,
                        "mensaje": f"Registro duplicado según clave ({', '.join(valid_keys)}).",
                    }
                )

    return issues


if __name__ == "__main__":
    # 1. Cargamos el archivo usando nuestro módulo del Paso 2
    df = load_file("data/muestra.csv")

    # 2. Ejecutamos ambas validaciones básicas
    missing = find_missing_values(df)
    duplicates = find_duplicates(df, key_columns=["id", "email"])
    all_issues = missing + duplicates

    # 3. Mostramos los resultados de forma legible
    print(f"Total de hallazgos básicos: {len(all_issues)}")
    for item in all_issues:
        print(f"- Fila {item['fila_archivo']} | {item['tipo']} | {item['columna']} | {item['mensaje']}")
