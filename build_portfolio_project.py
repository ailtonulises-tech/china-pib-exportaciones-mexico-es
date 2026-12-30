#!/usr/bin/env python3
"""Build the auditable GitHub portfolio project from archived World Bank API JSON."""
from pathlib import Path
import csv, json, shutil, subprocess, math, os
from datetime import date, datetime
from zoneinfo import ZoneInfo
import numpy as np
import matplotlib.pyplot as plt
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, ScatterChart, Reference, Series
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
BUILD_DATE = datetime.now(ZoneInfo('America/Mexico_City')).date()
RAW = ROOT/'data'/'raw'
DOCS = ROOT/'docs'
IMAGES = ROOT/'images'
SOURCES = DOCS/'fuentes'
for p in [RAW,DOCS,IMAGES,SOURCES,ROOT/'data']:
    p.mkdir(parents=True,exist_ok=True)

# Load the archived API responses, preserving their source metadata.
def api_series(filename):
    obj=json.loads((RAW/filename).read_text(encoding='utf-8'))
    assert len(obj)==2 and obj[1], filename
    meta, rows=obj
    values={int(r['date']): r['value'] for r in rows if r['value'] is not None}
    return meta, values

meta_china, china=api_series('world_bank_china_gdp_api.json')
meta_mexico, mexico=api_series('world_bank_mexico_merch_exports_api.json')
years=list(range(2011,2025))
assert all(y in china and y in mexico for y in years)
assert meta_china['lastupdated']==meta_mexico['lastupdated']

