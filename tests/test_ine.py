from src.data.ine import parse_table


def test_parse_table_devuelve_formato_largo():
    payload = [
        {
            "COD": "IPV1",
            "Nombre": "Nacional. General. Índice",
            "Data": [
                {"Fecha": 1704067200000, "Anyo": 2024, "Valor": 150.5},
                {"Fecha": 1711929600000, "Anyo": 2024, "Valor": 152.1},
            ],
        }
    ]
    df = parse_table(payload)
    assert list(df.columns) == ["codigo", "serie", "fecha", "anyo", "valor"]
    assert len(df) == 2
    assert df["valor"].iloc[0] == 150.5
