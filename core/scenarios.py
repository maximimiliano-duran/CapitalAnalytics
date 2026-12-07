"""Transformaciones reproducibles de escenarios."""
from .van import van
from .tir import analizar_tir

def construir_escenario(inversion, flujos, tasa, variacion_ingresos=0, variacion_egresos=0, variacion_inversion=0, variacion_tasa=0, flujos_personalizados=None):
    base=list(map(float,flujos)); result=[]
    for x in base:
        result.append(x*(1+variacion_ingresos/100) if x>0 else x*(1+variacion_egresos/100) if x<0 else 0.0)
    if flujos_personalizados is not None: result=list(map(float,flujos_personalizados))
    inv=float(inversion)*(1+variacion_inversion/100); rate=float(tasa)+variacion_tasa/100
    if inv<=0 or rate<=-1: raise ValueError("La inversión debe ser positiva y la tasa mayor que -100 %.")
    full=[-inv]+result
    return {"inversion":inv,"flujos":result,"tasa":rate,"van":van(full,rate),"tir":analizar_tir(full)}

def comparar_escenarios(inversion,flujos,tasa,personalizado=None):
    specs={"Base":(0,0,0,0),"Optimista":(10,-10,0,-1),"Pesimista":(-10,10,10,1)}
    out={n:construir_escenario(inversion,flujos,tasa,*v) for n,v in specs.items()}
    if personalizado: out["Personalizado"]=construir_escenario(inversion,flujos,tasa,**personalizado)
    return out
