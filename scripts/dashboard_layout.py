"""Responsive presentation of existing Hive aggregates. No data collection or Hive execution."""
from html import escape
from math import ceil, cos, sin, pi
from pathlib import Path
import base64
import pandas as pd
from scripts.dashboard_model import THEMES, COLORS, SCOPE, SCOPE_COLORS, SERIES, temporal_view


def e(value):
    return escape(str(value), quote=True)


def num(value, decimals=0):
    return f'{value:,.{decimals}f}'.replace(',', '_').replace('.', ',').replace('_', '.')


def art(path):
    return 'data:image/webp;base64,' + base64.b64encode(Path(path).read_bytes()).decode('ascii')



def svg_image(body, viewbox, alt, css_class='', color='#172b45'):
    """Render generated vector content as a standalone image, not an inline SVG node."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
           f'font-family="Arial, sans-serif" color="{color}">'
           + body + '</svg>')
    encoded = base64.b64encode(svg.encode('utf-8')).decode('ascii')
    return f'<img class="{e(css_class)}" src="data:image/svg+xml;base64,{encoded}" alt="{e(alt)}">'

def brand(assets):
    # One compact signature: artwork and name share a single visual baseline.
    return (f'<div class="ex-brand" translate="no">'
            f'<img class="ex-brand-art" src="{art(assets / "lateral.webp")}" alt="" aria-hidden="true">'
            '<div class="ex-brand-copy"><strong>Eixão do Lazer<br>Analytics</strong>'
            '<small>PAINEL ANALÍTICO</small></div></div>')


def sidebar_footer():
    return ('<div class="ex-sidebar-footer" translate="no">'
            '<span>Demonstração acadêmica<br>Dados sintéticos</span>'
            '<a href="https://github.com/leoosalles/eixao-lazer-analytics" '
            'target="_blank" rel="noopener noreferrer">Repositório do projeto ↗</a></div>')


def header(v, assets):
    m = v['metadata']
    return f'<section class="ex-head" translate="no"><img class="ex-banner" src="{art(assets / "cabecalho.webp")}" alt="Eixão do Lazer Analytics: ipês, aves, bicicletas e monumentos de Brasília"><div class="ex-meta">PUC Goiás · Projeto Integrador V-B · Interface v0.4.5 · Pipeline v0.3.0</div><div class="ex-warning"><strong>Dados sintéticos · Demonstração acadêmica.</strong> Não representam demanda real, frequentadores ou atividade observada no Eixão do Lazer.</div><div class="ex-meta">Lote {e(m["lot"])} · Período simulado: {e(m["start"])} a {e(m["end"])} (UTC) · Apache Hive 4.0.1 · Exportação persistida</div></section>'


def kpis(v):
    vals = [v['metadata']['total'], v['commercial'],len(v['queries']),v['acceptance']]
    labels = ['Publicações simuladas','Menções a vestuário/acessórios','Consultas HiveQL','Aceitação na ingestão']
    icons = ['<rect x="5" y="3" width="18" height="25" rx="3"/><path d="M9 9h10M9 14h10M9 19h7"/>','<path d="M13 8a3 3 0 1 1 4 2.8L17 14l11 7a2 2 0 0 1-1 4H5a2 2 0 0 1-1-4l12-7"/>','<ellipse cx="16" cy="6" rx="11" ry="4"/><path d="M5 6v20c0 5 22 5 22 0V6M5 16c0 5 22 5 22 0"/>','<path d="m6 16 7 7L27 8"/>']
    cards=[]
    for i,(label,value,icon) in enumerate(zip(labels,vals,icons)):
        value = num(value,1)+'%' if i==3 else num(value)
        color = ['#104d88','#593098','#16683d','#805500'][i]
        image = svg_image(f'<g fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icon}</g>', '0 0 32 32', '', 'ex-kpi-icon')
        cards.append(f'<div class="ex-kpi k{i}">{image}<div><div class="ex-kpi-label">{e(label)}</div><strong>{e(value)}</strong></div></div>')
    return '<div class="ex-kpis" translate="no">'+''.join(cards)+'</div>'


def bars(frame, label, value, order=None, colors=None, compact=False, decimal=0):
    data = frame.set_index(label)[value].to_dict()
    keys = [k for k in order if k in data] if order else sorted(data)
    valid=[float(data[k]) for k in keys if pd.notna(data[k])]
    maximum=max(valid+[1.0]); ceiling = max(1,ceil(maximum/(5 if decimal else 10))*(5 if decimal else 10))
    out=[]
    for i,k in enumerate(keys):
        x=data[k]; missing=pd.isna(x); pct=0 if missing else max(0,min(100,float(x)*100/ceiling))
        color=colors[order.index(k)] if colors and order else '#0866b5'
        text='N/D' if missing else num(x,decimal)
        out.append(f'<div class="ex-bar-row" title="{e(k)}: {e(text)}"><span class="ex-bar-label">{e(k)}</span><span class="ex-track"><span style="width:{pct:.4f}%;background:{color}"></span></span><span class="ex-bar-value">{e(text)}</span></div>')
    scale=f'<div class="ex-scale"><span>0</span><span>{num(ceiling)}</span></div>'
    return '<div class="ex-bars'+(' compact' if compact else '')+'">'+''.join(out)+scale+'</div>'


def timeline(series, mode):
    view=temporal_view(series,mode); w,h=660,250; left,right,top,bottom=38,642,12,211
    maximum=max(float(view.max().max()),1); step=max(1,ceil(maximum/5)); ymax=ceil(maximum/step)*step
    n=len(view); xs=[left+(right-left)*i/max(1,n-1) for i in range(n)]
    def y(val): return bottom-(bottom-top)*float(val)/ymax
    marks=[]
    for tick in range(0,ymax+1,step):
        yy=y(tick); marks.append(f'<path d="M{left} {yy:.2f}H{right}" stroke="#e3eaf2"/><text x="{left-8}" y="{yy+4:.2f}" text-anchor="end">{tick}</text>')
    for i in sorted(set(round(j*(n-1)/min(5,max(n-1,1))) for j in range(min(5,max(n-1,1))+1))):
        date=view.index[i].strftime('%d/%m' if mode=='Diária' else '%m/%Y'); anchor='start' if i==0 else 'end' if i==n-1 else 'middle'
        marks.append(f'<text x="{xs[i]:.2f}" y="233" text-anchor="{anchor}">{date}</text>')
    for name,color in zip(SERIES,['#0866b5','#dc3284']):
        vals=view[name].tolist(); points=' '.join(f'{x:.2f},{y(z):.2f}' for x,z in zip(xs,vals))
        marks.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>')
        for i,(x,z) in enumerate(zip(xs,vals)):
            date=view.index[i].strftime('%d/%m/%Y' if mode=='Diária' else '%m/%Y')
            marks.append(f'<circle cx="{x:.2f}" cy="{y(z):.2f}" r="{3 if mode=="Mensal" else 4}" fill="{color}" fill-opacity="{1 if mode=="Mensal" or n==1 else 0}"><title>{e(date)} · {e(name)}: {num(z)}</title></circle>')
        svg=svg_image('<g font-size="12" fill="#536a80">'+''.join(marks)+'</g>', f'0 0 {w} {h}', f'Evolução temporal {mode.lower()}: publicações e vestuário/acessórios. Valores na tabela analítica.', 'ex-time-svg')
    return '<div class="ex-time">'+svg+'<div class="ex-time-key"><span><i style="background:#0866b5"></i>Publicações</span><span><i style="background:#dc3284"></i>Vestuário e acessórios</span></div></div>'


def donut(frame):
    data=frame.set_index('Contexto')['Publicações'].to_dict(); total=sum(data.values()); circumference=2*pi*62; offset=0; rings=[]; legend=[]
    for label,color in zip(SCOPE,SCOPE_COLORS):
        count=int(data.get(label,0)); ratio=count/total if total else 0
        if count: rings.append(f'<circle cx="90" cy="90" r="62" fill="none" stroke="{color}" stroke-width="26" stroke-dasharray="{ratio*circumference:.5f} {circumference:.5f}" stroke-dashoffset="{-offset:.5f}" transform="rotate(-90 90 90)"><title>{e(label)}: {count} ({num(ratio*100,1)}%)</title></circle>')
        offset+=ratio*circumference
        legend.append(f'<div><i style="background:{color}"></i><span>{e(label)}</span><strong>{count} · {num(ratio*100,1)}%</strong></div>')
        svg=svg_image(''.join(rings)+f'<text x="90" y="88" text-anchor="middle" font-size="26" font-weight="700" fill="#172b45">{num(total)}</text><text x="90" y="106" text-anchor="middle" font-size="11" fill="#536a80">publicações</text>', '0 0 180 180', f'Distribuição por contexto lexical: {num(total)} publicações. Valores na legenda.', 'ex-donut-image')
    return '<div class="ex-donut">'+svg+'<div class="ex-donut-key">'+''.join(legend)+'</div></div>'


TITLES={'theme':'Q01 · Distribuição temática','time':'Q02 e Q05 · Evolução temporal','tags':'Q03 · Hashtags do vocabulário controlado','scope':'Q04 · Cobertura lexical','likes':'Q06 · Curtidas médias por categoria'}
NOTES={'theme':'Categorias sobrepostas: os percentuais podem somar mais de 100%.','time':'Dias sem registros: zero. Menções não medem vendas ou demanda.','tags':'Frequências do vocabulário controlado; hashtags podem coexistir.','scope':'Classes lexicais não comprovam geolocalização ou presença física.','likes':'Médias excluem nulos; denominadores por categoria não são somáveis.'}


def cards(v, mode, keys):
    render={'theme':lambda:bars(v['theme'],'Categoria','Publicações',THEMES,COLORS), 'time':lambda:timeline(v['series'],mode),'tags':lambda:bars(v['tags'],'Hashtag','Publicações',compact=True),'scope':lambda:donut(v['scope']),'likes':lambda:bars(v['likes'],'Categoria','Média de curtidas',THEMES,COLORS,decimal=1)}
    return '<section class="ex-grid-shell" translate="no"><div class="ex-grid'+(' ex-overview' if len(keys)==5 else ' ex-detail')+'">'+''.join(f'<article class="ex-card ex-{k}"><h3>{e(TITLES[k])}</h3><div class="ex-chart">{render[k]()}</div><p class="ex-note">{e(NOTES[k])}</p></article>' for k in keys)+'</div></section>'
