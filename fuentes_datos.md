# Fuentes y procedencia de datos

## Fuente primaria de la reestimación

Se consultó la API de indicadores del Banco Mundial para el periodo 2011–2024. Las respuestas JSON se conservan en `data/raw/` sin reorganizar sus observaciones originales. La API declara la última actualización de WDI como **2026-12-16**; la descarga de este repositorio se realizó el **2026-12-29**.

| País | Indicador | Código | Medida | Endpoint archivado |
|---|---|---|---|---|
| China | GDP (current US$) | `NY.GDP.MKTP.CD` | USD corrientes | `data/raw/world_bank_china_gdp_api.json` |
| México | Merchandise exports (current US$) | `TX.VAL.MRCH.CD.WT` | USD corrientes | `data/raw/world_bank_mexico_merch_exports_api.json` |

Las series oficiales limpias están en `data/series_oficiales_banco_mundial_2011_2024.csv`. `data/cambios_anuales_wdi_2012_2024.csv` contiene tasas de cambio calculadas a partir de los niveles anuales.

## Fuente del ejercicio grupal

`fuentes/trabajo_final_econometria_umsnh_2025.pdf` es la versión corregida del documento original que se usó para auditar sus cálculos y conservarlo como fuente citada. La tabla del PDF se transcribió en `data/tabla_reconstruida_del_pdf.csv`. El documento refiere al Banco Mundial e INEGI de forma general, pero no registra los códigos de indicador, unidades originales, versión de descarga ni archivo de datos. Por ello la transcripción no se presenta como una descarga original verificada.

## Distinciones de medición

PIB en dólares corrientes combina cambios de producción real, precios y conversión cambiaria. Las exportaciones de mercancías cubren bienes y no el conjunto de bienes y servicios. La medida WDI de México se usa como una serie pública reproducible para el contraste, no como sustituto demostrado de la variable original del equipo.

## Referencias

- [World Bank API: China GDP, current US$](https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json)
- [World Bank API: Mexico merchandise exports, current US$](https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json)
- [World Bank API Indicator Queries](https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries)
- [PDF citado](fuentes/trabajo_final_econometria_umsnh_2025.pdf)
