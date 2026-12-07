"""Gráficos interactivos."""
import numpy as np
import plotly.graph_objects as go
from core.van import van

def grafico_van(flujos,tir,tasa,limites=None):
    roots=tir.get("tir",[])
    if limites: lo,hi=limites
    elif roots: lo=max(-99.9,min(r*100 for r in roots)-20); hi=max(r*100 for r in roots)+20
    else: lo=-50; hi=100
    if lo<=-100: lo=-99.9
    if hi<=lo: hi=lo+1
    xs=np.linspace(lo,hi,700); ys=[]
    for x in xs:
        try: ys.append(van(flujos,x/100))
        except (OverflowError,ZeroDivisionError): ys.append(np.nan)
    fig=go.Figure(); fig.add_hrect(y0=0,y1=max(ys),fillcolor="rgba(16,185,129,.08)",line_width=0); fig.add_hrect(y0=min(ys),y1=0,fillcolor="rgba(239,68,68,.06)",line_width=0)
    fig.add_trace(go.Scatter(x=xs,y=ys,mode="lines",name="VAN",line={"color":"#2563eb","width":3},hovertemplate="Tasa: %{x:.3f}%<br>VAN: %{y:,.2f}<extra></extra>"))
    fig.add_hline(y=0,line_dash="dash",line_color="#64748b")
    if roots: fig.add_trace(go.Scatter(x=[x*100 for x in roots],y=[0]*len(roots),mode="markers+text",text=[f"TIR {x*100:.4g}%" for x in roots],textposition="top center",name="TIR",marker={"size":11,"color":"#f59e0b"}))
    fig.add_trace(go.Scatter(x=[tasa*100],y=[van(flujos,tasa)],mode="markers",name="Tasa ingresada",marker={"size":12,"color":"#7c3aed"}))
    fig.update_layout(template="plotly_white",height=430,xaxis_title="Tasa de descuento por período (%)",yaxis_title="VAN",legend_orientation="h",margin={"l":20,"r":20,"t":25,"b":20})
    return fig

def grafico_flujos(flujos):
    fig=go.Figure(go.Bar(x=list(range(len(flujos))),y=flujos,marker_color=["#ef4444" if x<0 else "#10b981" for x in flujos],hovertemplate="Período %{x}<br>Flujo %{y:,.2f}<extra></extra>"))
    fig.update_layout(template="plotly_white",height=300,xaxis_title="Período",yaxis_title="Flujo de caja")
    return fig
