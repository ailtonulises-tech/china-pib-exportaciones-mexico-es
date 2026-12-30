# PIB de China y exportaciones de mercancías de México

**Caso de portafolio de análisis de datos y comercio exterior (2011–2024).** La pregunta original del ejercicio grupal se conserva, pero la transcripción del PDF se separa de una reconstrucción reproducible con indicadores oficiales del Banco Mundial. En la serie WDI, la correlación de los cambios interanuales es **0.4894** y el R² descriptivo es **0.2395** con 13 pares. Es una asociación exploratoria; no mide causalidad ni sustenta un pronóstico.

## Crédito del proyecto

El análisis econométrico original fue un trabajo grupal realizado en la Universidad Michoacana de San Nicolás de Hidalgo. Mi rol fue **Análisis exploratorio y visualización**. Esta extensión individual añade una reconstrucción auditable, contraste con series oficiales de la API del Banco Mundial, limpieza y documentación en Excel/Markdown, visualizaciones finales y redacción de limitaciones.

## Pregunta y alcance

¿Cómo evolucionaron el PIB de China y las exportaciones de México entre 2011 y 2024, y qué asociación aparece en sus cambios anuales? Para la reestimación se usan PIB de China en dólares corrientes (`NY.GDP.MKTP.CD`) y exportaciones de mercancías de México en dólares corrientes (`TX.VAL.MRCH.CD.WT`). El segundo indicador no equivale a exportaciones totales de bienes y servicios ni se afirma que sea la serie original del PDF.

## Estructura

- `analisis_pib_china_exportaciones_mexico.xlsx`: hojas de inicio, reconstrucción del PDF, series WDI, cambios anuales, análisis con fórmulas, gráficas y diccionario.
- `data/tabla_reconstruida_del_pdf.csv`: transcripción del documento grupal, únicamente para auditoría.
- `data/series_oficiales_banco_mundial_2011_2024.csv`: descarga limpia de los dos indicadores WDI.
- `data/cambios_anuales_wdi_2012_2024.csv`: tasas interanuales derivadas.
- `data/raw/`: respuestas JSON originales de la API, con metadatos de actualización.
- `docs/`: planteamiento, fuentes, diccionario, bitácora y hallazgos.
- `docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf`: PDF corregido de referencia usado para citar y auditar las cifras grupales.
- `images/`: tendencias oficiales y dispersión de variaciones anuales.
- `scripts/build_portfolio_project.py`: código que regenera tablas, libro y figuras desde los JSON archivados.

## Hallazgos principales

El PIB nominal de China pasó de USD 7.67 billones en 2011 a USD 18.73 billones en 2024. Las exportaciones de mercancías de México pasaron de USD 349.57 mil millones a USD 617.68 mil millones en el mismo periodo [1] [2]. Los montos están expresados en dólares corrientes y reflejan también precios y movimientos cambiarios.

La correlación entre niveles es 0.9192 (R²=0.8449), pero las dos series nominales muestran tendencias ascendentes, por lo que este ajuste no se interpreta como relación económica causal. En cambios anuales, la correlación es 0.4894 y la pendiente OLS descriptiva es 0.59328; la muestra contiene solo 13 pares y es sensible a años individuales.

La auditoría de la tabla impresa en el PDF reproduce la ecuación `Y estimada = -43.1203 + 1.5386 X`, con R²=0.7941 y R² ajustado=0.7769 para sus índices transcritos. El informe original no documenta códigos, unidades, fecha de extracción ni base de datos, así que esos resultados no se combinan con WDI. El PDF informa DW=0.4148, consistente con autocorrelación positiva bajo los supuestos de la prueba; esto limita la inferencia clásica.

## Visualizaciones

![Tendencias WDI indexadas a 2015=100](images/tendencias_wdi_2011_2024.png)

![Dispersión de los cambios anuales en las series WDI](images/dispersion_variaciones_anuales.png)

## Reproducir el trabajo

1. Abre `analisis_pib_china_exportaciones_mexico.xlsx` en Excel o impórtalo en Google Sheets.
2. Revisa `PDF reconstruido` como una transcripción de auditoría, no como una base oficial identificada.
3. Revisa `WDI 2011-2024` y `Cambios anuales`; las tasas se calculan con fórmulas del libro.
4. Para regenerar artefactos desde las respuestas archivadas, ejecuta `python scripts/build_portfolio_project.py` con Python y `openpyxl`, `numpy` y `matplotlib`.

## Limitaciones

El periodo contiene 14 observaciones anuales y 13 pares de cambios. Las series son nominales; no controlan inflación, tipo de cambio, demanda de Estados Unidos, composición de exportaciones ni otros factores. La reestimación es descriptiva, no causal. No se hace inferencia fuerte ni pronóstico con esta muestra.

## Documentos

- [Planteamiento del caso](docs/planteamiento.md)
- [Fuentes y procedencia](docs/fuentes_datos.md)
- [Diccionario de datos](docs/diccionario_datos.md)
- [Bitácora de limpieza](docs/bitacora_limpieza.md)
- [Hallazgos iniciales](docs/hallazgos_iniciales.md)
- [Resumen ejecutivo en inglés](README.en.md)

## Referencias

[1]: https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json "World Bank API: China GDP current US dollars"
[2]: https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json "World Bank API: Mexico merchandise exports current US dollars"
[3]: docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf "Trabajo final de econometría UMSNH, versión corregida usada como fuente de auditoría"
