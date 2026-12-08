# Manual de usuario

1. Instale dependencias y ejecute `streamlit run app.py --server.address 127.0.0.1`. La interfaz se adapta a pantallas angostas; las tablas extensas pueden desplazarse horizontalmente. Este comando deja el servidor accesible sólo desde ese equipo.
2. En la barra lateral ingrese el nombre, inversión, moneda, periodicidad, tasa por período y flujos de caja. La cantidad de períodos ajusta la tabla editable.
3. En **Ejemplos académicos**, elija la prueba obligatoria y pulse **Cargar ejemplo seleccionado**. Se espera una TIR de 10 %, otra de 20 % y VAN de CLP 189,04 al 15 %.
4. Cambie la selección para explorar proyectos convencionales, dos TIR, ausencia de TIR y TIR negativa.
5. Consulte VAN, TIR, TIRM, razón B/C, recuperaciones y flujos acumulados en Evaluación económica.
6. En Análisis gráfico ajuste el rango de tasas, observe ceros y descargue el HTML interactivo.
7. En Simulador de escenarios compare Base, Optimista, Pesimista y Personalizado; los controles de cambios simulan inversión, flujos futuros y tasa sin modificar la base.
8. La pestaña de recomendación explica decisión y advertencias. Fundamentos contiene las definiciones.
9. Descargue resultados CSV o informe PDF. Puede importar un CSV con columna `Flujo de caja` o `flujo`.
