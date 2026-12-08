"""Evaluador inteligente de proyectos de inversión."""
import io
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from core.van import van,tabla_descuento,clasificar_van
from core.tir import analizar_tir
from core.validation import validar_entrada
from core.scenarios import construir_escenario,comparar_escenarios
from core.recommendations import recomendar
from core.metrics import calcular_metricas,simular_variaciones
from components.charts import grafico_van,grafico_flujos
from components.business_dashboard import render_business_dashboard

st.set_page_config(page_title="Nexvalor · Analítica",page_icon="📊",layout="wide")
st.markdown("""<style>
.block-container{padding-top:2rem;max-width:1400px}
.hero{padding:1.5rem 2rem;border-radius:18px;background:linear-gradient(120deg,#0B1928,#17344c 68%,#235c62);color:white;margin-bottom:1.2rem;border-left:5px solid #38BFA1}
.hero h1{color:white}.small{color:#64748b}
.brand-nav{display:flex;align-items:center;gap:.55rem;color:#0B1928;font-weight:700;font-size:1rem;line-height:1.5;min-height:2rem;padding:.2rem 0 .35rem;margin-bottom:.6rem;overflow:visible}
@media(max-width:768px){
 .block-container{padding:1rem .8rem 2rem}
 .hero{padding:1rem;border-radius:12px}
 .hero h1{font-size:1.55rem;line-height:1.2}
 div[data-testid="stTabs"] button{font-size:.78rem;padding-left:.45rem;padding-right:.45rem}
 div[data-testid="stDataFrame"],div[data-testid="stDataEditor"]{max-width:100%;overflow-x:auto}
}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="brand-nav">NEXVALOR <span style="color:#38BFA1">·</span> Inteligencia empresarial</div>', unsafe_allow_html=True)
area=st.radio("Área de trabajo",["Projects · Evaluación de inversiones","Analítica empresarial"],index=1,horizontal=True,key="area_trabajo")
if area=="Analítica empresarial":
    render_business_dashboard()
    st.stop()
EXAMPLE={"name":"Prueba académica obligatoria","investment":100000.0,"currency":"CLP","flows":[230000.0,-132000.0],"rate":15.0,"period":"Anual"}
EXAMPLES=json.loads((Path(__file__).parent/"data"/"examples.json").read_text(encoding="utf-8"))
def init():
    defaults={"project_name":"Nuevo proyecto","investment":100000.0,"currency":"CLP","rate":12.0,"period":"Anual","flows":[50000.0,60000.0,70000.0],"graph_limits":None}
    for k,v in defaults.items(): st.session_state.setdefault(k,v)
def load_example(example):
    for k,v in {"project_name":example["nombre"],"investment":example["inversion"],"currency":example["moneda"],"rate":example["tasa_porcentual"],"period":example["periodicidad"],"flows":example["flujos"]}.items(): st.session_state[k]=v
init()
st.markdown('<div class="hero"><h1>Projects · Evaluación de inversiones</h1><div>Ingeniería económica · VAN, TIR múltiple, escenarios y simulación</div></div>',unsafe_allow_html=True)
colintro,colbutton=st.columns([3,2]); colintro.write("Evalúa la conveniencia económica con cálculos transparentes. La recomendación depende de los supuestos que ingreses.")
selected_name=colbutton.selectbox("Ejemplos académicos",[x["nombre"] for x in EXAMPLES],label_visibility="collapsed")
selected_example=next(x for x in EXAMPLES if x["nombre"]==selected_name)
if colintro.button("Cargar ejemplo seleccionado",type="primary",use_container_width=True): load_example(selected_example); st.rerun()
with st.sidebar:
    st.header("Proyecto")
    st.text_input("Nombre",key="project_name")
    st.number_input("Inversión inicial (período 0)",min_value=0.01,step=10000.0,key="investment")
    st.selectbox("Moneda",["CLP","USD","EUR","UF","Otra"],key="currency")
    st.selectbox("Periodicidad",["Anual","Mensual"],key="period")
    st.number_input(f"Tasa de descuento (% por período {('anual' if st.session_state.period=='Anual' else 'mensual')})",min_value=-99.99,max_value=10000.0,step=0.5,key="rate")
    st.caption("Ingresa una tasa coherente con los períodos de los flujos. La tasa mensual no se convierte automáticamente a anual.")
    st.divider(); st.subheader("Flujos")
    n=st.number_input("Cantidad de períodos",min_value=1,max_value=100,value=len(st.session_state.flows),step=1)
    vals=list(st.session_state.flows[:int(n)])
    vals += [0.0]* (int(n)-len(vals))
    df=pd.DataFrame({"Período":range(1,int(n)+1),"Flujo de caja":vals})
    edited=st.data_editor(df,hide_index=True,num_rows="fixed",use_container_width=True, column_config={"Período":st.column_config.NumberColumn(disabled=True),"Flujo de caja":st.column_config.NumberColumn(format="%.2f")},key="flow_editor")
    st.session_state.flows=edited["Flujo de caja"].astype(float).tolist()
    uploaded=st.file_uploader("Importar flujos CSV (columna flujo)",type="csv")
    if uploaded:
        try:
            imported=pd.read_csv(uploaded); col="Flujo de caja" if "Flujo de caja" in imported else "flujo" if "flujo" in imported else imported.columns[-1]
            st.session_state.flows=pd.to_numeric(imported[col],errors="raise").tolist(); st.success(f"Se importaron {len(st.session_state.flows)} períodos."); st.rerun()
        except Exception as e: st.error(f"No se pudo importar el CSV: {e}")
    if st.button("Restablecer datos",use_container_width=True):
        for k,v in {"project_name":"Nuevo proyecto","investment":100000.0,"currency":"CLP","rate":12.0,"period":"Anual","flows":[50000.0,60000.0,70000.0]}.items(): st.session_state[k]=v
        st.rerun()

name=st.session_state.project_name; inv=float(st.session_state.investment); flows=list(map(float,st.session_state.flows)); rate=float(st.session_state.rate)/100; currency=st.session_state.currency
errors=validar_entrada(name,inv,flows,rate*100,st.session_state.period)
if errors:
    for e in errors: st.error(e)
    st.stop()
cf=[-inv]+flows; value=van(cf,rate); tir=analizar_tir(cf); rec=recomendar(value,cf,tir,rate,currency); discounted=tabla_descuento(cf,rate); extra=calcular_metricas(cf,rate)
main,evaluation,graph,scenarios,advice,theory=st.tabs(["Inicio","Evaluación económica","Análisis gráfico","Simulador de escenarios","Recomendación inteligente","Fundamentos teóricos"])
with main:
    st.subheader("Evalúa antes de invertir")
    st.write("Ingresa los flujos en la barra lateral o carga la prueba académica de dos TIR. La inversión se registra automáticamente como egreso del período cero.")
    a,b,c=st.columns(3); a.metric("Proyecto",name); b.metric("Horizonte",f"{len(flows)} períodos {st.session_state.period.lower()}es"); c.metric("Tasa de descuento",f"{rate*100:.2f}%")
    st.info("Acceso rápido: usa las pestañas Evaluación económica y Simulador de escenarios. La prueba obligatoria presenta dos TIR (10 % y 20 %).")
with evaluation:
    st.subheader("Resultados financieros")
    a,b,c,d=st.columns(4); a.metric("VAN",f"{currency} {value:,.2f}"); b.metric("Evaluación",clasificar_van(value,sum(abs(x) for x in cf))); c.metric("TIR detectadas",str(len(tir['tir']))); d.metric("Tipo de flujo","Convencional" if tir['convencional'] else "No convencional")
    if tir['tir']: st.write("**TIR:** " + " · ".join(f"{x*100:.6g}%" for x in tir['tir']))
    else: st.write(f"**TIR:** {tir['mensaje']}")
    st.markdown("**Procedimiento del VAN**")
    pieces=[f"({x:,.2f})/(1+{rate:.8g})^{t}" for t,x in enumerate(cf)]
    st.code("\n".join(["VAN = Σ FCₜ / (1+r)ᵗ", f"VAN = {' + '.join(pieces)}", f"VAN = {currency} {value:,.2f}"]),language="text")
    labels=st.columns(4)
    labels[0].metric("TIRM", "No disponible" if extra["tirm"] is None else f"{extra['tirm']*100:.2f}%")
    labels[1].metric("Razón B/C", "No disponible" if extra["beneficio_costo"] is None else f"{extra['beneficio_costo']:.3f}")
    labels[2].metric("Recuperación simple", "No recupera" if extra["recuperacion_simple"] is None else f"{extra['recuperacion_simple']:.2f} períodos")
    labels[3].metric("Recuperación descontada", "No recupera" if extra["recuperacion_descontada"] is None else f"{extra['recuperacion_descontada']:.2f} períodos")
    st.caption("La TIRM usa la tasa ingresada para financiar egresos y reinvertir ingresos. Los períodos de recuperación se interpolan y sólo se informan si el saldo recuperado se mantiene hasta el final.")
    if extra["recupera_y_recae"]: st.warning("El flujo cruza temporalmente el punto de recuperación y luego vuelve a saldo negativo; por eso no se informa una recuperación final.")
    st.markdown("**Flujos descontados y acumulados**"); st.dataframe(pd.DataFrame(discounted).style.format({"Flujo":"{:,.2f}","Factor":"{:.6f}","Valor presente":"{:,.2f}","VP acumulado":"{:,.2f}","Flujo acumulado":"{:,.2f}"}),hide_index=True,use_container_width=True)
    with st.expander("Detalle de TIR y método"):
        st.write(tir["mensaje"]); st.write(f"Cambios de signo: {tir['cambios_signo']}. Las tasas reportadas se verifican sustituyéndolas en el VAN.")
        st.caption("Se resuelve el polinomio en x=1/(1+r), se filtran raíces reales con x>0, y se inspeccionan raíces de la derivada para recuperar raíces repetidas sin cambio de signo. La precisión depende del condicionamiento y magnitud de los coeficientes; las raíces casi coincidentes pueden ser difíciles de distinguir.")
    csv=pd.DataFrame(discounted).to_csv(index=False).encode("utf-8-sig"); st.download_button("Descargar resultados CSV",csv,file_name="evaluacion.csv",mime="text/csv")
    report=f"INFORME ECONÓMICO\nProyecto: {name}\nVAN: {currency} {value:,.2f}\nTIR: {', '.join(f'{x*100:.6g}%' for x in tir['tir']) or 'No detectada'}\nRecomendación: {rec['decision']}\n\n"+"\n".join(rec['justificacion'])
    try:
        from reportlab.pdfgen import canvas
        buf=io.BytesIO(); pdf=canvas.Canvas(buf); pdf.setTitle(f"Informe - {name}"); y=800
        for line in report.splitlines():
            if y<60: pdf.showPage(); y=800
            pdf.drawString(50,y,line[:110]); y-=22
        pdf.save(); st.download_button("Descargar informe PDF",buf.getvalue(),file_name="informe_economico.pdf",mime="application/pdf")
    except ImportError: st.caption("PDF requiere reportlab instalado; las demás funciones están disponibles.")
with graph:
    st.subheader("VAN según la tasa de descuento")
    default_limits=st.session_state.graph_limits or ((max(-99,min([x*100 for x in tir['tir']])-15) if tir['tir'] else -50),(max([x*100 for x in tir['tir']])+15 if tir['tir'] else 100))
    x1,x2=st.columns(2); low=x1.number_input("Tasa mínima (%)",value=float(default_limits[0]),step=5.0,key="glo"); high=x2.number_input("Tasa máxima (%)",value=float(default_limits[1]),step=5.0,key="ghi")
    if low<=-100 or high<=low: st.warning("El rango requiere mínimo mayor que -100 % y máximo superior al mínimo.")
    else:
        st.plotly_chart(grafico_van(cf,tir,rate,(low,high)),use_container_width=True,config={"scrollZoom":False,"displayModeBar":False})
        if len(tir['tir'])==2 and name==EXAMPLE['name']:
            st.info("Prueba obligatoria: bajo 10 % el VAN es negativo; entre 10 % y 20 % es positivo; sobre 20 % es negativo. En ambas TIR el VAN es aproximadamente cero.")
        st.plotly_chart(grafico_flujos(cf),use_container_width=True,config={"scrollZoom":False,"displayModeBar":False})
        st.download_button("Descargar gráfico VAN (HTML)",grafico_van(cf,tir,rate,(low,high)).to_html(include_plotlyjs="cdn").encode(),file_name="grafico_van.html",mime="text/html")
with scenarios:
    st.subheader("Análisis de escenarios")
    st.write("Los datos base permanecen disponibles mientras modificas el escenario.")
    scenario=st.selectbox("Escenario a editar",["Base","Optimista","Pesimista","Personalizado"],index=3)
    if scenario=="Base": params=(0,0,0,0)
    elif scenario=="Optimista": params=(10,-10,0,-1)
    elif scenario=="Pesimista": params=(-10,10,10,1)
    else:
        q1,q2=st.columns(2); di=q1.number_input("Variación ingresos (%)",value=0.0,step=1.0); de=q2.number_input("Variación egresos (%)",value=0.0,step=1.0); q3,q4=st.columns(2); dinv=q3.number_input("Variación inversión (%)",value=0.0,step=1.0); dr=q4.number_input("Variación tasa (puntos porcentuales)",value=0.0,step=0.5); params=(di,de,dinv,dr)
        custom_df=st.data_editor(pd.DataFrame({"Período":range(1,len(flows)+1),"Flujo personalizado":flows}),hide_index=True,num_rows="fixed",key="scenario_flows",use_container_width=True)
    try:
        if scenario=="Personalizado": result=construir_escenario(inv,flows,rate,*params,flujos_personalizados=custom_df["Flujo personalizado"].tolist())
        else: result=construir_escenario(inv,flows,rate,*params)
        st.metric(f"VAN {scenario}",f"{currency} {result['van']:,.2f}")
        rows=[]
        specs={"Base":(0,0,0,0),"Optimista":(10,-10,0,-1),"Pesimista":(-10,10,10,1)}
        allres={k:construir_escenario(inv,flows,rate,*v) for k,v in specs.items()}; allres[scenario]=result
        for label,res in allres.items(): rows.append({"Escenario":label,"VAN":res['van'],"TIR (%)":", ".join(f"{x*100:.4g}" for x in res['tir']['tir']) or "Sin TIR admisible"})
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        st.bar_chart(pd.DataFrame(rows).set_index("Escenario")[["VAN"]])
        st.caption("Optimista supone +10 % en flujos positivos, egresos 10 % menos y tasa 1 punto menor. Pesimista supone −10 % ingresos, egresos 10 % mayores, inversión +10 % y tasa 1 punto mayor. Ajusta el escenario personalizado según tus supuestos.")
    except ValueError as e: st.error(str(e))
    st.divider()
    st.subheader("Simulador de cambios")
    st.write("Prueba variaciones en inversión, flujos futuros y tasa sin modificar el proyecto base.")
    s1,s2,s3=st.columns(3)
    delta_inv=s1.slider("Variación de inversión (%)",-50,100,0,5,key="sim_inv")
    delta_flows=s2.slider("Variación de flujos futuros (%)",-100,100,0,5,key="sim_flows")
    delta_rate=s3.slider("Variación de tasa (puntos porcentuales)",-20,20,0,1,key="sim_rate")
    simulated_rate=rate+delta_rate/100
    if simulated_rate<=-1:
        st.warning("La tasa simulada debe ser mayor que −100 %.")
    else:
        try:
            simulated_flows=simular_variaciones(cf,delta_inv,delta_flows)
            simulated_npv=van(simulated_flows,simulated_rate)
            simulated_irr=analizar_tir(simulated_flows)
            s4,s5,s6=st.columns(3)
            s4.metric("VAN simulado",f"{currency} {simulated_npv:,.2f}",delta=f"{simulated_npv-value:,.2f} vs. base")
            s5.metric("Tasa simulada",f"{simulated_rate*100:.2f}%")
            s6.metric("TIR detectadas",", ".join(f"{root*100:.3g}%" for root in simulated_irr["tir"]) or "Sin TIR admisible")
            st.caption("Las variaciones se aplican a una copia del flujo. La recomendación del proyecto base no cambia.")
        except (ValueError,OverflowError) as e:
            st.error(f"No se pudo calcular la simulación: {e}")
with advice:
    st.subheader(f"Decisión: {rec['decision']}")
    for reason in rec['justificacion']: st.markdown(f"- {reason}")
    if tir['tipo']=="multiple":
        st.warning("La prueba académica muestra la ambigüedad: a 15 % el VAN es positivo (aprox. CLP 189,04), pero la regla TIR comparada por separado con 10 % y 20 % produce señales opuestas. El VAN a la tasa exigida es la referencia decisoria bajo los supuestos indicados.")
    st.caption("Esto es una evaluación académica de los datos ingresados, no reemplaza la revisión de riesgos, liquidez, impuestos o financiamiento del proyecto.")
with theory:
    st.subheader("Fundamentos teóricos")
    st.markdown("""### Valor Actual Neto (VAN)
\[ VAN = -I_0 + \sum_{t=1}^{n} \frac{FC_t}{(1+r)^t} \]
Descuenta los flujos futuros a una tasa coherente con su periodicidad. VAN > 0 crea valor según la tasa requerida; VAN < 0 no la alcanza; VAN cercano a cero indica indiferencia dentro de la tolerancia numérica documentada (1e-8 de la escala de flujos).

### Tasa Interna de Retorno (TIR)
Es cada tasa r que satisface VAN(r)=0. Para un flujo convencional (un cambio de signo) puede existir una TIR interpretable. Con flujos no convencionales, pueden existir varias raíces reales mayores que −100 %, raíces negativas o ninguna.

### Criterio económico
El VAN mide valor monetario creado a la tasa requerida. Una TIR única puede facilitar la comparación porcentual, pero supone reinversión y estructura de flujos particulares. Ante TIR múltiples o ausencia de TIR, se prioriza el VAN. Comparar dos TIR con la tasa puede ser contradictorio.

### Periodicidad
La tasa y los períodos deben compartir unidad. Una tasa anual se aplica a flujos anuales; para flujos mensuales se ingresa tasa mensual equivalente. No se realiza conversión automática.""")
