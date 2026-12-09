"""Eixão do Lazer Analytics — UI v0.4.0. Exibe os agregados Gold da v0.3.0."""
import base64
from pathlib import Path
from html import escape
import streamlit as st
from scripts.dashboard_model import (load_gold, temporal_view, THEMES, COLORS,
                                      SCOPE, SCOPE_COLORS, SERIES)

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
GOLD = ROOT / 'local/gold/sintetico/demo01/indicadores.json'
st.set_page_config(page_title='Eixão do Lazer Analytics', page_icon='🌳', layout='wide', initial_sidebar_state='expanded')


def art(name):
    return 'data:image/webp;base64,' + base64.b64encode((ASSETS/name).read_bytes()).decode('ascii')


st.markdown('<style>'+(ASSETS/'dashboard.css').read_text(encoding='utf-8')+'</style>', unsafe_allow_html=True)
st.markdown(f'<div class="eixao-hero"><img src="{art("cabecalho.webp")}" alt="Eixão do Lazer Analytics — ipês coloridos, aves, bicicletas e monumentos de Brasília."><div class="eixao-mobile-title">Eixão do Lazer Analytics</div></div>',unsafe_allow_html=True)
st.caption('PUC Goiás • Projeto Integrador V-B • Interface v0.4.0 • Pipeline v0.3.0')
st.warning('DEMONSTRAÇÃO COM DADOS SINTÉTICOS — não representa frequentadores, demanda real ou atividade observada no Eixão do Lazer.')
try:
    v = load_gold(GOLD)
except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
    st.error(f'Camada Gold indisponível ou inválida. Consulte README_v030.md e scripts.exportar_gold. ({exc})')
    st.stop()
m = v['metadata']
st.caption(f"Lote {m['lot']}  •  Período simulado: {m['start']} a {m['end']} (UTC)  •  Fonte: Apache Hive 4.0.1 (exportação persistida)")

