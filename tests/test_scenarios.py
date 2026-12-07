from core.scenarios import construir_escenario

def test_optimista_mejora_van():
 base=construir_escenario(100,[70,70],.1); opt=construir_escenario(100,[70,70],.1,10,-10,0,-1)
 assert opt['van']>base['van']
def test_pesimista_reduce_van():
 base=construir_escenario(100,[70,70],.1); pes=construir_escenario(100,[70,70],.1,-10,10,10,1)
 assert pes['van']<base['van']
def test_personalizacion_y_restauracion_base():
 base=[40,70]; changed=construir_escenario(100,base,.1,flujos_personalizados=[1,2]); restored=construir_escenario(100,base,.1)
 assert changed['flujos']==[1,2] and restored['flujos']==base
