import pytest

from core.metrics import calcular_metricas, simular_variaciones


def test_metricas_con_recuperacion_total():
    result = calcular_metricas([-100, 60, 60], 0.1)
    assert result["tirm"] == pytest.approx((1.26 ** 0.5) - 1)
    assert result["beneficio_costo"] == pytest.approx(60 / 1.1 / 100 + 60 / 1.1**2 / 100)
    assert result["recuperacion_simple"] == pytest.approx(1 + 40 / 60)
    assert result["recuperacion_descontada"] is not None


def test_recuperacion_temporal_que_vuelve_a_negativo_se_descarta():
    result = calcular_metricas([-100, 150, -80], 0.0)
    assert result["recuperacion_simple"] is None
    assert result["recupera_y_recae"]


def test_metricas_sin_ingresos_o_egresos_no_inventa_ratios():
    result = calcular_metricas([-100, -20], 0.1)
    assert result["tirm"] is None
    assert result["beneficio_costo"] == 0
    assert result["recuperacion_simple"] is None


def test_simulacion_varia_inversion_y_todos_los_flujos_futuros():
    assert simular_variaciones([-100, 50, -20], 10, -20) == pytest.approx([-110, 40, -16])


def test_simulacion_rechaza_entradas_no_finitas():
    with pytest.raises(ValueError):
        simular_variaciones([-100, float("inf")])
