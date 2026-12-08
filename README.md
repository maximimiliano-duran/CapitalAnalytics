# Nexvalor · Analítica empresarial y evaluación de inversiones

Prototipo web adaptable en español para apoyar decisiones de pequeñas empresas. La primera entrega combina el módulo **Projects** para evaluar inversiones con un MVP de analítica de ingresos y gastos mediante archivos CSV y Excel. Nexvalor es una marca de trabajo provisional.

## Objetivos

Calcular e interpretar indicadores financieros, identificar ambigüedades de la TIR y explicar recomendaciones en función de los supuestos ingresados.

## Módulos incluidos

- **Projects:** VAN, una o varias TIR, TIRM, razón beneficio/costo, recuperación, escenarios y simulación.
- **Analítica empresarial:** importación local de CSV/XLSX, selección de hoja, sugerencia y confirmación de columnas, resumen mensual, categoría, alertas de datos y descarga CSV con trazabilidad.
- Los módulos de ventas avanzadas, inventario, pronóstico y automatización quedan como roadmap; todavía no forman parte de esta entrega.

## Tecnologías

Python 3.11+, Streamlit, NumPy, NumPy Financial, SciPy, Pandas, OpenPyXL, Plotly, Pytest y ReportLab. No hay APIs, servicios externos ni base de datos.

## Arquitectura

- `core/`: VAN, análisis de TIR, validaciones, escenarios y recomendaciones, independiente de Streamlit.
- `components/`: gráficos y módulos de UI.
- `app.py`: selector adaptable de áreas de trabajo.
- `services/empresas.py`: normalización empresarial trazable, sin dependencia de Streamlit.
- `components/business_dashboard.py`: interfaz del MVP empresarial.
- `tests/`: pruebas unitarias del motor matemático.
- `docs/`: requerimientos, fundamentos, plan de pruebas y manual.

## Instalación y ejecución (Windows)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1
```

Abra la dirección local que Streamlit muestra (habitualmente `http://127.0.0.1:8501`). Así el servidor sólo escucha en este equipo.

La configuración activa `runOnSave`: al guardar un cambio de código en esta misma carpeta, Streamlit vuelve a ejecutar la aplicación. Mantenga abierta la consola que inició el servidor. Si el cambio se hace en GitHub desde otro equipo, primero hay que traerlo a esta carpeta con `git pull`.

## Pruebas

```powershell
python -m pytest -q
```

El plan en `docs/plan_de_pruebas.md` identifica las pruebas que fueron ejecutadas en este entorno.

## Uso

En **Projects**, complete los datos de la barra lateral, edite los flujos de los períodos 1..n o importe CSV. En **Analítica empresarial**, pruebe los datos demostrativos o importe CSV/XLSX; revise y confirme las asignaciones de fecha, monto y tipo antes de obtener resultados. Consulte el tutorial completo en `docs/tutorial_completo.md`.

Los archivos se procesan en la sesión de esta aplicación local y no se persisten en una base de datos. No uses archivos confidenciales si el servidor se comparte en una red. El prototipo no autentica usuarios ni ofrece almacenamiento multiusuario.

Los escenarios Optimista y Pesimista usan supuestos de referencia visibles en pantalla. El escenario personalizado permite variar ingresos, egresos, inversión y tasa, además de editar cada flujo. Los resultados se pueden descargar en CSV y PDF.

## Fórmulas

`VAN = sum(FC_t/(1+r)^t)`, con `FC_0=-I_0`. La TIR resuelve `VAN(r)=0`. Para encontrar todas las tasas reales mayores que −100 %, el motor usa `x=1/(1+r)` y busca raíces positivas del polinomio de flujos mediante NumPy; también inspecciona raíces de la derivada para rescatar raíces repetidas. Toda raíz se comprueba en la ecuación del VAN. La clasificación de VAN usa tolerancia relativa `1e-8` a la escala de los flujos.

## Limitaciones

El cálculo polinómico en doble precisión puede perder exactitud con flujos de magnitudes muy dispares, raíces cercanas o polinomios mal condicionados. Raíces múltiples se verifican con residuo y pueden ser sensibles a tolerancias; una tasa exacta no constituye garantía de estabilidad económica. El modelo no incorpora impuestos, inflación, financiamiento, riesgo ni capital de trabajo salvo que se reflejen en los flujos. La periodicidad se declara y la tasa debe ingresarse en la misma unidad; no se convierte automáticamente.
