# China’s GDP and Mexico’s merchandise exports

**An econometrics and foreign-trade portfolio case study (2011–2024).** The original team project’s question is preserved, while its PDF transcription is kept separate from a reproducible update using official World Bank indicators. Across 13 annual-change pairs, the WDI series have a correlation of **0.4894** and a descriptive R² of **0.2395**. This is an exploratory association, not a causal estimate or a forecast.

## Project credit

The original econometrics assignment was completed as a group project at Universidad Michoacana de San Nicolás de Hidalgo. My role was **Exploratory analysis and visualization**. This individual portfolio extension adds an auditable reconstruction, a comparison with official World Bank API series, data cleaning and documentation in Excel/Markdown, final visualizations, and a discussion of limitations.

## Research question and data

How did China’s GDP and Mexico’s exports evolve from 2011 to 2024, and what descriptive association appears in their annual changes? The reproducible update uses China GDP in current U.S. dollars (`NY.GDP.MKTP.CD`) and Mexico merchandise exports in current U.S. dollars (`TX.VAL.MRCH.CD.WT`). The latter is not total exports of goods and services, and it is not claimed to be the unidentified export series in the class PDF.

China’s nominal GDP increased from USD 7.67 trillion in 2011 to USD 18.73 trillion in 2024. Mexico’s merchandise exports increased from USD 349.57 billion to USD 617.68 billion over the same period [1] [2]. These current-dollar values also reflect prices and exchange-rate movements.

The correlation between levels is 0.9192 (R²=0.8449), but both nominal series trend upward, so this fit is not interpreted as a causal economic relationship. In annual changes, the correlation is 0.4894, and the descriptive OLS slope is 0.59328. The sample contains only 13 annual pairs and is sensitive to individual years.

The PDF-table audit reproduces `Y hat = -43.1203 + 1.5386 X`, R²=0.7941, and adjusted R²=0.7769 for the transcribed index values. The classroom report does not document indicator codes, units, download date, or its underlying dataset. Its results are therefore kept separate from WDI. The PDF reports a Durbin–Watson statistic of 0.4148, consistent with positive residual autocorrelation under the test assumptions, which limits conventional inference.

## Files

- `analisis_pib_china_exportaciones_mexico.xlsx`: formula-driven workbook with PDF reconstruction, WDI data, annual changes, charts, and a data dictionary.
- `data/`: audit transcription, clean official series, annual changes, and raw API JSON.
- `docs/`: scope, source notes, dictionary, cleaning log, initial findings, and the corrected PDF used as the cited classroom source.
- `images/`: final trend and annual-change scatter plots.
- `scripts/build_portfolio_project.py`: rebuilds data tables, workbook, and figures from the archived JSON responses.

## Visuals

![World Bank series indexed to 2015=100](images/tendencias_wdi_2011_2024.png)

![Scatter plot of annual changes in the World Bank series](images/dispersion_variaciones_anuales.png)

## Limitations

The period contains 14 annual levels and 13 annual-change pairs. Both series are nominal and do not control for inflation, exchange rates, U.S. demand, export composition, or other factors. The analysis is descriptive rather than causal. The small sample does not support strong inference or a forecast.

## References

[1]: https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json "World Bank API: China GDP current US dollars"
[2]: https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json "World Bank API: Mexico merchandise exports current US dollars"
[3]: docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf "UMSNH final econometrics assignment, corrected audit copy"
