"""Validaciones de formato e inconsistencias: texto, correos y rangos numéricos."""

# 're' permite usar expresiones regulares para validar patrones de texto (como emails)
import re
import pandas as pd

# Reutilizamos el cargador creado en el Paso 2
from loader import load_file

# Patrón básico de correo válido: texto@dominio.extensión (ej. ana@ejemplo.com)
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def find_text_inconsistencies(df: pd.DataFrame) -> list[dict]:
    """
    Detecta:
    1) Espacios al inicio, al final o dobles espacios intermedios.
    2) Valores iguales que están escritos con distintas mayúsculas/minúsculas.
    """
    issues = []

    for col in df.columns:
        # Tomamos solo los valores no vacíos y nos aseguramos de tratarlos como texto
        non_empty = df[col].dropna().astype(str)

        # Diccionario para agrupar variantes según su versión en minúsculas
        # Ejemplo: {"ana gomez": {"Ana Gomez", "ana gomez"}}
        variants_map: dict[str, set[str]] = {}

        for idx, value in non_empty.items():
            # A) Espacios sobrantes al inicio/final o doble espacio interno
            if value != value.strip() or "  " in value:
                issues.append(
                    {
                        "tipo": "espacios_sobrantes",
                        "columna": col,
                        "fila_archivo": int(idx) + 2,
                        "valor": repr(value),  # repr() muestra los espacios entre comillas
                        "mensaje": f"Espacios innecesarios detectados en '{col}'.",
                    }
                )

            # B) Guardamos la variante limpia para comparar capitalización
            cleaned = value.strip()
            if cleaned:
                variants_map.setdefault(cleaned.lower(), set()).add(cleaned)

        # Si una misma clave tiene más de una forma de escribirse, es inconsistencia
        for variants in variants_map.values():
            if len(variants) > 1:
                sorted_variants = sorted(variants)
                issues.append(
                    {
                        "tipo": "mayusculas_inconsistentes",
                        "columna": col,
                        "fila_archivo": None,  # Afecta a varias filas de la columna
                        "valor": " / ".join(sorted_variants),
                        "mensaje": f"Mismo texto con distinta capitalización: {sorted_variants}.",
                    }
                )

    return issues


def find_invalid_emails(df: pd.DataFrame, email_columns: list[str]) -> list[dict]:
    """Verifica que los correos tengan una estructura válida usando regex."""
    issues = []

    for col in email_columns:
        if col not in df.columns:
            continue

        for idx, value in df[col].dropna().items():
            text = str(value).strip()
            if not text:
                continue

            # match() comprueba si todo el texto cumple el patrón EMAIL_PATTERN
            if not EMAIL_PATTERN.match(text):
                issues.append(
                    {
                        "tipo": "email_invalido",
                        "columna": col,
                        "fila_archivo": int(idx) + 2,
                        "valor": text,
                        "mensaje": f"El correo '{text}' no tiene un formato válido.",
                    }
                )

    return issues


def find_numeric_range_errors(
    df: pd.DataFrame, column: str, min_value: float, max_value: float
) -> list[dict]:
    """Comprueba que una columna contenga números dentro de [min_value, max_value]."""
    issues = []

    if column not in df.columns:
        return issues

    for idx, value in df[column].dropna().items():
        text = str(value).strip()
        if not text:
            continue

        # Intentamos convertir a float; si falla, reportamos el error sin detener el script
        try:
            number = float(text)
        except ValueError:
            issues.append(
                {
                    "tipo": "no_numerico",
                    "columna": column,
                    "fila_archivo": int(idx) + 2,
                    "valor": text,
                    "mensaje": f"'{text}' no es un número válido.",
                }
            )
            continue

        if number < min_value or number > max_value:
            issues.append(
                {
                    "tipo": "fuera_de_rango",
                    "columna": column,
                    "fila_archivo": int(idx) + 2,
                    "valor": text,
                    "mensaje": f"El valor {number} está fuera del rango permitido ({min_value} a {max_value}).",
                }
            )

    return issues


if __name__ == "__main__":
    df = load_file("data/muestra.csv")

    text_issues = find_text_inconsistencies(df)
    email_issues = find_invalid_emails(df, email_columns=["email"])
    age_issues = find_numeric_range_errors(df, column="edad", min_value=18, max_value=120)

    all_issues = text_issues + email_issues + age_issues
    print(f"Total de hallazgos de formato e inconsistencia: {len(all_issues)}")
    for item in all_issues:
        fila = item["fila_archivo"] if item["fila_archivo"] is not None else "Global"
        print(f"- Fila {fila} | {item['tipo']} | {item['columna']} | {item['mensaje']}")
