from core.tir import analizar_tir
from core.van import van

def test_tir_convencional():
 r=analizar_tir([-100,110]); assert len(r['tir'])==1 and abs(r['tir'][0]-.1)<1e-8
def test_dos_tir():
 r=analizar_tir([-100,230,-132]); assert len(r['tir'])==2 and all(abs(a-b)<1e-7 for a,b in zip(r['tir'],[.1,.2]))
def test_sin_tir_admisible(): assert analizar_tir([100,10])['tipo']=='sin_tir'
def test_tir_negativa():
 r=analizar_tir([-100,90]); assert abs(r['tir'][0]+.1)<1e-8
def test_ceros_degenerado(): assert analizar_tir([0,0])['tipo']=='degenerado'
def test_raiz_repetida_sin_cambio_signo():
 # -100 + 200x - 100x^2 = -100(x-1)^2; r=0 is raíz doble
 r=analizar_tir([-100,200,-100]); assert len(r['tir'])==1 and abs(r['tir'][0])<1e-7
def test_verificar_van_en_raices():
 flows=[-100,230,-132]
 for root in analizar_tir(flows)['tir']: assert abs(van(flows,root))<1e-6