ICONS = [
    '<rect x="5" y="3" width="18" height="25" rx="3"/><path d="M9 9h10M9 14h10M9 19h7"/>',
    '<path d="M13 8a3 3 0 1 1 4 2.8L17 14l11 7a2 2 0 0 1-1 4H5a2 2 0 0 1-1-4l12-7"/>',
    '<ellipse cx="16" cy="6" rx="11" ry="4"/><path d="M5 6v20c0 5 22 5 22 0V6M5 16c0 5 22 5 22 0"/>',
    '<path d="m6 16 7 7L27 8"/>',
]
for col, label, value, color, icon in zip(st.columns(4),
    ['Publicações simuladas','Menções a vestuário/acessórios','Consultas HiveQL','Aceitação na ingestão'],
    [str(m['total']), str(v['commercial']), str(len(v['queries'])), f"{v['acceptance']:.1f}%"],
    ['blue','purple','green','yellow'], ICONS):
    col.markdown(f'<div class="eixao-kpi kpi-{color}"><svg aria-hidden="true" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">{icon}</svg><div><div class="eixao-kpi-label">{escape(label)}</div><div class="eixao-kpi-value">{escape(value)}</div></div></div>',unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="eixao-brand">Eixão do Lazer<br>Analytics</div><div class="eixao-eyebrow">Painel analítico</div>',unsafe_allow_html=True)
    page = st.radio('Navegação', ['Panorama','Hashtags e contexto','Interações e qualidade','Evolução temporal','Cobertura lexical','Curtidas por categoria','Sobre o projeto','Dados e metodologia'], label_visibility='collapsed',key='nav')
    st.divider()
    st.caption('Demonstração acadêmica • dados sintéticos')
    st.markdown(f'<img class="eixao-side-art" src="{art("lateral.webp")}" alt="Ilustração decorativa de ipê e bicicleta">',unsafe_allow_html=True)
    st.markdown('[Repositório do projeto](https://github.com/leoosalles/eixao-lazer-analytics)')

BASE = {'background':'transparent','config':{'view':{'stroke':None},'axis':{'labelColor':'#405875','titleColor':'#405875','gridColor':'#e3eaf3','domain':False,'tickColor':'#d6e0ed','labelFontSize':11,'titleFontSize':11},'legend':{'labelColor':'#405875','titleColor':'#405875','labelFontSize':11}}}


def draw(frame, spec, key):
    # Streamlit recebe dados e especificação Vega-Lite; nenhum valor é embutido na arte.
    st.vega_lite_chart(frame, {**BASE,**spec}, theme=None, use_container_width=True,key=key)


def table(frame):
    st.dataframe(frame,hide_index=True,use_container_width=True)


def themed_bar(frame, value, key, horizontal=False, height=185, extra=None):
    cat = {'field':'Categoria','type':'nominal','sort':THEMES,'axis':{'title':None,'labelLimit':150,'labelAngle':0 if horizontal else -15}}
    val = {'field':value,'type':'quantitative','axis':{'title':None},'scale':{'zero':True}}
    tooltip = [{'field':'Categoria','type':'nominal'},{'field':value,'type':'quantitative','format':'.2f' if horizontal else ',d'}]
    if extra: tooltip.append({'field':extra,'type':'quantitative'})
    draw(frame,{'height':height,'mark':{'type':'bar','cornerRadiusEnd':5},'encoding':{
        'x':val if horizontal else cat,'y':cat if horizontal else val,
        'color':{'field':'Categoria','type':'nominal','scale':{'domain':THEMES,'range':COLORS},'legend':None},'tooltip':tooltip}},key)


def thematic(full=False):
    with st.container(border=True):
        st.subheader('Q01 · Distribuição temática')
        themed_bar(v['theme'],'Publicações','theme',extra='Percentual (%)')
        st.caption('Categorias sobrepostas: percentuais podem somar mais de 100%.')
        if full: table(v['theme'])


def timeline(full=False):
    with st.container(border=True):
        st.subheader('Q02 e Q05 · Evolução temporal')
        mode=st.radio('Granularidade',['Diária','Mensal'],horizontal=True,key='period')
        view=temporal_view(v['series'],mode)
        flat=view.reset_index()
        flat['Dia (UTC)']=flat['Dia (UTC)'].dt.strftime('%Y-%m-%d')
        long=flat.melt(id_vars='Dia (UTC)',var_name='Indicador',value_name='Quantidade')
        draw(long,{'height':185,'mark':{'type':'line','strokeWidth':2.3,'point':mode=='Mensal'},'encoding':{
            'x':{'field':'Dia (UTC)','type':'temporal','scale':{'type':'utc'},'axis':{'title':None,'format':'%d/%m' if mode=='Diária' else '%m/%Y','tickCount':6}},
            'y':{'field':'Quantidade','type':'quantitative','axis':{'title':None,'tickMinStep':1},'scale':{'zero':True}},
            'color':{'field':'Indicador','type':'nominal','scale':{'domain':SERIES,'range':['#0866b5','#dc3284']},'legend':{'orient':'bottom','title':None}},
            'tooltip':[{'field':'Dia (UTC)','type':'temporal','format':'%d/%m/%Y','timeUnit':'utcyearmonthdate'},{'field':'Indicador','type':'nominal'},{'field':'Quantidade','type':'quantitative'}]}},'time')
        st.caption('Dias sem registros no intervalo: zero. Menções comerciais não medem vendas ou demanda.')
        if full: table(flat)
        return flat


def hashtags(full=False):
    with st.container(border=True):
        st.subheader('Q03 · Hashtags do vocabulário controlado')
        draw(v['tags'],{'height':190,'mark':{'type':'bar','color':'#0866b5','cornerRadiusEnd':4},'encoding':{
            'x':{'field':'Hashtag','type':'nominal','sort':'ascending','axis':{'title':None,'labelAngle':-40,'labelLimit':90}},
            'y':{'field':'Publicações','type':'quantitative','axis':{'title':None},'scale':{'zero':True}},
            'tooltip':[{'field':'Hashtag','type':'nominal'},{'field':'Publicações','type':'quantitative'}]}},'tags')
        st.caption('Frequência no vocabulário controlado; hashtags podem coexistir.')
        if full: table(v['tags'])


def lexical(full=False):
    with st.container(border=True):
        st.subheader('Q04 · Cobertura lexical')
        draw(v['scope'],{'height':170,'mark':{'type':'arc','innerRadius':43,'outerRadius':74,'stroke':'white','strokeWidth':2},'encoding':{
            'theta':{'field':'Publicações','type':'quantitative'},
            'color':{'field':'Contexto','type':'nominal','scale':{'domain':SCOPE,'range':SCOPE_COLORS},'legend':{'orient':'bottom','title':None,'columns':1}},
            'tooltip':[{'field':'Contexto','type':'nominal'},{'field':'Publicações','type':'quantitative'},{'field':'Percentual (%)','type':'quantitative','format':'.2f'}]}},'scope')
        st.caption('Classes lexicais; não comprovam geolocalização ou presença física.')
        if full: table(v['scope'])


def engagement(full=False):
    with st.container(border=True):
        st.subheader('Q06 · Curtidas médias por categoria')
        themed_bar(v['likes'],'Média de curtidas','likes',horizontal=True,height=190,extra='Registros com curtidas')
        st.caption('Médias excluem nulos; denominadores por categoria sobreposta, não somáveis.')
        if full: table(v['likes'])


def quality():
    with st.container(border=True):
        st.subheader('Qualidade de ingestão')
        a,b,c=st.columns(3)
        a.metric('Recebidos',m['quality']['recebidos']); b.metric('Aceitos',m['quality']['aceitos']); c.metric('Rejeitados',m['quality']['rejeitados'])
        st.json(m['quality'])
    with st.container(border=True):
        st.subheader('Rastreabilidade')
        st.write('Método:',m['method']); st.write('Log de origem:',m['log_name'])
        st.code(m['log_sha256']); st.caption('SHA-256 do log Beeline de origem.')
        st.write('Trabalhos MapReduce concluídos no log:',m['jobs_success']); st.write('Semente do gerador:',m['seed'])
        with st.expander('Metadados e hashes das fontes'): st.json(m)


st.markdown(f'<div class="eixao-section">{escape(page)} &nbsp; / &nbsp; Lote demonstrativo</div>',unsafe_allow_html=True)
if page=='Panorama':
    a,b=st.columns([2,3]);
    with a: thematic()
    with b: summary=timeline()
    a,b,c=st.columns([1.5,1,1.4])
    with a: hashtags()
    with b: lexical()
    with c: engagement()
    with st.container(border=True):
        st.subheader('Publicações por período · Q02 e Q05')
        table(summary)
        st.caption('Tabela de agregados temporais; não contém publicações individuais.')
    with st.expander('Tabelas analíticas completas'):
        for title,frame in [('Q01 · Temas',v['theme']),('Q03 · Hashtags',v['tags']),('Q04 · Contextos',v['scope']),('Q06 · Curtidas',v['likes'])]:
            st.markdown('**'+title+'**'); table(frame)
elif page=='Hashtags e contexto':
    hashtags(True); lexical(True)
elif page=='Interações e qualidade':
    engagement(True); quality()
elif page=='Evolução temporal':
    timeline(True)
elif page=='Cobertura lexical':
    lexical(True)
elif page=='Curtidas por categoria':
    engagement(True)
elif page=='Sobre o projeto':
    with st.container(border=True):
        st.subheader('Eixão do Lazer Analytics')
        st.markdown('Projeto acadêmico de Engenharia de Dados da PUC Goiás, voltado à análise temática de mídias sociais no contexto do Eixão do Lazer. A solução foi validada tecnicamente com dados sintéticos. A coleta real e a validação empírica permanecem necessárias antes de recomendações de mercado.')
        st.markdown('A identidade visual é própria do projeto acadêmico, inspirada na paisagem de Brasília; não representa endosso do GDF.')
        st.markdown('[Código-fonte da entrega acadêmica v0.3.0](https://github.com/leoosalles/eixao-lazer-analytics/tree/v0.3.0)')
else:
    with st.container(border=True):
        st.subheader('Arquitetura e metodologia')
        st.markdown('**Python → Bronze/Silver (HDFS) → HiveQL (MapReduce local) → Gold (arquivos locais) → Streamlit**')
        st.markdown('O painel lê exclusivamente os resultados agregados da execução anterior do Apache Hive. Não consulta mídias sociais nem executa Hive em tempo real. O preenchimento de dias ausentes e a agregação mensal são transformações de apresentação dos resultados existentes.')
        st.markdown('A integração com dados reais, inclusive Instagram, depende de acesso autorizado, validação e adequação da ingestão e do exportador. Os dados simulados não sustentam inferências sobre demanda ou presença física.')
    quality()
st.divider()
st.caption('Uso acadêmico local • Dados sintéticos sem calibração empírica • Identidade visual inspirada em Brasília • UI v0.4.0 / Gold v0.3.0')