pdf_rows=[]
with (ROOT/'data'/'tabla_reconstruida_del_pdf.csv').open(newline='',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        pdf_rows.append(r)
assert len(pdf_rows)==14
with (ROOT/'data'/'tabla_reconstruida_del_pdf.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(pdf_rows[0].keys()))
    w.writeheader();w.writerows(pdf_rows)

# Tidy official series CSV and annual changes.
official_path=ROOT/'data'/'series_oficiales_banco_mundial_2011_2024.csv'
with official_path.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(['year','china_gdp_current_usd_WDI_NY.GDP.MKTP.CD','mexico_merchandise_exports_current_usd_WDI_TX.VAL.MRCH.CD.WT'])
    for yr in years: w.writerow([yr,format(china[yr],'.15g'),format(mexico[yr],'.15g')])
changes_path=ROOT/'data'/'cambios_anuales_wdi_2012_2024.csv'
with changes_path.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['year','china_gdp_yoy_pct','mexico_merchandise_exports_yoy_pct'])
    for y in years[1:]: w.writerow([y,china[y]/china[y-1]-1,mexico[y]/mexico[y-1]-1])

# Calculations for narrative and chart.
X=np.array([china[y] for y in years],float); Y=np.array([mexico[y] for y in years],float)
gX=X[1:]/X[:-1]-1; gY=Y[1:]/Y[:-1]-1
corr_level=float(np.corrcoef(X,Y)[0,1]); r2_level=corr_level**2
corr_growth=float(np.corrcoef(gX,gY)[0,1]); r2_growth=corr_growth**2
slope=float(np.cov(gX,gY,ddof=0)[0,1]/np.var(gX)); intercept=float(gY.mean()-slope*gX.mean())
max_gy=years[1+int(np.argmax(gY))]; min_gy=years[1+int(np.argmin(gY))]

# High-quality, reproducible figures.
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':13,'axes.labelsize':10,'figure.dpi':150})
fig,ax=plt.subplots(figsize=(9.2,5.2))
ix=X/X[years.index(2015)]*100
iy=Y/Y[years.index(2015)]*100
ax.plot(years,ix,marker='o',lw=2.4,color='#176B87',label='PIB de China (2015=100)')
ax.plot(years,iy,marker='s',lw=2.4,color='#D97732',label='Exportaciones de mercancías de México (2015=100)')
ax.set(title='Índices WDI con base 2015=100, 2011–2024',xlabel='Año',ylabel='Índice (2015=100)')
ax.set_xticks(years); ax.tick_params(axis='x',rotation=45); ax.legend(frameon=False,loc='upper left')
ax.text(.99,.02,'Fuente: Banco Mundial, WDI. Los valores originales son USD corrientes.',transform=ax.transAxes,ha='right',va='bottom',fontsize=8,color='#555')
fig.tight_layout(); fig.savefig(IMAGES/'tendencias_wdi_2011_2024.png',bbox_inches='tight'); plt.close(fig)

fig,ax=plt.subplots(figsize=(7.5,5.7))
ax.scatter(gX*100,gY*100,s=68,color='#176B87',edgecolor='white',linewidth=.8,zorder=3)
for yr,xv,yv in zip(years[1:],gX*100,gY*100):
    ax.annotate(str(yr),(xv,yv),xytext=(5,4),textcoords='offset points',fontsize=8,color='#444')
xx=np.linspace(min(gX*100)-1,max(gX*100)+1,100)
ax.plot(xx,(intercept+slope*xx/100)*100,color='#D97732',lw=2,label=f'Regresión descriptiva (R² = {r2_growth:.3f})')
ax.axhline(0,color='#777',lw=.8); ax.axvline(0,color='#777',lw=.8)
ax.set(title='Cambios anuales: China y México, 2012–2024',xlabel='Crecimiento anual del PIB nominal de China (%)',ylabel='Crecimiento anual de exportaciones de mercancías de México (%)')
ax.legend(frameon=False,loc='best'); ax.text(.99,.02,'13 pares anuales; relación exploratoria, no causal.',transform=ax.transAxes,ha='right',va='bottom',fontsize=8,color='#555')
fig.tight_layout(); fig.savefig(IMAGES/'dispersion_variaciones_anuales.png',bbox_inches='tight'); plt.close(fig)

# Workbook.
wb=Workbook(); ws=wb.active; ws.title='Inicio'
navy='17365D'; teal='176B87'; orange='D97732'; pale='DCE6F1'; pale2='E2F0D9'; white='FFFFFF'; gray='666666'; blue='0000FF'
thin=Side(style='thin',color='D9E2F3')
def title(sheet, text, last_col):
    sheet.merge_cells(start_row=1,start_column=1,end_row=1,end_column=last_col)
    c=sheet.cell(1,1,text); c.font=Font(name='Arial',size=16,bold=True,color=white); c.fill=PatternFill('solid',fgColor=navy); c.alignment=Alignment(vertical='center')
    sheet.row_dimensions[1].height=30
    sheet.sheet_view.showGridLines=False
    sheet.freeze_panes='A3'
def header(sheet,row,labels):
    for j,val in enumerate(labels,1):
        c=sheet.cell(row,j,val); c.font=Font(name='Arial',bold=True,color=white); c.fill=PatternFill('solid',fgColor=teal); c.alignment=Alignment(wrap_text=True,vertical='center'); c.border=Border(bottom=thin)
    sheet.row_dimensions[row].height=32

title(ws,'PIB de China y exportaciones de mercancías de México',6)
ws['A3']='Proyecto de portafolio | Econometría aplicada y comercio exterior'; ws['A3'].font=Font(name='Arial',size=12,bold=True,color=teal)
ws.merge_cells('A4:F4'); ws['A4']='El proyecto original fue grupal. Mi rol fue “Análisis exploratorio y visualización”. Esta extensión individual reconstruye y audita la tabla del PDF, contrasta la pregunta con series oficiales WDI y documenta el trabajo en Excel/Markdown.'; ws['A4'].alignment=Alignment(wrap_text=True,vertical='top'); ws.row_dimensions[4].height=56
ws['A6']='Pregunta'; ws['B6']='¿Cómo evolucionaron el PIB nominal de China y las exportaciones de mercancías de México entre 2011 y 2024? ¿Qué asociación descriptiva aparece en sus cambios anuales?'; ws.merge_cells('B6:F6'); ws['B6'].alignment=Alignment(wrap_text=True)
ws['A8']='Hallazgo'; ws['B8']='En 13 pares de cambios anuales, correlación ='; ws['C8']="='Cambios anuales'!B18"; ws['D8']='R² ='; ws['E8']="='Cambios anuales'!B19"; ws['C8'].number_format='0.0000'; ws['E8'].number_format='0.0000'
ws['A9']='Pendiente'; ws['B9']='Asociación por 1.0 de cambio del PIB nominal'; ws['C9']="='Cambios anuales'!B20"; ws['C9'].number_format='0.0000'
ws['A11']='Uso del PDF'; ws['B11']='La transcripción es solo para auditoría. Sus códigos y unidades originales no están identificados; no se combinan con las series WDI.'; ws.merge_cells('B11:F11'); ws['B11'].alignment=Alignment(wrap_text=True); ws.row_dimensions[11].height=42
ws['A13']='Crédito'; ws['B13']='Proyecto econométrico grupal (UMSNH, 2025). Rol original individual: análisis exploratorio y visualización. La reconstrucción WDI y documentación de portafolio son una extensión individual.'; ws.merge_cells('B13:F13'); ws['B13'].alignment=Alignment(wrap_text=True); ws.row_dimensions[13].height=42
ws['A15']='Navegación'; ws['B15']='PDF reconstruido'; ws['C15']='WDI 2011-2024'; ws['D15']='Cambios anuales'; ws['E15']='Diccionario'
for col,wid in {'A':22,'B':27,'C':19,'D':18,'E':16,'F':16}.items(): ws.column_dimensions[col].width=wid
ws.freeze_panes='A3'

# Reconstructed source table.
pdf=wb.create_sheet('PDF reconstruido'); title(pdf,'Transcripción de la tabla del PDF (solo auditoría)',5)
labels=['Año','Exportaciones según PDF (valor impreso)','PIB China según PDF (valor impreso)','Índice exportaciones 2015=100 según PDF','Índice PIB China 2015=100 según PDF']
header(pdf,2,labels)
for i,r in enumerate(pdf_rows,3):
    vals=[int(r['year']),float(r['mexico_exports_as_printed_pdf']),float(r['china_gdp_as_printed_pdf']),float(r['mexico_exports_index_2015_100_as_printed']),float(r['china_gdp_index_2015_100_as_printed'])]
    for j,v in enumerate(vals,1): pdf.cell(i,j,v)
    for c in range(2,6): pdf.cell(i,c).number_format='#,##0.0000'
pdf['A19']='Nota:'; pdf['B19']='Valores transcritos; el PDF no deja trazables códigos/unidades. No son una descarga verificada.'; pdf.merge_cells('B19:E19'); pdf['B19'].alignment=Alignment(wrap_text=True); pdf.row_dimensions[19].height=30
for col,wid in {'A':12,'B':27,'C':28,'D':31,'E':31}.items(): pdf.column_dimensions[col].width=wid
pdf.freeze_panes='B3'; pdf.auto_filter.ref=f'A2:E{2+len(pdf_rows)}'

# WDI observations and live formulas.
wdi=wb.create_sheet('WDI 2011-2024'); title(wdi,'Banco Mundial WDI: niveles e índices base 2015=100',7)
header(wdi,2,['Año','China GDP (current US$)','Mexico merchandise exports (current US$)','China GDP index (2015=100)','Mexico exports index (2015=100)','China GDP YoY change','Mexico exports YoY change'])
for i,yr in enumerate(years,3):
    wdi.cell(i,1,yr); wdi.cell(i,2,china[yr]); wdi.cell(i,3,mexico[yr])
    wdi.cell(i,4,f'=B{i}/B{years.index(2015)+3}*100'); wdi.cell(i,5,f'=C{i}/C{years.index(2015)+3}*100')
    if i==3: wdi.cell(i,6,''); wdi.cell(i,7,'')
    else: wdi.cell(i,6,f'=IFERROR(B{i}/B{i-1}-1,"")'); wdi.cell(i,7,f'=IFERROR(C{i}/C{i-1}-1,"")')
    for c in [2,3]: wdi.cell(i,c).number_format='$#,##0;($#,##0);-'
    for c in [4,5]: wdi.cell(i,c).number_format='0.00'
    for c in [6,7]: wdi.cell(i,c).number_format='0.0%'
wdi['A18']='API updated'; wdi['B18']=meta_china['lastupdated']; wdi['C18']='Downloaded'; wdi['D18']=BUILD_DATE.isoformat(); wdi['E18']='Source ID'; wdi['F18']=meta_china.get('sourceid','2')
wdi['A19']='Indicators'; wdi['B19']='NY.GDP.MKTP.CD'; wdi['C19']='TX.VAL.MRCH.CD.WT'; wdi.merge_cells('C19:G19')
for col,wid in {'A':12,'B':27,'C':38,'D':25,'E':30,'F':23,'G':33}.items(): wdi.column_dimensions[col].width=wid
wdi.freeze_panes='B3'; wdi.auto_filter.ref='A2:G16'

# Annual changes and analytical summary.
ch=wb.create_sheet('Cambios anuales'); title(ch,'Cambios interanuales y asociación descriptiva',5)
header(ch,2,['Año','China GDP YoY','Mexico merchandise exports YoY','Notas',''])
for row,yr in enumerate(years[1:],3):
    srcrow=row+1
    ch.cell(row,1,yr); ch.cell(row,2,f"='WDI 2011-2024'!F{srcrow}"); ch.cell(row,3,f"='WDI 2011-2024'!G{srcrow}")
    ch.cell(row,2).number_format='0.0%'; ch.cell(row,3).number_format='0.0%'
ch['A17']='Métrica'; ch['B17']='Resultado'
for c in [ch['A17'],ch['B17']]: c.font=Font(name='Arial',bold=True,color=white); c.fill=PatternFill('solid',fgColor=teal)
ch['A18']='Correlación cambios anuales'; ch['B18']='=CORREL(B3:B15,C3:C15)'; ch['B18'].number_format='0.0000'
ch['A19']='R² cambios anuales'; ch['B19']='=RSQ(C3:C15,B3:B15)'; ch['B19'].number_format='0.0000'
ch['A20']='Pendiente OLS, decimal/decimal'; ch['B20']='=SLOPE(C3:C15,B3:B15)'; ch['B20'].number_format='0.0000'
ch['A21']='Intercepto OLS'; ch['B21']='=INTERCEPT(C3:C15,B3:B15)'; ch['B21'].number_format='0.0000'
ch['A22']='Correlación en niveles'; ch['B22']="=CORREL('WDI 2011-2024'!B3:B16,'WDI 2011-2024'!C3:C16)"; ch['B22'].number_format='0.0000'
ch['A23']='R² en niveles'; ch['B23']="=RSQ('WDI 2011-2024'!C3:C16,'WDI 2011-2024'!B3:B16)"; ch['B23'].number_format='0.0000'
ch['A25']='Interpretación'; ch['B25']='La pendiente es descriptiva; no representa un efecto causal ni un pronóstico.'; ch.merge_cells('B25:E25'); ch['B25'].alignment=Alignment(wrap_text=True); ch.row_dimensions[25].height=34
for col,wid in {'A':37,'B':19,'C':35,'D':22,'E':16}.items(): ch.column_dimensions[col].width=wid
ch.freeze_panes='A3'

# Charts in workbook.
line=LineChart(); line.title='Índices WDI, base 2015=100'; line.y_axis.title='Índice'; line.x_axis.title='Año'; line.height=8.5; line.width=17
line.add_data(Reference(wdi,min_col=4,max_col=5,min_row=2,max_row=16),titles_from_data=True); line.set_categories(Reference(wdi,min_col=1,min_row=3,max_row=16)); line.style=13
ch.add_chart(line,'E2')
sc=ScatterChart(); sc.title='Cambios anuales de PIB y exportaciones'; sc.x_axis.title='China GDP YoY change'; sc.y_axis.title='Mexico merchandise exports YoY change'; sc.height=8.5; sc.width=15; sc.style=13
xvalues=Reference(ch,min_col=2,min_row=3,max_row=15); yvalues=Reference(ch,min_col=3,min_row=3,max_row=15)
ser=Series(yvalues,xvalues,title='Annual changes'); ser.graphicalProperties.line.noFill=True; ser.marker.symbol='circle'; ser.marker.size=7; sc.series.append(ser); ch.add_chart(sc,'E19')

# Dictionary.
dic=wb.create_sheet('Diccionario'); title(dic,'Diccionario, procedencia y límites',5)
header(dic,2,['Campo','Descripción','Unidad / formato','Fuente','Uso / límite'])
rows=[
('year','Año calendario','Año','Banco Mundial / PDF transcrito','2011–2024; 14 niveles y 13 cambios'),
('NY.GDP.MKTP.CD','GDP (current US$), China','USD corrientes','WDI; source 2','No es PIB real; contiene efectos de precios y tipo de cambio'),
('TX.VAL.MRCH.CD.WT','Merchandise exports (current US$), Mexico','USD corrientes','WDI; source 2','Exportaciones de mercancías; no equivale a total de bienes y servicios'),
('PDF values','Valores e índices transcritos del PDF corregido','Unidades impresas no documentadas','Documento grupal UMSNH, 2025','Solo auditoría; no tratar como serie WDI verificada'),
('YoY change','Valor_t / Valor_t-1 − 1','Proporción; formateada como %','Fórmula Excel','13 pares, etiquetados por año final'),
('2015=100 index','Valor del año / valor de 2015 × 100','Índice','Fórmula Excel','Solo para graficar tendencias; no cambia las unidades originales')]
for r in rows: dic.append(r)
for row in dic.iter_rows(min_row=3,max_row=2+len(rows),min_col=1,max_col=5):
    for c in row: c.alignment=Alignment(wrap_text=True,vertical='top'); c.border=Border(bottom=thin)
for col,wid in {'A':28,'B':42,'C':27,'D':34,'E':55}.items(): dic.column_dimensions[col].width=wid
for i in range(3,3+len(rows)): dic.row_dimensions[i].height=42
dic.freeze_panes='A3'

# Consistent font, tabs and workbook settings.
for sh in wb.worksheets:
    sh.sheet_properties.pageSetUpPr.fitToPage=True
    sh.page_setup.orientation='landscape'; sh.page_setup.fitToWidth=1; sh.page_setup.fitToHeight=0
    for row in sh.iter_rows():
        for c in row:
            if c.value is not None:
                c.font=Font(name='Arial',size=c.font.sz or 10,bold=c.font.bold,color=c.font.color)
                c.alignment=Alignment(horizontal=c.alignment.horizontal,vertical=c.alignment.vertical or 'center',wrap_text=c.alignment.wrap_text)

book=ROOT/'analisis_pib_china_exportaciones_mexico.xlsx'
wb.calculation.fullCalcOnLoad=True; wb.calculation.forceFullCalc=True; wb.calculation.calcMode='auto'
wb.save(book)
# Recalculate formulas and caches using LibreOffice if available.
lo=shutil.which('libreoffice') or shutil.which('soffice')
if lo:
    tmp=ROOT/'.lo_recalc'; tmp.mkdir(exist_ok=True)
    p=subprocess.run([lo,'-env:UserInstallation=file://'+str(tmp/'profile'),'--headless','--convert-to','xlsx','--outdir',str(tmp),str(book)],capture_output=True,text=True,timeout=120)
    candidate=tmp/book.name
    if candidate.exists(): shutil.copy2(candidate,book)
    shutil.rmtree(tmp,ignore_errors=True)

# Start page, Spanish documentation and English README.
(ROOT/'README.md').write_text(f'''# PIB de China y exportaciones de mercancías de México\n\n**Caso de portafolio de análisis de datos y comercio exterior (2011–2024).** La pregunta original del ejercicio grupal se conserva, pero la transcripción del PDF se separa de una reconstrucción reproducible con indicadores oficiales del Banco Mundial. En la serie WDI, la correlación de los cambios interanuales es **{corr_growth:.4f}** y el R² descriptivo es **{r2_growth:.4f}** con 13 pares. Es una asociación exploratoria; no mide causalidad ni sustenta un pronóstico.\n\n## Crédito del proyecto\n\nEl análisis econométrico original fue un trabajo grupal realizado en la Universidad Michoacana de San Nicolás de Hidalgo. Mi rol fue **Análisis exploratorio y visualización**. Esta extensión individual añade una reconstrucción auditable, contraste con series oficiales de la API del Banco Mundial, limpieza y documentación en Excel/Markdown, visualizaciones finales y redacción de limitaciones.\n\n## Pregunta y alcance\n\n¿Cómo evolucionaron el PIB de China y las exportaciones de México entre 2011 y 2024, y qué asociación aparece en sus cambios anuales? Para la reestimación se usan PIB de China en dólares corrientes (`NY.GDP.MKTP.CD`) y exportaciones de mercancías de México en dólares corrientes (`TX.VAL.MRCH.CD.WT`). El segundo indicador no equivale a exportaciones totales de bienes y servicios ni se afirma que sea la serie original del PDF.\n\n## Estructura\n\n- `analisis_pib_china_exportaciones_mexico.xlsx`: hojas de inicio, reconstrucción del PDF, series WDI, cambios anuales, análisis con fórmulas, gráficas y diccionario.\n- `data/tabla_reconstruida_del_pdf.csv`: transcripción del documento grupal, únicamente para auditoría.\n- `data/series_oficiales_banco_mundial_2011_2024.csv`: descarga limpia de los dos indicadores WDI.\n- `data/cambios_anuales_wdi_2012_2024.csv`: tasas interanuales derivadas.\n- `data/raw/`: respuestas JSON originales de la API, con metadatos de actualización.\n- `docs/`: planteamiento, fuentes, diccionario, bitácora y hallazgos.\n- `docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf`: PDF corregido de referencia usado para citar y auditar las cifras grupales.\n- `images/`: tendencias oficiales y dispersión de variaciones anuales.\n- `scripts/build_portfolio_project.py`: código que regenera tablas, libro y figuras desde los JSON archivados.\n\n## Hallazgos principales\n\nEl PIB nominal de China pasó de USD 7.67 billones en 2011 a USD 18.73 billones en 2024. Las exportaciones de mercancías de México pasaron de USD 349.57 mil millones a USD 617.68 mil millones en el mismo periodo [1] [2]. Los montos están expresados en dólares corrientes y reflejan también precios y movimientos cambiarios.\n\nLa correlación entre niveles es {corr_level:.4f} (R²={r2_level:.4f}), pero las dos series nominales muestran tendencias ascendentes, por lo que este ajuste no se interpreta como relación económica causal. En cambios anuales, la correlación es {corr_growth:.4f} y la pendiente OLS descriptiva es {slope:.5f}; la muestra contiene solo 13 pares y es sensible a años individuales.\n\nLa auditoría de la tabla impresa en el PDF reproduce la ecuación `Y estimada = -43.1203 + 1.5386 X`, con R²=0.7941 y R² ajustado=0.7769 para sus índices transcritos. El informe original no documenta códigos, unidades, fecha de extracción ni base de datos, así que esos resultados no se combinan con WDI. El PDF informa DW=0.4148, consistente con autocorrelación positiva bajo los supuestos de la prueba; esto limita la inferencia clásica.\n\n## Visualizaciones\n\n![Tendencias WDI indexadas a 2015=100](images/tendencias_wdi_2011_2024.png)\n\n![Dispersión de los cambios anuales en las series WDI](images/dispersion_variaciones_anuales.png)\n\n## Reproducir el trabajo\n\n1. Abre `analisis_pib_china_exportaciones_mexico.xlsx` en Excel o impórtalo en Google Sheets.\n2. Revisa `PDF reconstruido` como una transcripción de auditoría, no como una base oficial identificada.\n3. Revisa `WDI 2011-2024` y `Cambios anuales`; las tasas se calculan con fórmulas del libro.\n4. Para regenerar artefactos desde las respuestas archivadas, ejecuta `python scripts/build_portfolio_project.py` con Python y `openpyxl`, `numpy` y `matplotlib`.\n\n## Limitaciones\n\nEl periodo contiene 14 observaciones anuales y 13 pares de cambios. Las series son nominales; no controlan inflación, tipo de cambio, demanda de Estados Unidos, composición de exportaciones ni otros factores. La reestimación es descriptiva, no causal. No se hace inferencia fuerte ni pronóstico con esta muestra.\n\n## Documentos\n\n- [Planteamiento del caso](docs/planteamiento.md)\n- [Fuentes y procedencia](docs/fuentes_datos.md)\n- [Diccionario de datos](docs/diccionario_datos.md)\n- [Bitácora de limpieza](docs/bitacora_limpieza.md)\n- [Hallazgos iniciales](docs/hallazgos_iniciales.md)\n- [Resumen ejecutivo en inglés](README.en.md)\n\n## Referencias\n\n[1]: https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json "World Bank API: China GDP current US dollars"\n[2]: https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json "World Bank API: Mexico merchandise exports current US dollars"\n[3]: docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf "Trabajo final de econometría UMSNH, versión corregida usada como fuente de auditoría"\n''',encoding='utf-8')

(ROOT/'README.en.md').write_text(f'''# China’s GDP and Mexico’s merchandise exports\n\n**An econometrics and foreign-trade portfolio case study (2011–2024).** The original team project’s question is preserved, while its PDF transcription is kept separate from a reproducible update using official World Bank indicators. Across 13 annual-change pairs, the WDI series have a correlation of **{corr_growth:.4f}** and a descriptive R² of **{r2_growth:.4f}**. This is an exploratory association, not a causal estimate or a forecast.\n\n## Project credit\n\nThe original econometrics assignment was completed as a group project at Universidad Michoacana de San Nicolás de Hidalgo. My role was **Exploratory analysis and visualization**. This individual portfolio extension adds an auditable reconstruction, a comparison with official World Bank API series, data cleaning and documentation in Excel/Markdown, final visualizations, and a discussion of limitations.\n\n## Research question and data\n\nHow did China’s GDP and Mexico’s exports evolve from 2011 to 2024, and what descriptive association appears in their annual changes? The reproducible update uses China GDP in current U.S. dollars (`NY.GDP.MKTP.CD`) and Mexico merchandise exports in current U.S. dollars (`TX.VAL.MRCH.CD.WT`). The latter is not total exports of goods and services, and it is not claimed to be the unidentified export series in the class PDF.\n\nChina’s nominal GDP increased from USD 7.67 trillion in 2011 to USD 18.73 trillion in 2024. Mexico’s merchandise exports increased from USD 349.57 billion to USD 617.68 billion over the same period [1] [2]. These current-dollar values also reflect prices and exchange-rate movements.\n\nThe correlation between levels is {corr_level:.4f} (R²={r2_level:.4f}), but both nominal series trend upward, so this fit is not interpreted as a causal economic relationship. In annual changes, the correlation is {corr_growth:.4f}, and the descriptive OLS slope is {slope:.5f}. The sample contains only 13 annual pairs and is sensitive to individual years.\n\nThe PDF-table audit reproduces `Y hat = -43.1203 + 1.5386 X`, R²=0.7941, and adjusted R²=0.7769 for the transcribed index values. The classroom report does not document indicator codes, units, download date, or its underlying dataset. Its results are therefore kept separate from WDI. The PDF reports a Durbin–Watson statistic of 0.4148, consistent with positive residual autocorrelation under the test assumptions, which limits conventional inference.\n\n## Files\n\n- `analisis_pib_china_exportaciones_mexico.xlsx`: formula-driven workbook with PDF reconstruction, WDI data, annual changes, charts, and a data dictionary.\n- `data/`: audit transcription, clean official series, annual changes, and raw API JSON.\n- `docs/`: scope, source notes, dictionary, cleaning log, initial findings, and the corrected PDF used as the cited classroom source.\n- `images/`: final trend and annual-change scatter plots.\n- `scripts/build_portfolio_project.py`: rebuilds data tables, workbook, and figures from the archived JSON responses.\n\n## Visuals\n\n![World Bank series indexed to 2015=100](images/tendencias_wdi_2011_2024.png)\n\n![Scatter plot of annual changes in the World Bank series](images/dispersion_variaciones_anuales.png)\n\n## Limitations\n\nThe period contains 14 annual levels and 13 annual-change pairs. Both series are nominal and do not control for inflation, exchange rates, U.S. demand, export composition, or other factors. The analysis is descriptive rather than causal. The small sample does not support strong inference or a forecast.\n\n## References\n\n[1]: https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json "World Bank API: China GDP current US dollars"\n[2]: https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json "World Bank API: Mexico merchandise exports current US dollars"\n[3]: docs/fuentes/trabajo_final_econometria_umsnh_2025.pdf "UMSNH final econometrics assignment, corrected audit copy"\n''',encoding='utf-8')

(DOCS/'planteamiento.md').write_text('''# Planteamiento del caso\n\n## Pregunta de análisis\n\n¿Cómo evolucionaron el PIB de China y las exportaciones de México entre 2011 y 2024, y qué asociación descriptiva aparece entre sus cambios anuales?\n\nLa pregunta proviene de un proyecto econométrico grupal realizado en la Universidad Michoacana de San Nicolás de Hidalgo. Mi contribución individual en el proyecto original fue **Análisis exploratorio y visualización**. Esta extensión de portafolio reconstruye de forma auditable los datos impresos en el PDF, los contrasta con series identificables de WDI y documenta el flujo de análisis.\n\n## Variables de la reestimación\n\n- PIB de China, dólares corrientes: indicador WDI `NY.GDP.MKTP.CD`.\n- Exportaciones de mercancías de México, dólares corrientes: indicador WDI `TX.VAL.MRCH.CD.WT`.\n- Periodo: 2011–2024, con 14 niveles anuales y 13 cambios interanuales.\n\nEl indicador de mercancías representa exportaciones de bienes. No es una medida equivalente al total de bienes y servicios ni se puede afirmar que sea la serie desconocida utilizada por el equipo en su PDF.\n\n## Objetivos\n\n1. Transcribir las observaciones visibles del PDF sin tratarlas como una descarga oficial verificada.\n2. Recuperar de forma reproducible los dos indicadores WDI para el mismo periodo.\n3. Comparar tendencias en niveles y asociación en cambios anuales.\n4. Practicar cálculos y visualización en Excel o Google Sheets.\n5. Reportar límites de interpretación y evitar lenguaje causal.\n\n## Crédito y alcance individual\n\nEl análisis original fue un trabajo grupal. Mi rol fue **Análisis exploratorio y visualización**. La reconstrucción auditable, el contraste WDI, la limpieza/documentación en Excel y Markdown, las visualizaciones finales y la redacción de limitaciones corresponden a la extensión individual para el portafolio.\n''',encoding='utf-8')

(DOCS/'fuentes_datos.md').write_text(f'''# Fuentes y procedencia de datos\n\n## Fuente primaria de la reestimación\n\nSe consultó la API de indicadores del Banco Mundial para el periodo 2011–2024. Las respuestas JSON se conservan en `data/raw/` sin reorganizar sus observaciones originales. La API declara la última actualización de WDI como **{meta_china['lastupdated']}**; la descarga de este repositorio se realizó el **{BUILD_DATE.isoformat()}**.\n\n| País | Indicador | Código | Medida | Endpoint archivado |\n|---|---|---|---|---|\n| China | GDP (current US$) | `NY.GDP.MKTP.CD` | USD corrientes | `data/raw/world_bank_china_gdp_api.json` |\n| México | Merchandise exports (current US$) | `TX.VAL.MRCH.CD.WT` | USD corrientes | `data/raw/world_bank_mexico_merch_exports_api.json` |\n\nLas series oficiales limpias están en `data/series_oficiales_banco_mundial_2011_2024.csv`. `data/cambios_anuales_wdi_2012_2024.csv` contiene tasas de cambio calculadas a partir de los niveles anuales.\n\n## Fuente del ejercicio grupal\n\n`fuentes/trabajo_final_econometria_umsnh_2025.pdf` es la versión corregida del documento original que se usó para auditar sus cálculos y conservarlo como fuente citada. La tabla del PDF se transcribió en `data/tabla_reconstruida_del_pdf.csv`. El documento refiere al Banco Mundial e INEGI de forma general, pero no registra los códigos de indicador, unidades originales, versión de descarga ni archivo de datos. Por ello la transcripción no se presenta como una descarga original verificada.\n\n## Distinciones de medición\n\nPIB en dólares corrientes combina cambios de producción real, precios y conversión cambiaria. Las exportaciones de mercancías cubren bienes y no el conjunto de bienes y servicios. La medida WDI de México se usa como una serie pública reproducible para el contraste, no como sustituto demostrado de la variable original del equipo.\n\n## Referencias\n\n- [World Bank API: China GDP, current US$](https://api.worldbank.org/v2/country/CHN/indicator/NY.GDP.MKTP.CD?date=2011%3A2024&format=json)\n- [World Bank API: Mexico merchandise exports, current US$](https://api.worldbank.org/v2/country/MEX/indicator/TX.VAL.MRCH.CD.WT?date=2011%3A2024&format=json)\n- [World Bank API Indicator Queries](https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries)\n- [PDF citado](fuentes/trabajo_final_econometria_umsnh_2025.pdf)\n''',encoding='utf-8')

(DOCS/'diccionario_datos.md').write_text('''# Diccionario de datos\n\n| Campo | Definición | Unidad | Procedencia | Tratamiento |\n|---|---|---|---|---|\n| `year` | Año calendario | Año | API WDI o transcripción del PDF | 2011–2024 |\n| `china_gdp_current_usd_WDI_NY.GDP.MKTP.CD` | PIB de China a precios de comprador | USD corrientes | World Bank WDI | Nivel nominal; no deflactado |\n| `mexico_merchandise_exports_current_usd_WDI_TX.VAL.MRCH.CD.WT` | Exportaciones de mercancías de México | USD corrientes | World Bank WDI | Bienes; no total de bienes y servicios |\n| `mexico_exports_as_printed_pdf` | Valor impreso como exportaciones en el PDF grupal | Unidad no especificada | Transcripción del PDF | Solo auditoría; no verificado |\n| `china_gdp_as_printed_pdf` | Valor impreso como PIB de China en el PDF grupal | Unidad no especificada | Transcripción del PDF | Solo auditoría; no verificado |\n| `*_index_2015_100_as_printed` | Índice impreso con base 2015=100 | Índice | Transcripción del PDF | No es un valor monetario |\n| `china_gdp_yoy_pct` | Cambio relativo anual del PIB WDI | Proporción; puede mostrarse como % | Calculado | `valor_t / valor_(t-1) - 1` |\n| `mexico_merchandise_exports_yoy_pct` | Cambio relativo anual de exportaciones WDI | Proporción; puede mostrarse como % | Calculado | `valor_t / valor_(t-1) - 1` |\n| `china_gdp_index_2015_100` | PIB dividido por su valor de 2015 y multiplicado por 100 | Índice | Calculado en Excel | Visualizar tendencia en escala común, no convertir unidades |\n| `mexico_exports_index_2015_100` | Exportaciones divididas por su valor de 2015 y multiplicadas por 100 | Índice | Calculado en Excel | Visualizar tendencia en escala común |\n\nLos CSV denominados `tabla_reconstruida_del_pdf.csv` y `series_oficiales_banco_mundial_2011_2024.csv` son archivos separados por diseño.\n''',encoding='utf-8')

(DOCS/'bitacora_limpieza.md').write_text(f'''# Bitácora de limpieza y procesamiento\n\n## Procedimiento\n\n1. Se guardaron las respuestas JSON crudas de la API del Banco Mundial en `data/raw/`. Las dos respuestas contienen 14 observaciones y reportan actualización WDI **{meta_china['lastupdated']}**.\n2. Se ordenaron las observaciones de forma ascendente por año y se seleccionó 2011–2024. No se imputaron valores faltantes.\n3. Se exportaron los niveles oficiales a `data/series_oficiales_banco_mundial_2011_2024.csv`, manteniendo USD corrientes.\n4. Se calculó cada cambio interanual con `valor_t / valor_(t-1) - 1`. Esto genera 13 observaciones por indicador, asociadas con el año final del intervalo.\n5. Se conservaron por separado las 14 filas transcritas del PDF en `data/tabla_reconstruida_del_pdf.csv`. No se reemplazó ni completó la base de origen del equipo.\n6. En el libro, los índices de tendencia se calculan con el valor del año dividido entre el valor de 2015, multiplicado por 100. Las fórmulas de crecimiento y estadística descriptiva permanecen editables.\n7. Las gráficas se generan con Matplotlib desde los JSON archivados mediante `scripts/build_portfolio_project.py`.\n\n## Validaciones\n\n- Años requeridos presentes para ambas series: 2011–2024.\n- Conteo: 14 niveles anuales y 13 variaciones.\n- Países/códigos: CHN con `NY.GDP.MKTP.CD`; MEX con `TX.VAL.MRCH.CD.WT`.\n- No se detectaron valores ausentes en el periodo recuperado.\n- Las unidades de los niveles oficiales se mantienen como USD corrientes.\n\n## Reproducir\n\nDesde la raíz del proyecto, ejecutar `python scripts/build_portfolio_project.py`. El script lee los JSON ya archivados y reconstruye CSV, libro y figuras. Para volver a descargar datos, consultar los endpoints citados en `fuentes_datos.md` y guardar la respuesta JSON antes de ejecutar el script.\n''',encoding='utf-8')

(DOCS/'hallazgos_iniciales.md').write_text(f'''# Hallazgos iniciales\n\nEn el WDI, el PIB nominal de China subió de USD {X[0]/1e12:.2f} billones en 2011 a USD {X[-1]/1e12:.2f} billones en 2024. Las exportaciones de mercancías de México aumentaron de USD {Y[0]/1e9:.2f} mil millones a USD {Y[-1]/1e9:.2f} mil millones. Las cifras son dólares corrientes.\n\nLa correlación de los niveles es **{corr_level:.4f}** y el R² de una regresión lineal simple en niveles es **{r2_level:.4f}**. Como las dos series nominales tienen tendencia temporal, esos valores no identifican una relación causal.\n\nEn los cambios anuales, la correlación es **{corr_growth:.4f}**, con **13 pares**. La pendiente OLS descriptiva es **{slope:.5f}** y el intercepto **{intercept:.5f}** cuando las variaciones se codifican como proporciones. Un aumento de 0.01 en el crecimiento del PIB nominal se asocia mecánicamente con aproximadamente {slope*0.01:.4f} de cambio en exportaciones, cerca de {slope:.2f} puntos porcentuales por punto porcentual; esto no es un efecto causal.\n\nLa mayor variación anual de las exportaciones de la muestra fue en **{max_gy}** ({gY.max()*100:.1f}%). La menor fue en **{min_gy}** ({gY.min()*100:.1f}%). El contraste con el PDF queda separado: la ecuación auditada se refiere únicamente a índices impresos de procedencia y unidades no documentadas.\n\nLa serie es corta, nominal y no controla factores comerciales y macroeconómicos. Por eso, el hallazgo sirve como descripción y ejercicio de visualización, no como explicación causal ni pronóstico.\n\n![Tendencias WDI](../images/tendencias_wdi_2011_2024.png)\n\n![Cambios anuales WDI](../images/dispersion_variaciones_anuales.png)\n''',encoding='utf-8')

# Git hygiene and validate the corrected 13-page PDF used as the audit citation.
(ROOT/'.gitignore').write_text('''~$*.xlsx\n*.tmp\n*.log\n__pycache__/\n.DS_Store\nThumbs.db\n.lo_recalc/\n''',encoding='utf-8')
target_pdf=SOURCES/'trabajo_final_econometria_umsnh_2025.pdf'
assert target_pdf.exists(), f'Missing cited PDF: {target_pdf}'
pdf_info=subprocess.run(['pdfinfo',str(target_pdf)],check=True,capture_output=True,text=True).stdout
assert 'Pages:           13' in pdf_info

# Workbook QA: formulas present and no broken references in formulas.
check=load_workbook(book,data_only=False)
assert check.sheetnames==['Inicio','PDF reconstruido','WDI 2011-2024','Cambios anuales','Diccionario']
assert check['WDI 2011-2024']['D7'].data_type=='f'  # rebased index formula
assert check['Cambios anuales']['B18'].data_type=='f'
assert check['Cambios anuales']['B19'].data_type=='f'
assert check['Cambios anuales']['B20'].data_type=='f'
for sh in check.worksheets:
    for row in sh.iter_rows():
        for c in row:
            if c.data_type=='f': assert '#REF!' not in c.value and '#DIV/0!' not in c.value
# Save a verification report for reproducible build state.
verify={'built_on':BUILD_DATE.isoformat(),'wdi_last_updated':meta_china['lastupdated'],'china_observations':len(china),'mexico_observations':len(mexico),'years':years,'annual_change_pairs':len(gX),'level_correlation':corr_level,'level_r2':r2_level,'growth_correlation':corr_growth,'growth_r2':r2_growth,'growth_slope':slope,'growth_intercept':intercept,'source_pdf_pages':13}
print(json.dumps(verify,indent=2))
print('Built',book,'PDF',target_pdf)
