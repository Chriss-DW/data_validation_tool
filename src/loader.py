"""Módulo encargado de cargar archivos CSV y Excel en un DataFrame de Pandas."""

# Path facilita trabajar con rutas de archivos en Windows, Mac y Linux sin errores de barras (/ o \)
from pathlib import Path
# Pandas es la librería principal para leer y analizar datos tabulares
import pandas as pd




def load_file(file_path: str | Path) -> pd.DataFrame:
    """
    Lee un archivo .csv, .xlsx o .xls y lo devuelve como DataFrame.

    Parámetros:
        file_path: Ruta al archivo (puede ser texto o un objeto Path).

    Retorna:
        pd.DataFrame con todos los valores leídos como texto para no alterar datos antes de validarlos.
    """
    # Convertimos la ruta a objeto Path para poder usar .exists() y .suffix
    path = Path(file_path)

    # 1. Verificación defensiva: si el archivo no existe, detenemos con un error claro
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")

    # 2. Extraemos la extensión en minúsculas (ej. ".CSV" -> ".csv")
    suffix = path.suffix.lower()

    # 3. Elegimos el lector adecuado según la extensión
    # Usamos dtype=str para conservar ceros a la izquierda (IDs, cédulas, teléfonos)
    # y evitar que Pandas convierta datos antes de que nosotros los validemos.
    if suffix == ".csv":
        return pd.read_csv(path, dtype=str)

    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(path, dtype=str)

    # 4. Si llega otro formato (ej. .pdf o .txt), avisamos explícitamente
    raise ValueError(f"Formato no soportado: '{suffix}'. Usa .csv, .xlsx o .xls.")


# Este bloque solo se ejecuta si corres directamente "python src\loader.py".
# Si en el futuro importas load_file() desde otro archivo, esto NO se ejecutará.
if __name__ == "__main__":
    # Cargamos nuestro archivo de prueba
    df = load_file("data/muestra.csv")

    # df.shape devuelve una tupla: (número_de_filas, número_de_columnas)
    print(f"Filas: {df.shape[0]} | Columnas: {df.shape[1]}")

    # Mostramos los nombres exactos de las columnas
    print("Columnas:", list(df.columns))

    # Imprimimos la tabla completa para verificar visualmente la lectura
    print("\nVista previa:")
    print(df)
