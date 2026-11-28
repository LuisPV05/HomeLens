import pandas as pd

from src.data.territorios import completar_territorios


def _fila(nivel, comunidad, provincia, valor, cod_provincia=None):
    return {
        "fecha": pd.Timestamp("2026-04-01"),
        "regimen": "Libre",
        "nivel": nivel,
        "comunidad_autonoma": comunidad,
        "provincia": provincia,
        "valor_eur_m2": valor,
        "cod_provincia": cod_provincia,
    }


def test_completar_territorios_deriva_en_ambas_direcciones():
    df = pd.DataFrame(
        [
            _fila("ccaa", "Comunidad de Madrid", "Total CCAA", 4000.0),
            _fila("provincia", "Illes Balears", "Illes Balears", 2500.0, 7),
            _fila("ccaa", "Galicia", "Total CCAA", 1600.0),
            _fila("provincia", "Galicia", "Lugo", 1200.0, 27),
            _fila("provincia", "Galicia", "Pontevedra", 1700.0, 36),
        ]
    )
    df["cod_provincia"] = df["cod_provincia"].astype("Int64")
    out = completar_territorios(df)

    madrid = out[(out["nivel"] == "provincia") & (out["provincia"] == "Madrid")]
    assert len(madrid) == 1
    assert madrid["cod_provincia"].iloc[0] == 28
    assert madrid["valor_eur_m2"].iloc[0] == 4000.0

    baleares = out[(out["nivel"] == "ccaa") & (out["comunidad_autonoma"] == "Illes Balears")]
    assert len(baleares) == 1
    assert baleares["valor_eur_m2"].iloc[0] == 2500.0

    galicia = out[(out["nivel"] == "ccaa") & (out["comunidad_autonoma"] == "Galicia")]
    assert len(galicia) == 1
    assert (out["origen"] == "derivada").sum() == 2
