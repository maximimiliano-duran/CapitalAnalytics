"""Vista local de analítica empresarial del MVP Nexvalor."""
import io

import pandas as pd
import plotly.express as px
import streamlit as st

from services.empresas import (
    filas_para_resumen,
    normalizar_movimientos,
    sugerir_columna,
)


def _leer_archivo(subido):
    contenido = subido.getvalue()
    nombre = subido.name
    if nombre.lower().endswith(".csv"):
        tabla = pd.read_csv(io.BytesIO(contenido), sep=None, engine="python", encoding="utf-8-sig")
        return tabla, "CSV"
    libro = pd.ExcelFile(io.BytesIO(contenido), engine="openpyxl")
    hoja = st.selectbox("Hoja del libro", libro.sheet_names, key=f"empresa_hoja_{nombre}")
    return pd.read_excel(io.BytesIO(contenido), sheet_name=hoja, engine="openpyxl"), hoja


def _demo():
    return pd.DataFrame([
        {"Fecha": "02-11-2026", "Tipo": "Venta", "Categoría": "Servicios", "Descripción": "Proyecto A", "Monto": "1.250.000"},
        {"Fecha": "06-11-2026", "Tipo": "Gasto", "Categoría": "Software", "Descripción": "Licencias", "Monto": "180.000"},
        {"Fecha": "12-11-2026", "Tipo": "Venta", "Categoría": "Soporte", "Descripción": "Plan mensual", "Monto": "420.000"},
        {"Fecha": "18-11-2026", "Tipo": "Gasto", "Categoría": "Operación", "Descripción": "Traslados", "Monto": "75.500"},
        {"Fecha": "25-11-2026", "Tipo": "Venta", "Categoría": "Servicios", "Descripción": "Proyecto B", "Monto": "860.000"},
        {"Fecha": "02-12-2026", "Tipo": "Gasto", "Categoría": "Software", "Descripción": "Renovación", "Monto": "90.000"},
    ])


