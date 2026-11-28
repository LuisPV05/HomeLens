# Fuentes de datos y licencias

| Fuente | Contenido | Cobertura | Frecuencia | Acceso |
|---|---|---|---|---|
| INE | Índice de Precios de Vivienda (IPV), tabla 25171 | Nacional y comunidades autónomas | Trimestral | API JSON del INE |
| Ministerio de Vivienda y Agenda Urbana | Valor tasado de vivienda (€/m²), libre y protegida | Nacional, comunidad autónoma y provincia | Trimestral, desde 1995 | CSV descargable |

## Licencias y condiciones de uso

- **INE**: reutilización libre citando la fuente. Verificar el aviso legal vigente en ine.es.
- **Ministerio de Vivienda**: datos públicos de reutilización con cita de la fuente. Verificar el aviso legal vigente en la ficha del conjunto de datos en datos.gob.es.

Los datos descargados no se versionan en el repositorio (ver `.gitignore`). Cada usuario los genera con los scripts de `src/data/`.

## Limitaciones conocidas

- El valor tasado es el valor de **tasación**, no el precio de compraventa real.
- El CSV del Ministerio llega hasta provincia, no hasta municipio. Los municipios de más de 25.000 habitantes se publican en otro formato y quedan como ampliación futura.
- El archivo mezcla niveles geográficos (nacional, comunidad y provincia) y no está ordenado por fecha.
- La vivienda protegida tiene una serie más corta y con más valores vacíos.
- El IPV mide la **evolución** de precios (índice), no su nivel en €/m².
