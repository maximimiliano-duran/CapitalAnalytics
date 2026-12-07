"""Reglas de interpretación transparentes."""
from .van import clasificar_van

def recomendar(valor_van, flujos, tir, tasa, moneda="CLP"):
    escala=sum(abs(float(x)) for x in flujos)
    estado=clasificar_van(valor_van,escala)
    decision="Aceptar" if estado=="Conveniente" else "Rechazar" if estado=="No conveniente" else "Indiferencia"
    razones=[f"Según el VAN de {moneda} {valor_van:,.2f}, el proyecto es {estado.lower()} a la tasa ingresada de {tasa*100:.4g} % por período."]
    if tir["tipo"]=="multiple": razones.append("Hay múltiples TIR; compararlas directamente con la tasa de descuento puede producir conclusiones contradictorias. Se prioriza el VAN para la decisión.")
    elif tir["tipo"]=="sin_tir": razones.append("No existe una TIR real económicamente admisible; la TIR no permite decidir este caso.")
    elif tir["tipo"]=="degenerado": razones.append("Flujo completamente nulo: no existe una decisión de inversión que inferir.")
    elif tir["tir"]: razones.append(f"La TIR única es {tir['tir'][0]*100:.4g} % por período; interprétela junto con el VAN y la periodicidad.")
    if not tir.get("convencional",False) and tir["tipo"] not in ("degenerado",): razones.append("El flujo es no convencional; cambios de signo pueden generar soluciones múltiples o ninguna solución admisible.")
    razones.append("La conclusión depende de los flujos, tasa, horizonte y periodicidad ingresados; variaciones en esos supuestos pueden cambiar el resultado.")
    return {"decision":decision,"estado_van":estado,"justificacion":razones}
