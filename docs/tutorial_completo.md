# Tutorial completo de Capital Analytics

## 1. Abrir la aplicación

Instala Python 3.11 o superior y las dependencias:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1
```

Abre en el mismo equipo `http://127.0.0.1:8501`. Deja abierta la consola de Streamlit: la opción `runOnSave` vuelve a ejecutar la aplicación al guardar cambios en los archivos del proyecto, sin descargarlo de nuevo. Si los cambios se hicieron en GitHub desde otro equipo, primero ejecuta `git pull` desde esta carpeta.

La aplicación corre en el navegador y no envía los cálculos a una API externa. En teléfonos, la interfaz se adapta cuando se publique en un servidor accesible desde esos dispositivos; la ejecución local en `127.0.0.1` sólo abre el sitio en ese mismo equipo.

## 2. Ingresar un proyecto

En la barra **Proyecto**, completa:

1. Nombre del proyecto.
2. Inversión inicial positiva. El sistema la convierte en el egreso del período cero, (FC_0=-I_0).
3. Moneda y periodicidad.
4. Tasa de descuento porcentual correspondiente a cada período.
5. Cantidad de períodos y flujo neto en cada uno. Puedes editar ingresos o egresos.

La tasa y el flujo deben usar la misma periodicidad. Por ejemplo, si cada fila representa un mes, ingresa la tasa mensual. El programa no convierte tasas.

## 3. Cargar un caso académico

El selector superior ofrece ocho ejemplos: el caso obligatorio con TIR de 10 % y 20 %, un flujo convencional, dos tasas distintas para el caso de cierre ambiental, proyectos de diferente escala, un caso sin TIR real y una TIR negativa. Elige uno y pulsa **Cargar ejemplo seleccionado**. Los ejemplos sustituyen los datos actuales de la sesión.

## 4. Entender la evaluación económica

En la pestaña **Evaluación económica** encontrarás:

- **VAN:** suma los flujos descontados a la tasa elegida. Si es positivo, el proyecto crea valor a esa tasa; si es negativo, no la alcanza. La clasificación usa una tolerancia relativa de (10^{-8}).
- **TIR:** puede haber una, varias o ninguna. Cada raíz encontrada se sustituye de nuevo en el VAN. Con múltiples TIR, la recomendación se basa en el VAN de la tasa ingresada.
- **TIRM:** usa la tasa ingresada tanto para financiar egresos como para reinvertir ingresos. Es un indicador complementario y no sustituye el VAN.
- **Razón beneficio/costo:** valor presente de flujos positivos dividido por el valor presente absoluto de flujos negativos.
- **Recuperaciones simple y descontada:** período interpolado en el que el saldo acumulado se recupera. Sólo aparece si se mantiene recuperado al final; si el saldo vuelve a negativo, la aplicación lo advierte.
- **Tabla de flujos:** muestra flujos, factores, valores presentes y acumulados.

Los resultados dependen de los flujos y supuestos ingresados. La TIR y los indicadores complementarios pueden ser sensibles a precisión y condicionamiento numérico.

## 5. Analizar gráficos y escenarios

En **Análisis gráfico**, ajusta el rango de tasas, localiza los cruces VAN = 0 y consulta el gráfico de flujos. Puedes descargar el gráfico como HTML interactivo.

En **Simulador de escenarios**, compara Base, Optimista y Pesimista, o define tu propio cambio en ingresos, egresos, inversión y tasa. El simulador de cambios permite modificar inversión, flujos futuros y tasa con controles porcentuales. Los resultados simulados no reemplazan ni modifican el proyecto base.

## 6. Exportar resultados

En la evaluación puedes descargar la tabla en CSV y un informe PDF. El análisis gráfico permite descargar HTML. Para importar datos, carga un archivo CSV con la columna `Flujo de caja` o `flujo`; si no encuentra esos nombres, utiliza la última columna.

## 7. Límites y respaldo

La aplicación no guarda automáticamente proyectos entre sesiones ni utiliza servicios externos. Guarda tus entradas por separado si necesitas volver a usarlas. Las TIR cercanas entre sí y los flujos con magnitudes muy dispares pueden perder precisión en doble precisión. Para la comparación de versiones y límites del motor, consulta [comparacion_versiones.md](comparacion_versiones.md).
