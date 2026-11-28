"""Unifica los niveles territoriales del valor tasado para poder comparar comunidades."""

from pathlib import Path

import pandas as pd

PROCESSED_DIR = Path("data/processed")

CLAVE = ["fecha", "regimen", "nivel", "comunidad_autonoma", "provincia"]

# Comunidades uniprovinciales que el CSV publica solo como comunidad:
# nombre de la comunidad -> (código INE de la provincia, nombre de la provincia).
UNIPROVINCIALES = {
    "Comunidad de Madrid": (28, "Madrid"),
    "Región de Murcia": (30, "Murcia"),
    "Comunidad Foral de Navarra": (31, "Navarra"),
    "Principado de Asturias": (33, "Asturias"),
}


def derivar_provincias(df: pd.DataFrame) -> list[pd.DataFrame]:
    """Crea filas de provincia para las comunidades uniprovinciales que solo vienen como ccaa."""
    partes = []
    for comunidad, (codigo, provincia) in UNIPROVINCIALES.items():
        tiene_provincia = (
            (df["nivel"] == "provincia") & (df["comunidad_autonoma"] == comunidad)
        ).any()
        if tiene_provincia:
            continue
        filas = df[(df["nivel"] == "ccaa") & (df["comunidad_autonoma"] == comunidad)].copy()
        filas["nivel"] = "provincia"
        filas["cod_provincia"] = pd.array([codigo] * len(filas), dtype="Int64")
        filas["provincia"] = provincia
        filas["origen"] = "derivada"
        partes.append(filas)
    return partes


def derivar_comunidades(df: pd.DataFrame) -> pd.DataFrame:
    """Crea filas de comunidad para los territorios que solo vienen como una provincia."""
    provincias = df[df["nivel"] == "provincia"]
    con_ccaa = set(df.loc[df["nivel"] == "ccaa", "comunidad_autonoma"])
    n_provincias = provincias.groupby("comunidad_autonoma")["provincia"].nunique()
    solo_provincia = [c for c, n in n_provincias.items() if n == 1 and c not in con_ccaa]
    filas = provincias[provincias["comunidad_autonoma"].isin(solo_provincia)].copy()
    filas["nivel"] = "ccaa"
    filas["cod_provincia"] = pd.array([pd.NA] * len(filas), dtype="Int64")
    filas["provincia"] = "Total CCAA"
    filas["origen"] = "derivada"
    return filas


def completar_territorios(df: pd.DataFrame) -> pd.DataFrame:
    """Añade las filas derivadas y marca con `origen` si cada fila es original o derivada."""
    base = df.assign(origen="original")
    partes = [base, *derivar_provincias(base), derivar_comunidades(base)]
    out = pd.concat(partes, ignore_index=True)
    if out.duplicated(CLAVE).sum() > base.duplicated(CLAVE).sum():
        raise ValueError("Las filas derivadas duplican territorios que ya existían")
    return out.sort_values(CLAVE).reset_index(drop=True)


def main() -> None:
    df = pd.read_parquet(PROCESSED_DIR / "mivau_valor_tasado.parquet")
    out = completar_territorios(df)
    out.to_parquet(PROCESSED_DIR / "mivau_valor_tasado_completo.parquet", index=False)
    ultimo = out[(out["fecha"] == out["fecha"].max()) & (out["regimen"] == "Libre")]
    print(f"{len(out)} filas ({(out['origen'] == 'derivada').sum()} derivadas)")
    print("Territorios por nivel (último trimestre, libre):")
    print(ultimo.groupby("nivel")["comunidad_autonoma"].count())


if __name__ == "__main__":
    main()
