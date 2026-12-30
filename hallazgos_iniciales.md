# Hallazgos iniciales

En el WDI, el PIB nominal de China subió de USD 7.67 billones en 2011 a USD 18.73 billones en 2024. Las exportaciones de mercancías de México aumentaron de USD 349.57 mil millones a USD 617.68 mil millones. Las cifras son dólares corrientes.

La correlación de los niveles es **0.9192** y el R² de una regresión lineal simple en niveles es **0.8449**. Como las dos series nominales tienen tendencia temporal, esos valores no identifican una relación causal.

En los cambios anuales, la correlación es **0.4894**, con **13 pares**. La pendiente OLS descriptiva es **0.59328** y el intercepto **0.00424** cuando las variaciones se codifican como proporciones. Un aumento de 0.01 en el crecimiento del PIB nominal se asocia mecánicamente con aproximadamente 0.0059 de cambio en exportaciones, cerca de 0.59 puntos porcentuales por punto porcentual; esto no es un efecto causal.

La mayor variación anual de las exportaciones de la muestra fue en **2021** (18.6%). La menor fue en **2020** (-9.4%). El contraste con el PDF queda separado: la ecuación auditada se refiere únicamente a índices impresos de procedencia y unidades no documentadas.

La serie es corta, nominal y no controla factores comerciales y macroeconómicos. Por eso, el hallazgo sirve como descripción y ejercicio de visualización, no como explicación causal ni pronóstico.

![Tendencias WDI](../images/tendencias_wdi_2011_2024.png)

![Cambios anuales WDI](../images/dispersion_variaciones_anuales.png)
