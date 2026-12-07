from core.validation import validar_entrada

def test_inversion_invalida(): assert validar_entrada('x',0,[1],.1,'Anual')
def test_tasa_menor_igual_menos_cien(): assert validar_entrada('x',1,[1],-100,'Mensual')
def test_campos_invalidos(): assert validar_entrada('',1,[float('nan')],.1,'Semanal')
def test_consistencia_periodicidad(): assert validar_entrada('x',1,[1],.1,'Mensual')==[]
