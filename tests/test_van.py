from core.van import van,clasificar_van

def test_van_positivo(): assert van([-100,120],.1)>0
def test_van_negativo(): assert van([-100,90],.1)<0
def test_van_cero(): assert abs(van([-100,110],.1))<1e-9 and clasificar_van(0)=="Indiferente económica"
def test_prueba_obligatoria_van(): assert abs(van([-100000,230000,-132000],.15)-189.035916824)<1e-6
