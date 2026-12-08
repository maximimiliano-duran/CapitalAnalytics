from core.van import van,clasificar_van,tabla_descuento

def test_van_positivo(): assert van([-100,120],.1)>0
def test_van_negativo(): assert van([-100,90],.1)<0
def test_van_cero(): assert abs(van([-100,110],.1))<1e-9 and clasificar_van(0)=="Indiferente económica"
def test_prueba_obligatoria_van(): assert abs(van([-100000,230000,-132000],.15)-189.035916824)<1e-6
def test_tabla_incluye_acumulado_nominal_y_descontado():
 rows=tabla_descuento([-100,60,60],.1)
 assert [r["Flujo acumulado"] for r in rows]==[-100,-40,20]
 assert abs(rows[-1]["VP acumulado"]-van([-100,60,60],.1))<1e-12
