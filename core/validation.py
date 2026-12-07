"""Validaciones de entradas financieras."""
import numpy as np

def validar_entrada(nombre, inversion, flujos, tasa, periodicidad):
    errores=[]
    if not str(nombre).strip(): errores.append("Ingrese el nombre del proyecto.")
    try: inv=float(inversion)
    except (TypeError,ValueError): inv=np.nan
    if not np.isfinite(inv) or inv<=0: errores.append("La inversión inicial debe ser un número positivo.")
    try: f=np.asarray(flujos,dtype=float)
    except (TypeError,ValueError): f=np.array([np.nan])
    if f.ndim!=1 or not len(f) or not np.isfinite(f).all(): errores.append("Ingrese flujos numéricos válidos para todos los períodos.")
    try: r=float(tasa)
    except (TypeError,ValueError): r=np.nan
    if not np.isfinite(r) or r<=-100: errores.append("La tasa por período debe ser mayor que -100 %.")
    if periodicidad not in ("Anual","Mensual"): errores.append("La periodicidad debe ser mensual o anual.")
    return errores
