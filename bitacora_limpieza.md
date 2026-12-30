# Bitácora de limpieza y procesamiento

## Procedimiento

1. Se guardaron las respuestas JSON crudas de la API del Banco Mundial en `data/raw/`. Las dos respuestas contienen 14 observaciones y reportan actualización WDI **2026-12-16**.
2. Se ordenaron las observaciones de forma ascendente por año y se seleccionó 2011–2024. No se imputaron valores faltantes.
3. Se exportaron los niveles oficiales a `data/series_oficiales_banco_mundial_2011_2024.csv`, manteniendo USD corrientes.
4. Se calculó cada cambio interanual con `valor_t / valor_(t-1) - 1`. Esto genera 13 observaciones por indicador, asociadas con el año final del intervalo.
5. Se conservaron por separado las 14 filas transcritas del PDF en `data/tabla_reconstruida_del_pdf.csv`. No se reemplazó ni completó la base de origen del equipo.
6. En el libro, los índices de tendencia se calculan con el valor del año dividido entre el valor de 2015, multiplicado por 100. Las fórmulas de crecimiento y estadística descriptiva permanecen editables.
7. Las gráficas se generan con Matplotlib desde los JSON archivados mediante `scripts/build_portfolio_project.py`.

## Validaciones

- Años requeridos presentes para ambas series: 2011–2024.
- Conteo: 14 niveles anuales y 13 variaciones.
- Países/códigos: CHN con `NY.GDP.MKTP.CD`; MEX con `TX.VAL.MRCH.CD.WT`.
- No se detectaron valores ausentes en el periodo recuperado.
- Las unidades de los niveles oficiales se mantienen como USD corrientes.

## Reproducir

Desde la raíz del proyecto, ejecutar `python scripts/build_portfolio_project.py`. El script lee los JSON ya archivados y reconstruye CSV, libro y figuras. Para volver a descargar datos, consultar los endpoints citados en `fuentes_datos.md` y guardar la respuesta JSON antes de ejecutar el script.
