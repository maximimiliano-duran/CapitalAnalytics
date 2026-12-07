# Manual de usuario

1. Instale dependencias y ejecute `streamlit run app.py`.
2. En la barra lateral ingrese el nombre, inversión, moneda, periodicidad, tasa por período y flujos de caja. La cantidad de períodos ajusta la tabla editable.
3. Para el caso obligatorio pulse **Cargar prueba obligatoria**. Se espera una TIR de 10 %, otra de 20 % y VAN de CLP 189,04 al 15 %.
4. Consulte VAN, procedimiento y flujos descontados en Evaluación económica.
5. En Análisis gráfico ajuste el rango de tasas, observe ceros y descargue el HTML interactivo.
6. En Simulador de escenarios elija Optimista, Pesimista o Personalizado. Cambiar los escenarios no altera los valores base. Restablecer valores desde la barra lateral regresa al proyecto inicial.
7. La pestaña de recomendación explica decisión y advertencias. Fundamentos contiene las definiciones.
8. Descargue resultados CSV o informe PDF. Puede importar un CSV con columna `Flujo de caja` o `flujo`.
