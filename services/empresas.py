"""Normalización auditable de archivos empresariales para el MVP local."""
import math
import re
import unicodedata

import pandas as pd


def _clave(texto):
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", texto.casefold())


ALIASES = {
    "fecha": ("fecha", "date", "dia", "periodo", "fechaoperacion"),
    "monto": ("monto", "importe", "total", "amount", "valor", "ventatotal", "montoneto"),
    "tipo": ("tipo", "movimiento", "tipomovimiento", "transaccion", "tipotransaccion"),
    "categoria": ("categoria", "cuenta", "rubro", "linea", "familia"),
    "descripcion": ("descripcion", "detalle", "producto", "cliente", "glosa", "concepto"),
}

INGRESOS = {"ingreso", "ingresos", "venta", "ventas", "abono", "income", "sale", "revenue"}
EGRESOS = {"gasto", "gastos", "egreso", "egresos", "compra", "compras", "cargo", "expense", "cost"}


def sugerir_columna(columnas, campo):
    """Sugiere una equivalencia exacta normalizada; la persona la confirma."""
    lookup = {_clave(nombre): nombre for nombre in columnas}
    for alias in ALIASES[campo]:
        if alias in lookup:
            return lookup[alias]
    return None


def _parsear_monto(valor, formato):
    if pd.isna(valor):
        return math.nan
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return float(valor) if math.isfinite(float(valor)) else math.nan
    texto = str(valor).strip().replace("\u00a0", "").replace(" ", "")
    texto = re.sub(r"(?i)CLP|USD|EUR|UF|\$", "", texto)
    negativo = texto.startswith("(") and texto.endswith(")")
    texto = texto.strip("()")
    if formato == "Chile":
        texto = texto.replace(".", "").replace(",", ".")
    else:
        texto = texto.replace(",", "")
    try:
        resultado = float(texto)
        if negativo:
            resultado = -abs(resultado)
        return resultado if math.isfinite(resultado) else math.nan
    except ValueError:
        return math.nan


def normalizar_movimientos(tabla, archivo, hoja, mapeo, formato="Chile"):
    """Devuelve filas normalizadas con trazabilidad y problemas explícitos.

    No corrige filas ni elimina duplicados. Las columnas originales y el número
    de fila se conservan para que la revisión y conciliación sean posibles.
    """
    if not isinstance(tabla, pd.DataFrame) or tabla.empty:
        raise ValueError("El archivo no contiene filas para analizar.")
    if not mapeo.get("fecha") or not mapeo.get("monto"):
        raise ValueError("Confirma una columna de fecha y una de monto.")
    for campo in ("fecha", "monto"):
        if mapeo[campo] not in tabla.columns:
            raise ValueError(f"La columna asignada a {campo} ya no está disponible.")

    filas = []
    for index, fila in tabla.iterrows():
        fecha_cruda = fila[mapeo["fecha"]]
        monto_crudo = fila[mapeo["monto"]]
        fecha = pd.to_datetime(fecha_cruda, errors="coerce", dayfirst=True)
        monto = _parsear_monto(monto_crudo, formato)
        problemas = []
        if pd.isna(fecha):
            problemas.append("fecha vacía o no reconocida")
        if not math.isfinite(monto):
            problemas.append("monto vacío o no numérico")

        tipo_crudo = fila[mapeo["tipo"]] if mapeo.get("tipo") in tabla.columns else None
        tipo_clave = _clave(tipo_crudo) if tipo_crudo is not None and not pd.isna(tipo_crudo) else ""
        if tipo_clave:
            if tipo_clave in INGRESOS:
                tipo = "Ingreso"
                monto = abs(monto) if math.isfinite(monto) else monto
            elif tipo_clave in EGRESOS:
                tipo = "Gasto"
                monto = -abs(monto) if math.isfinite(monto) else monto
            else:
                tipo = "No reconocido"
                problemas.append(f"tipo de movimiento no reconocido: {tipo_crudo}")
        elif math.isfinite(monto) and monto > 0:
            tipo = "Ingreso"
        elif math.isfinite(monto) and monto < 0:
            tipo = "Gasto"
        else:
            tipo = "Sin clasificar"
            if math.isfinite(monto):
                problemas.append("el monto cero no indica ingreso ni gasto")

        categoria_cruda = fila[mapeo["categoria"]] if mapeo.get("categoria") in tabla.columns else None
        categoria = "" if categoria_cruda is None or pd.isna(categoria_cruda) else str(categoria_cruda).strip()
        if not categoria:
            problemas.append("categoría vacía")
        descripcion_cruda = fila[mapeo["descripcion"]] if mapeo.get("descripcion") in tabla.columns else None
        descripcion = "" if descripcion_cruda is None or pd.isna(descripcion_cruda) else str(descripcion_cruda).strip()

        filas.append({
            "Fecha": fecha,
            "Monto": monto,
            "Tipo": tipo,
            "Categoría": categoria,
            "Descripción": descripcion,
            "Archivo": str(archivo),
            "Hoja": str(hoja),
            "Fila original": int(index) + 2 if isinstance(index, int) else str(index),
            "Problema": "; ".join(problemas),
        })

    salida = pd.DataFrame(filas)
    columnas_clave = ["Fecha", "Monto", "Tipo", "Categoría", "Descripción"]
    salida["Duplicado"] = salida.duplicated(subset=columnas_clave, keep="first")
    salida.loc[salida["Duplicado"], "Problema"] = salida.loc[salida["Duplicado"], "Problema"].map(
        lambda actual: "; ".join(filter(None, [actual, "registro duplicado"]))
    )
    salida["Fecha"] = pd.to_datetime(salida["Fecha"], errors="coerce")
    return salida


def filas_para_resumen(normalizada):
    """Filas completas y no duplicadas; conserva el detalle de excepciones aparte."""
    monto_valido = pd.to_numeric(normalizada["Monto"], errors="coerce").notna()
    fecha_valida = pd.to_datetime(normalizada["Fecha"], errors="coerce").notna()
    tipo_valido = normalizada["Tipo"].isin(["Ingreso", "Gasto"])
    return normalizada.loc[monto_valido & fecha_valida & tipo_valido & ~normalizada["Duplicado"]].copy()
