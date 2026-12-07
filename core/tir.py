"""Detección numérica de todas las TIR mayores que -100 %."""
import numpy as np
from scipy.optimize import brentq
from .van import van

def analizar_tir(flujos, residual_tol=1e-7, raiz_tol=1e-7):
    c=np.asarray(flujos,dtype=float)
    if c.ndim!=1 or not len(c) or not np.isfinite(c).all(): raise ValueError("Flujos inválidos.")
    if np.all(np.abs(c)<=1e-14): return {"tir":[],"tipo":"degenerado","convencional":False,"cambios_signo":0,"mensaje":"Todos los flujos son cero; cualquier tasa satisface VAN = 0."}
    # VAN(r)=P(x), x=1/(1+r). Sólo x>0 corresponde a r>-100 %.
    coef=np.trim_zeros(c,trim='b')
    if len(coef)<=1: return {"tir":[],"tipo":"sin_tir","convencional":False,"cambios_signo":0,"mensaje":"El flujo no genera una raíz finita admisible."}
    roots=np.polynomial.polynomial.polyroots(coef)
    candidates=[]
    for z in roots:
        if abs(z.imag)<=1e-6*max(1,abs(z.real)) and z.real>0: candidates.append(float(z.real))
    # Raíces múltiples pueden aparecer como pares complejos diminutos: buscar ceros en raíces de P'.
    deriv=np.polynomial.polynomial.polyder(coef)
    for z in np.polynomial.polynomial.polyroots(deriv) if len(deriv)>1 else []:
        if abs(z.imag)<=1e-6*max(1,abs(z.real)) and z.real>0:
            x=float(z.real); scale=max(1.0,float(np.sum(np.abs(coef)*x**np.arange(len(coef)))))
            if abs(np.polynomial.polynomial.polyval(x,coef))<=residual_tol*scale: candidates.append(x)
    rates=[]
    for x in candidates:
        r=1/x-1
        if r<=-1 or not np.isfinite(r): continue
        if abs(van(c,r))<=residual_tol*max(1,float(np.sum(np.abs(c)/(1+r)**np.arange(len(c))))): rates.append(float(r))
    rates.sort(); unique=[]
    for r in rates:
        if not unique or abs(r-unique[-1])>raiz_tol*max(1,abs(r)): unique.append(r)
    changes=int(np.count_nonzero(np.sign(c[1:])!=np.sign(c[:-1])))
    conventional=changes==1 and c[0]<0 and np.all(c[1:]>=0) or changes==1 and c[0]>0 and np.all(c[1:]<=0)
    kind="multiple" if len(unique)>1 else "unica" if len(unique)==1 else "sin_tir"
    msg={"multiple":"Se detectaron múltiples TIR; la regla aislada de TIR no define una decisión inequívoca.","unica":"Se detectó una TIR real admisible.","sin_tir":"No se detectaron TIR reales admisibles."}[kind]
    return {"tir":unique,"tipo":kind,"convencional":bool(conventional),"cambios_signo":changes,"mensaje":msg}
