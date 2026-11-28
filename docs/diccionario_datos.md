# Diccionario de datos

## `data/raw/ine_ipv_25171.parquet`

Generado con `python -m src.data.ine`. Una fila por serie y trimestre.

| Columna | Tipo | Descripción |
|---|---|---|
| `codigo` | texto | Código de la serie en el INE |
| `serie` | texto | Territorio, tipo de vivienda y tipo de dato. Trae un espacio final |
| `fecha` | fecha | Fecha de referencia del dato |
| `anyo` | entero | Año del dato |
| `valor` | decimal | Índice o variación porcentual, según la serie |

Tipos de dato en `serie`: índice, variación trimestral, variación anual y variación en lo que va de año.

## `data/raw/mivau_valor_tasado.parquet`

Generado con `python -m src.data.mivau`. Una fila por trimestre, régimen y zona geográfica.

| Columna | Tipo | Descripción |
|---|---|---|
| `anyo` | entero | Año |
| `trimestre` | entero | Trimestre (1 a 4) |
| `valor_eur_m2` | decimal | Valor medio tasado en euros por m². Puede ser vacío |
| `regimen` | texto | `Libre` o `Protegida` |
| `cod_provincia` | entero | Código INE de provincia. Vacío en agregados |
| `provincia` | texto | Provincia, o `Total CCAA` en las filas de comunidad autónoma |
| `comunidad_autonoma` | texto | Comunidad autónoma, o `Total nacional` en las filas nacionales |
| `cod_ccaa` | entero | Código de comunidad autónoma |
| `fecha` | fecha | Primer día del trimestre (columna derivada) |

Cobertura: 1995T1 a 2026T2 (libre, serie nacional completa de 126 trimestres).
