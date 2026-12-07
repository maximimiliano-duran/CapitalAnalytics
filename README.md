# Evaluador inteligente de proyectos de inversión

Aplicación local en español para evaluar proyectos mediante VAN, detección de una o varias TIR, análisis de sensibilidad y escenarios. Incluye el caso académico obligatorio con dos TIR.

## Objetivos

Calcular e interpretar indicadores financieros, identificar ambigüedades de la TIR y explicar recomendaciones en función de los supuestos ingresados.

## Tecnologías

Python 3.11+, Streamlit, NumPy, NumPy Financial, SciPy, Pandas, Plotly, Pytest y ReportLab. No hay APIs ni servicios externos.

## Arquitectura

- `core/`: VAN, análisis de TIR, validaciones, escenarios y recomendaciones, independiente de Streamlit.
- `components/`: gráficos y módulos de UI.
- `app.py`: interfaz de seis secciones con estado local de sesión.
- `tests/`: pruebas unitarias del motor matemático.
- `docs/`: requerimientos, fundamentos, plan de pruebas y manual.

## Instalación y ejecución (Windows)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Abra la dirección local que Streamlit muestra (habitualmente `http://localhost:8501`).

## Pruebas

```powershell
python -m pytest -q
```

El plan en `docs/plan_de_pruebas.md` identifica las pruebas que fueron ejecutadas en este entorno.

## Uso

Complete los datos de la barra lateral, edite los flujos de los períodos 1..n o importe CSV. La inversión inicial es automáticamente el flujo negativo del período cero. Use **Cargar prueba obligatoria** para cargar -100.000, 230.000, -132.000 y tasa 15 %. Las pestañas presentan evaluación, gráfico VAN/tasa, escenarios, recomendación y fundamentos.

Los escenarios Optimista y Pesimista usan supuestos de referencia visibles en pantalla. El escenario personalizado permite variar ingresos, egresos, inversión y tasa, además de editar cada flujo. Los resultados se pueden descargar en CSV y PDF.

## Fórmulas

`VAN = sum(FC_t/(1+r)^t)`, con `FC_0=-I_0`. La TIR resuelve `VAN(r)=0`. Para encontrar todas las tasas reales mayores que −100 %, el motor usa `x=1/(1+r)` y busca raíces positivas del polinomio de flujos mediante NumPy; también inspecciona raíces de la derivada para rescatar raíces repetidas. Toda raíz se comprueba en la ecuación del VAN. La clasificación de VAN usa tolerancia relativa `1e-8` a la escala de los flujos.

## Limitaciones

El cálculo polinómico en doble precisión puede perder exactitud con flujos de magnitudes muy dispares, raíces cercanas o polinomios mal condicionados. Raíces múltiples se verifican con residuo y pueden ser sensibles a tolerancias; una tasa exacta no constituye garantía de estabilidad económica. El modelo no incorpora impuestos, inflación, financiamiento, riesgo ni capital de trabajo salvo que se reflejen en los flujos. La periodicidad se declara y la tasa debe ingresarse en la misma unidad; no se convierte automáticamente.
