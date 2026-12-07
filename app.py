"""Dashboard acadêmico; lê exclusivamente agregados Gold exportados do Hive."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st

st.set_page_config(page_title='Eixão do Lazer Analytics',page_icon='📊',layout='wide')
ROOT=Path(__file__).resolve().parent
path=ROOT/'local/gold/sintetico/demo01/indicadores.json'
st.title('Eixão do Lazer Analytics')
st.caption('PUC Goiás • Projeto Integrador V-B • v0.3.0')
st.warning('DEMONSTRAÇÃO COM DADOS SINTÉTICOS — não representa frequentadores, demanda real ou atividade observada no Eixão do Lazer.')
try:
    data=json.loads(path.read_text(encoding='utf-8'))
    m,q=data['metadata'],data['queries']
    if m['origin']!='sintetico' or set(q)!={f'Q{i:02}' for i in range(1,7)}: raise ValueError('Origem ou consultas inesperadas')
except (OSError,ValueError,KeyError,TypeError) as exc:
    st.error(f'Camada Gold indisponível ou inválida. Execute scripts.exportar_gold. ({exc})'); st.stop()
n=m['total']
labels={'lazer_cultura':'Lazer e cultura','esporte':'Esporte','vestuario_acessorios':'Vestuário e acessórios', 'direto':'Menção direta','eixao_contextual':'Eixão contextual','brasilia_tematico':'Brasília temático'}
st.caption(f"Lote {m['lot']} | Período simulado: {m['start']} a {m['end']} (UTC) | Fonte: Apache Hive 4.0.1")
theme=pd.DataFrame(q['Q01']); theme['Categoria']=theme['theme'].map(lambda x:labels.get(x,x)); theme['Percentual (%)']=(100*theme['posts']/n).round(2)
daily=pd.DataFrame(q['Q02']).set_index('day_utc')['posts']; commercial=pd.DataFrame(q['Q05']).set_index('day_utc')['posts'] if q['Q05'] else pd.Series(dtype=int)
idx=pd.date_range(m['start'],m['end'],freq='D'); daily.index=pd.to_datetime(daily.index); commercial.index=pd.to_datetime(commercial.index)
series=pd.DataFrame({'Publicações':daily.reindex(idx,fill_value=0),'Vestuário e acessórios':commercial.reindex(idx,fill_value=0)}); series.index.name='Dia (UTC)'
a,b,c,d=st.columns(4); a.metric('Publicações simuladas',n); b.metric('Menções a vestuário/acessórios',int(series['Vestuário e acessórios'].sum())); c.metric('Consultas HiveQL',len(q)); d.metric('Aceitação na ingestão',f"{100*m['quality']['aceitos']/m['quality']['recebidos']:.1f}%")
t1,t2,t3=st.tabs(['Panorama','Hashtags e contexto','Interações e qualidade'])
with t1:
    st.subheader('Q01 · Distribuição temática')
    st.bar_chart(theme.set_index('Categoria')['posts']); st.dataframe(theme[['Categoria','posts','Percentual (%)']].rename(columns={'posts':'Publicações'}),hide_index=True)
    st.caption('Categorias sobrepostas: percentuais podem somar mais de 100%.')
    st.subheader('Q02 e Q05 · Evolução temporal')
    mode=st.radio('Granularidade',['Diária','Mensal'],horizontal=True)
    view=series if mode=='Diária' else series.resample('MS').sum()
    st.line_chart(view); st.dataframe(view)
    st.caption('Dias sem registros no intervalo simulado foram preenchidos com zero; menções comerciais não medem vendas ou demanda.')
with t2:
    st.subheader('Q03 · Hashtags do vocabulário controlado')
    tags=pd.DataFrame(q['Q03']); st.bar_chart(tags.set_index('tag')['posts']); st.dataframe(tags,hide_index=True)
    st.subheader('Q04 · Cobertura lexical')
    scope=pd.DataFrame(q['Q04']); scope['Contexto']=scope['scope'].map(lambda x:labels.get(x,x)); st.bar_chart(scope.set_index('Contexto')['posts']); st.dataframe(scope[['Contexto','posts']],hide_index=True)
    st.caption('Classes lexicais; não constituem geolocalização ou comprovação de presença física.')
with t3:
    st.subheader('Q06 · Curtidas médias por categoria')
    likes=pd.DataFrame(q['Q06']); likes['Categoria']=likes['theme'].map(lambda x:labels.get(x,x)); likes['media_curtidas']=likes['media_curtidas'].round(2)
    st.bar_chart(likes.set_index('Categoria')['media_curtidas']); st.dataframe(likes[['Categoria','n_com_curtidas','media_curtidas']].rename(columns={'n_com_curtidas':'Registros com curtidas','media_curtidas':'Média de curtidas'}),hide_index=True)
    st.caption('Médias excluem valores nulos; denominadores são por categoria sobreposta. Não somar os denominadores.')
    st.subheader('Qualidade de ingestão'); st.json(m['quality'])
    st.subheader('Rastreabilidade'); st.write('Método:',m['method']); st.code(m['log_sha256']); st.caption('SHA-256 do log Beeline de origem.'); st.write('Trabalhos MapReduce concluídos no log:',m['jobs_success']); st.write('Semente do gerador:',m['seed'])
st.divider(); st.caption('Uso acadêmico local. Dados sintéticos sem calibração empírica. Recomendações de mercado dependem de validação com dados reais autorizados.')