def render_business_dashboard():
    st.markdown('<div class="hero"><h1>Nexvalor Technologies</h1><div>Transformamos datos en decisiones · Analítica empresarial</div></div>', unsafe_allow_html=True)
    st.caption("Prototipo local de MVP. La marca Nexvalor es provisional. Usa datos demostrativos o archivos autorizados; los archivos se procesan en esta sesión y no se guardan en una base de datos.")
    st.subheader("Movimientos del negocio")
    st.write("Carga un archivo, revisa sus columnas y confirma cómo interpretarlas antes de calcular el resumen.")
    origen = st.radio("Origen de datos", ["Archivo Excel o CSV", "Datos de demostración"], horizontal=True, key="empresa_origen")
    tabla = None
    archivo = "Datos de demostración.csv"
    hoja = "Movimientos"
    if origen == "Datos de demostración":
        tabla = _demo()
    else:
        subido = st.file_uploader("Seleccionar archivo", type=["csv", "xlsx"], key="empresa_archivo", help="Se aceptan CSV y libros Excel XLSX. No se sube a servicios externos.")
        if not subido:
            st.info("Selecciona un archivo o cambia a datos de demostración para explorar el panel.")
            return
        archivo = subido.name
        try:
            tabla, hoja = _leer_archivo(subido)
        except Exception as exc:
            st.error(f"No se pudo leer el archivo: {exc}")
            return
    if tabla is None or tabla.empty:
        st.warning("El archivo no contiene filas.")
        return
    st.markdown("**1. Revisa los datos originales**")
    st.dataframe(tabla.head(12), hide_index=True, use_container_width=True)
    columnas = list(tabla.columns)
    if not columnas:
        st.error("No se encontraron columnas.")
        return
    st.markdown("**2. Confirma las equivalencias**")
    def opciones(campo, obligatorio=False):
        sugerida = sugerir_columna(columnas, campo)
        values = (["— Sin asignar —"] if not obligatorio else []) + columnas
        index = values.index(sugerida) if sugerida in values else (0 if not obligatorio else 0)
        valor = st.selectbox(campo.capitalize(), values, index=index, key=f"empresa_mapeo_{campo}_{hash(tuple(map(str, columnas)))}")
        return None if valor == "— Sin asignar —" else valor
    c1,c2,c3 = st.columns(3)
    with c1: fecha = opciones("fecha", True)
    with c2: monto = opciones("monto", True)
    with c3: tipo = opciones("tipo")
    c4,c5 = st.columns(2)
    with c4: categoria = opciones("categoria")
    with c5: descripcion = opciones("descripcion")
    formato = st.radio("Formato de monto", ["Chile", "Internacional"], horizontal=True, help="Chile: 1.234,56 · Internacional: 1,234.56")
    if not fecha or not monto:
        st.warning("Asigna una columna de fecha y una columna de monto para continuar.")
        return
    mapeo = {"fecha": fecha, "monto": monto, "tipo": tipo, "categoria": categoria, "descripcion": descripcion}
    try:
        normalizada = normalizar_movimientos(tabla, archivo, hoja, mapeo, formato)
    except (ValueError, KeyError) as exc:
        st.error(str(exc))
        return
    st.markdown("**3. Revisa la interpretación antes del cálculo**")
    st.dataframe(normalizada.head(20), hide_index=True, use_container_width=True)
    errores = normalizada["Problema"].fillna("").ne("")
    invalidas = normalizada["Fecha"].isna() | pd.to_numeric(normalizada["Monto"], errors="coerce").isna() | ~normalizada["Tipo"].isin(["Ingreso", "Gasto"])
    duplicadas = normalizada["Duplicado"]
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Filas revisadas", len(normalizada)); k2.metric("Con alertas", int(errores.sum())); k3.metric("Duplicadas", int(duplicadas.sum())); k4.metric("Incluidas", int((~invalidas & ~duplicadas).sum()))
    if errores.any():
        st.warning("Las filas con fecha, monto o tipo inválido y los duplicados no entran al resumen. Revisa el detalle y las filas originales antes de usar los resultados.")
        st.dataframe(normalizada.loc[errores, ["Archivo", "Hoja", "Fila original", "Fecha", "Monto", "Tipo", "Categoría", "Problema"]], hide_index=True, use_container_width=True)
    if st.checkbox("Confirmo las columnas, el formato y el tratamiento de las alertas mostradas", key="empresa_confirmar"):
        validas = filas_para_resumen(normalizada)
        if validas.empty:
            st.warning("No hay filas válidas para resumir.")
            return
        ingresos = validas.loc[validas["Tipo"] == "Ingreso", "Monto"].sum()
        gastos_abs = -validas.loc[validas["Tipo"] == "Gasto", "Monto"].sum()
        resultado = pd.concat([validas, normalizada.loc[invalidas | duplicadas]], ignore_index=True)
        st.markdown("**4. Resumen de actividad**")
        a,b,c,d = st.columns(4)
        a.metric("Ingresos", f"{ingresos:,.0f}"); b.metric("Gastos", f"{gastos_abs:,.0f}"); c.metric("Balance", f"{ingresos-gastos_abs:,.0f}"); d.metric("Movimientos válidos", len(validas))
        mensual = validas.assign(Mes=validas["Fecha"].dt.to_period("M").dt.to_timestamp()).groupby(["Mes", "Tipo"], as_index=False)["Monto"].sum()
        st.plotly_chart(px.bar(mensual, x="Mes", y="Monto", color="Tipo", barmode="group", title="Ingresos y gastos por mes", color_discrete_map={"Ingreso":"#38BFA1", "Gasto":"#527BA7"}), use_container_width=True, config={"scrollZoom":False,"displayModeBar":False})
        categ = validas.groupby(["Categoría", "Tipo"], as_index=False)["Monto"].sum()
        if categ["Categoría"].str.strip().ne("").any():
            st.plotly_chart(px.bar(categ, x="Categoría", y="Monto", color="Tipo", barmode="group", title="Movimientos por categoría", color_discrete_map={"Ingreso":"#38BFA1", "Gasto":"#527BA7"}), use_container_width=True, config={"scrollZoom":False,"displayModeBar":False})
        st.caption(f"Trazabilidad: archivo {archivo}; hoja {hoja}. Filas no agregadas: {len(normalizada)-len(validas)} (inválidas o duplicadas). Los montos se interpretan según el formato confirmado.")
        st.download_button("Descargar movimientos revisados (CSV)", resultado.to_csv(index=False).encode("utf-8-sig"), file_name="movimientos_revisados.csv", mime="text/csv")
    else:
        st.info("Confirma la interpretación para habilitar los indicadores y gráficos.")
