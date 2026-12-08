import pandas as pd

from services.empresas import filas_para_resumen, normalizar_movimientos, sugerir_columna


def test_sugerencias_normalizan_acentos_y_espacios():
    assert sugerir_columna(["Día de operación", "Importe total"], "fecha") is None
    assert sugerir_columna(["Fecha", "Monto total"], "fecha") == "Fecha"
    assert sugerir_columna(["Importe", "Categoría"], "monto") == "Importe"


def test_normaliza_formato_chileno_y_preserva_trazabilidad():
    original = pd.DataFrame({"Fecha": ["05-11-2026"], "Monto": ["1.234,50"], "Tipo": ["Gasto"], "Categoría": ["Viajes"]})
    salida = normalizar_movimientos(original, "ventas.csv", "CSV", {"fecha":"Fecha", "monto":"Monto", "tipo":"Tipo", "categoria":"Categoría"})
    assert salida.loc[0, "Monto"] == -1234.5
    assert salida.loc[0, "Tipo"] == "Gasto"
    assert salida.loc[0, "Archivo"] == "ventas.csv"
    assert salida.loc[0, "Fila original"] == 2


def test_invalidas_y_duplicadas_se_marcan_y_no_se_resumen():
    original = pd.DataFrame({"Fecha": ["01-01-2026", "01-01-2026", "no es fecha"], "Monto": ["100", "100", "x"], "Tipo": ["Venta", "Venta", "Venta"]})
    salida = normalizar_movimientos(original, "demo.csv", "CSV", {"fecha":"Fecha", "monto":"Monto", "tipo":"Tipo"})
    validas = filas_para_resumen(salida)
    assert salida["Duplicado"].tolist() == [False, True, False]
    assert len(validas) == 1
    assert salida.loc[1, "Problema"]
    assert salida.loc[2, "Fecha"] is pd.NaT or pd.isna(salida.loc[2, "Fecha"])


def test_tipo_gasto_define_signo_y_tipo_no_reconocido_se_alerta():
    original = pd.DataFrame({"Fecha": ["01-02-2026", "02-02-2026"], "Monto": ["250", "50"], "Tipo": ["Gasto", "Ajuste"]})
    salida = normalizar_movimientos(original, "demo.csv", "CSV", {"fecha":"Fecha", "monto":"Monto", "tipo":"Tipo"})
    assert salida.loc[0, "Monto"] == -250
    assert salida.loc[1, "Tipo"] == "No reconocido"
    assert "no reconocido" in salida.loc[1, "Problema"]
