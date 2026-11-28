"""Ingesta del Índice de Precios de Vivienda (IPV) desde la API del INE."""

from pathlib import Path

import pandas as pd
import requests

API_URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{table_id}"
DEFAULT_TABLE_ID = 25171  # Verificar en ine.es que corresponde a la tabla del IPV
RAW_DIR = Path("data/raw")


def fetch_table(table_id: int = DEFAULT_TABLE_ID, nult: int = 100) -> list[dict]:
    """Descarga los últimos `nult` datos de cada serie de una tabla del INE."""
    response = requests.get(API_URL.format(table_id=table_id), params={"nult": nult}, timeout=60)
    response.raise_for_status()
    return response.json()


def parse_table(payload: list[dict]) -> pd.DataFrame:
    """Convierte la respuesta JSON del INE en un DataFrame en formato largo."""
    rows = []
    for serie in payload:
        for dato in serie.get("Data", []):
            rows.append(
                {
                    "codigo": serie.get("COD"),
                    "serie": serie.get("Nombre"),
                    "fecha": pd.to_datetime(dato["Fecha"], unit="ms"),
                    "anyo": dato.get("Anyo"),
                    "valor": dato.get("Valor"),
                }
            )
    return pd.DataFrame(rows)


def main(table_id: int = DEFAULT_TABLE_ID) -> Path:
    """Descarga la tabla y la guarda en data/raw como parquet."""
    df = parse_table(fetch_table(table_id))
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    output = RAW_DIR / f"ine_ipv_{table_id}.parquet"
    df.to_parquet(output, index=False)
    print(f"Guardadas {len(df)} filas en {output}")
    return output


if __name__ == "__main__":
    main()
