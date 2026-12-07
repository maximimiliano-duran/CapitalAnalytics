from core.tir import analizar_tir
from core.recommendations import recomendar

def test_discrepancia_multiples_tir():
 flows=[-100000,230000,-132000]; tir=analizar_tir(flows); result=recomendar(189.0359,flows,tir,.15)
 assert result['decision']=='Aceptar' and any('múltiples TIR' in x for x in result['justificacion'])
def test_recomendacion_rechazar():
 f=[-100,50]; assert recomendar(-54.55,f,analizar_tir(f),.1)['decision']=='Rechazar'
