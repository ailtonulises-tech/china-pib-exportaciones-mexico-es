# Diccionario de datos

| Campo | Definición | Unidad | Procedencia | Tratamiento |
|---|---|---|---|---|
| `year` | Año calendario | Año | API WDI o transcripción del PDF | 2011–2024 |
| `china_gdp_current_usd_WDI_NY.GDP.MKTP.CD` | PIB de China a precios de comprador | USD corrientes | World Bank WDI | Nivel nominal; no deflactado |
| `mexico_merchandise_exports_current_usd_WDI_TX.VAL.MRCH.CD.WT` | Exportaciones de mercancías de México | USD corrientes | World Bank WDI | Bienes; no total de bienes y servicios |
| `mexico_exports_as_printed_pdf` | Valor impreso como exportaciones en el PDF grupal | Unidad no especificada | Transcripción del PDF | Solo auditoría; no verificado |
| `china_gdp_as_printed_pdf` | Valor impreso como PIB de China en el PDF grupal | Unidad no especificada | Transcripción del PDF | Solo auditoría; no verificado |
| `*_index_2015_100_as_printed` | Índice impreso con base 2015=100 | Índice | Transcripción del PDF | No es un valor monetario |
| `china_gdp_yoy_pct` | Cambio relativo anual del PIB WDI | Proporción; puede mostrarse como % | Calculado | `valor_t / valor_(t-1) - 1` |
| `mexico_merchandise_exports_yoy_pct` | Cambio relativo anual de exportaciones WDI | Proporción; puede mostrarse como % | Calculado | `valor_t / valor_(t-1) - 1` |
| `china_gdp_index_2015_100` | PIB dividido por su valor de 2015 y multiplicado por 100 | Índice | Calculado en Excel | Visualizar tendencia en escala común, no convertir unidades |
| `mexico_exports_index_2015_100` | Exportaciones divididas por su valor de 2015 y multiplicadas por 100 | Índice | Calculado en Excel | Visualizar tendencia en escala común |

Los CSV denominados `tabla_reconstruida_del_pdf.csv` y `series_oficiales_banco_mundial_2011_2024.csv` son archivos separados por diseño.
