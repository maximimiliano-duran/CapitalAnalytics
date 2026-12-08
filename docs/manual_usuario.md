# Manual de usuario

1. Instale dependencias y ejecute `streamlit run app.py --server.address 127.0.0.1`. La interfaz se adapta a pantallas angostas; las tablas extensas pueden desplazarse horizontalmente. Este comando deja el servidor accesible sólo desde ese equipo.
2. Elija **Projects · Evaluación de inversiones** para analizar proyectos, o **Analítica empresarial** para resumir movimientos importados.
3. En Projects, en la barra lateral ingrese el nombre, inversión, moneda, periodicidad, tasa por período y flujos de caja. La cantidad de períodos ajusta la tabla editable.
4. En **Ejemplos académicos**, elija la prueba obligatoria y pulse **Cargar ejemplo seleccionado**. Se espera una TIR de 10 %, otra de 20 % y VAN de CLP 189,04 al 15 %.
5. Consulte VAN, TIR, TIRM, razón B/C, recuperaciones y flujos acumulados en Evaluación económica. Gráficos, escenarios, recomendación y fundamentos están en sus pestañas. La rueda del mouse desplaza la página sin cambiar la escala de los gráficos; la barra de controles de Plotly está desactivada para prevenir zoom accidental.
6. Descargue resultados CSV o informe PDF. Puede importar un CSV con columna `Flujo de caja` o `flujo`.

## Analítica empresarial

1. Seleccione **Analítica empresarial** y elija datos de demostración o un archivo CSV/XLSX.
2. En Excel, seleccione la hoja que contiene los movimientos. Revise la vista previa de las filas originales.
3. Asigne fecha y monto. Tipo, categoría y descripción son opcionales. Las sugerencias se basan en nombres de columnas; confirma que coincidan con el significado real.
4. Seleccione formato de número: Chile (`1.234,56`) o internacional (`1,234.56`). Una columna con números almacenados como celdas numéricas se lee directamente.
5. Inspeccione la tabla normalizada y alertas. Fechas/montos inválidos, tipos desconocidos y duplicados se excluyen de los agregados; se informan con archivo, hoja y fila original. Los duplicados se marcan, no se borran.
6. Confirme la interpretación para ver ingresos, gastos, balance y gráficos. Descargue el CSV de movimientos revisados si lo necesita.

El panel no infiere columnas ambiguas ni modifica el archivo original. Revisa especialmente formatos, signo y clasificación antes de usar un resultado. Es un prototipo local, sin autenticación ni persistencia; evita compartir datos sensibles si el servidor queda expuesto a otras personas.
