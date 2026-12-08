"""Cálculo del VAN y tabla de descuento."""
import numpy as np
ZERO_TOL = 1e-8

def van(flujos, tasa):
    flujos = np.asarray(flujos, dtype=float)
    if not np.isfinite(flujos).all() or not np.isfinite(tasa) or tasa <= -1:
        raise ValueError("Los flujos deben ser finitos y la tasa mayor que -100 %.")
    return float(sum(cf / (1 + tasa) ** t for t, cf in enumerate(flujos)))

def tabla_descuento(flujos, tasa):
    filas=[]; acumulado=0.0; flujo_acumulado=0.0
    for t, cf in enumerate(flujos):
        vp=float(cf/(1+tasa)**t); acumulado+=vp
        flujo_acumulado+=float(cf)
        filas.append({"Periodo":t,"Flujo":float(cf),"Factor":float(1/(1+tasa)**t),"Valor presente":vp,"VP acumulado":acumulado,"Flujo acumulado":flujo_acumulado})
    return filas

def clasificar_van(valor, escala=1.0, tol=ZERO_TOL):
    limite=tol*max(1.0,abs(escala))
    return "Indiferente económica" if abs(valor)<=limite else ("Conveniente" if valor>0 else "No conveniente")
