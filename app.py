"""Eixão do Lazer Analytics — interface v0.4.5, pipeline v0.3.0."""
from pathlib import Path
import streamlit as st
from scripts.dashboard_model import load_gold, temporal_view
from scripts.dashboard_layout import brand, sidebar_footer, header, kpis, cards

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
GOLD_LOCAL = ROOT / 'local/gold/sintetico/demo01/indicadores.json'
GOLD_PUBLIC = ROOT / 'demo_publica/indicadores.json'
# A nuvem recebe somente os resultados agregados sintéticos do lote demonstrativo.
PUBLIC_DEMO = not GOLD_LOCAL.is_file()
GOLD = GOLD_PUBLIC if PUBLIC_DEMO else GOLD_LOCAL
st.set_page_config(page_title='Eixão do Lazer Analytics', page_icon='🌳', layout='wide', initial_sidebar_state='expanded')
st.html(ASSETS / 'dashboard.css')

PAGES = ['Panorama','Hashtags e contexto','Interações e qualidade','Evolução temporal','Cobertura lexical','Curtidas por categoria','Sobre o projeto','Dados e metodologia']
if 'ex_page' not in st.session_state:
    st.session_state.ex_page = PAGES[0]
if 'ex_period' not in st.session_state:
    st.session_state.ex_period = 'Diária'


def navigate(page):
    st.session_state.ex_page = page


with st.sidebar:
    st.html(brand(ASSETS))
    for i, name in enumerate(PAGES):
        if i == 6:
            st.html('<div class="ex-nav-group">Projeto</div>')
        st.button(name, key=f'ex_nav_{i}', type='primary' if st.session_state.ex_page == name else 'secondary', use_container_width=True, on_click=navigate, args=(name,))
    st.html(sidebar_footer())

try:
    v = load_gold(GOLD)
except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
    st.error(f'Camada Gold indisponível ou inválida. Consulte README_v030.md. ({exc})')
    st.stop()

m = v['metadata']
page = st.session_state.ex_page
st.html(header(v, ASSETS))
st.html(kpis(v))


def period():
    # Stable preference when changing pages; widget state can be cleaned by Streamlit.
    value = st.segmented_control('Granularidade da evolução temporal', ['Diária','Mensal'], default=st.session_state.ex_period, selection_mode='single', key='ex_period_widget')
    if value is not None:
        st.session_state.ex_period = value
    return st.session_state.ex_period


def table(frame):
    st.dataframe(frame, hide_index=True, use_container_width=True)


def temporal_table(mode):
    frame = temporal_view(v['series'], mode).reset_index()
    frame['Dia (UTC)'] = frame['Dia (UTC)'].dt.strftime('%Y-%m-%d' if mode == 'Diária' else '%Y-%m')
    return frame.rename(columns={'Dia (UTC)':'Mês (UTC)'}) if mode == 'Mensal' else frame


def quality():
    st.subheader('Qualidade de ingestão')
    a,b,c = st.columns(3)
    a.metric('Recebidos', m['quality']['recebidos']); b.metric('Aceitos', m['quality']['aceitos']); c.metric('Rejeitados', m['quality']['rejeitados'])
    st.json(m['quality'])
    st.subheader('Rastreabilidade')
    st.write('Método:', m['method']); st.write('Log de origem:', m['log_name'])
    st.code(m['log_sha256']); st.caption('SHA-256 do log Beeline de origem.')
    st.write('Trabalhos MapReduce concluídos no log:', m['jobs_success']); st.write('Semente do gerador:', m['seed'])
    with st.expander('Metadados e hashes das fontes'):
        st.json(m)


st.caption(f'{page} / ' + ('Demonstração pública · agregados sintéticos' if PUBLIC_DEMO else 'Lote demonstrativo'))
if page == 'Panorama':
    mode=period()
    st.html(cards(v,mode,['theme','time','tags','scope','likes']))
    with st.expander('Publicações por período · Q02 e Q05'):
        table(temporal_table(mode)); st.caption('Agregados temporais; não contém publicações individuais.')
    with st.expander('Tabelas analíticas completas'):
        for title,key in [('Q01 · Temas','theme'),('Q03 · Hashtags','tags'),('Q04 · Contextos','scope'),('Q06 · Curtidas','likes')]:
            st.markdown('**'+title+'**'); table(v[key])
elif page == 'Hashtags e contexto':
    st.html(cards(v,'Diária',['tags','scope'])); table(v['tags']); table(v['scope'])
elif page == 'Interações e qualidade':
    st.html(cards(v,'Diária',['likes'])); table(v['likes']); quality()
elif page == 'Evolução temporal':
    mode=period(); st.html(cards(v,mode,['time'])); table(temporal_table(mode))
elif page == 'Cobertura lexical':
    st.html(cards(v,'Diária',['scope'])); table(v['scope'])
elif page == 'Curtidas por categoria':
    st.html(cards(v,'Diária',['likes'])); table(v['likes'])
elif page == 'Sobre o projeto':
    st.subheader('Eixão do Lazer Analytics')
    st.markdown('Projeto acadêmico de Engenharia de Dados da PUC Goiás, voltado à análise temática de mídias sociais no contexto do Eixão do Lazer. A solução foi validada tecnicamente com dados sintéticos. A coleta real e a validação empírica permanecem necessárias antes de recomendações de mercado.')
    st.markdown('Identidade visual própria, inspirada em Brasília; não representa endosso do GDF.')
    st.markdown('[Código-fonte da entrega acadêmica v0.3.0](https://github.com/leoosalles/eixao-lazer-analytics/tree/v0.3.0)')
else:
    st.subheader('Arquitetura e metodologia')
    st.markdown('**Python → Bronze/Silver (HDFS) → HiveQL (MapReduce local) → Gold (arquivos locais) → Streamlit**')
    st.markdown('O painel lê resultados agregados da execução anterior do Hive. Não consulta mídias sociais nem executa Hive em tempo real. O preenchimento de dias ausentes e a agregação mensal são transformações de apresentação.')
    st.markdown('A integração com dados reais, inclusive Instagram, depende de acesso autorizado, validação e adequação da ingestão e do exportador. Dados simulados não sustentam inferências sobre demanda ou presença física.')
    quality()
st.divider()
st.caption(('Demonstração pública' if PUBLIC_DEMO else 'Uso acadêmico local') + ' · Dados sintéticos sem calibração empírica · Identidade visual inspirada em Brasília · UI v0.4.5 / Gold v0.3.0')
