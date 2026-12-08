"""Indicadores complementarios del flujo de caja, sin dependencias de la UI."""
import math


def _valor_presente(flujo, tasa, periodo):
    return flujo / (1.0 + tasa) ** periodo


def _recuperacion(flujos):
    """Primer cruce a saldo no negativo que se mantiene hasta el horizonte."""
    acumulado = float(flujos[0])
    recuperacion = None
    recayo = False
    for periodo, flujo in enumerate(flujos[1:], start=1):
        previo = acumulado
        acumulado += flujo
        if recuperacion is None and previo < 0 <= acumulado and flujo > 0:
            recuperacion = (periodo - 1) + (-previo / flujo)
        elif recuperacion is not None and acumulado < -1e-9:
            recuperacion = None
            recayo = True
    if acumulado < -1e-9:
        return None, recayo
    return recuperacion, recayo


def calcular_metricas(flujos, tasa):
    """Calcula TIRM, razón B/C y recuperaciones simple y descontada.

    Para la TIRM se usa la tasa ingresada tanto para financiar egresos como para
    reinvertir ingresos. La recuperación reportada es la recuperación final;
    se descarta un cruce temporal si el saldo vuelve a ser negativo.
    """
    cfs = [float(x) for x in flujos]
    rate = float(tasa)
    if not cfs or not all(math.isfinite(x) for x in cfs):
        raise ValueError("Ingrese flujos finitos para calcular los indicadores.")
    if not math.isfinite(rate) or rate <= -1:
        raise ValueError("La tasa debe ser finita y mayor que -100 %.")

    periods = len(cfs) - 1
    pv_positive = sum(_valor_presente(cf, rate, t) for t, cf in enumerate(cfs) if cf > 0)
    pv_negative = sum(-_valor_presente(cf, rate, t) for t, cf in enumerate(cfs) if cf < 0)
    fv_positive = sum(cf * (1.0 + rate) ** (periods - t)
                      for t, cf in enumerate(cfs) if cf > 0)

    benefit_cost = pv_positive / pv_negative if pv_negative > 0 else None
    mirr = None
    if periods > 0 and pv_negative > 0 and fv_positive > 0:
        mirr = (fv_positive / pv_negative) ** (1.0 / periods) - 1.0

    discounted = [_valor_presente(cf, rate, t) for t, cf in enumerate(cfs)]
    simple_payback, simple_reverted = _recuperacion(cfs)
    discounted_payback, discounted_reverted = _recuperacion(discounted)
    return {
        "tirm": mirr,
        "beneficio_costo": benefit_cost,
        "recuperacion_simple": simple_payback,
        "recuperacion_descontada": discounted_payback,
        "recupera_y_recae": simple_reverted or discounted_reverted,
    }


def simular_variaciones(flujos, variacion_inversion_pct=0.0, variacion_flujos_pct=0.0):
    """Aplica variaciones porcentuales a CF0 y a los flujos futuros."""
    cfs = [float(x) for x in flujos]
    inv_delta = float(variacion_inversion_pct)
    flows_delta = float(variacion_flujos_pct)
    if not cfs or not all(math.isfinite(x) for x in cfs + [inv_delta, flows_delta]):
        raise ValueError("Los flujos y variaciones deben ser valores finitos.")
    simulated = [cfs[0] * (1.0 + inv_delta / 100.0)]
    simulated.extend(cf * (1.0 + flows_delta / 100.0) for cf in cfs[1:])
    return simulated
