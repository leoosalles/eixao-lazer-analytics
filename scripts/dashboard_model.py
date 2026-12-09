"""Apresentação dos agregados Gold existentes; não executa Hive nem gera dados."""
import json
from pathlib import Path
import pandas as pd

LABELS = {'lazer_cultura':'Lazer e cultura','esporte':'Esporte',
          'vestuario_acessorios':'Vestuário e acessórios','direto':'Menção direta',
          'eixao_contextual':'Eixão contextual','brasilia_tematico':'Brasília temático'}
THEMES = ['Esporte','Lazer e cultura','Vestuário e acessórios']
COLORS = ['#e9aa00','#8049cb','#dc3284']
SCOPE = ['Menção direta','Eixão contextual','Brasília temático']
SCOPE_COLORS = ['#0866b5','#7a49c4','#e2ab24']
SERIES = ['Publicações','Vestuário e acessórios']


def load_gold(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    m, q = data['metadata'], data['queries']
    if m['origin'] != 'sintetico' or set(q) != {f'Q{i:02}' for i in range(1,7)}:
        raise ValueError('Origem ou consultas inesperadas')
    n = m['total']
    quality = m['quality']
    if n <= 0 or quality['aceitos'] != n or quality['recebidos'] != n + quality['rejeitados']:
        raise ValueError('Contagens de ingestão inconsistentes')
    theme = pd.DataFrame(q['Q01'], columns=['theme','posts'])
    theme['Categoria'] = theme['theme'].map(lambda x: LABELS.get(x,x))
    theme['Percentual (%)'] = (100*theme['posts']/n).round(2)
    theme = theme[['Categoria','posts','Percentual (%)']].rename(columns={'posts':'Publicações'})
    def dated(rows):
        frame = pd.DataFrame(rows, columns=['day_utc','posts'])
        frame['day_utc'] = pd.to_datetime(frame['day_utc'])
        return frame.set_index('day_utc')['posts']
    idx = pd.date_range(m['start'],m['end'],freq='D')
    series = pd.DataFrame({SERIES[0]:dated(q['Q02']).reindex(idx,fill_value=0),
                           SERIES[1]:dated(q['Q05']).reindex(idx,fill_value=0)})
    series.index.name='Dia (UTC)'
    commercial = int(series[SERIES[1]].sum())
    expected = theme.loc[theme['Categoria']==THEMES[2],'Publicações'].sum()
    if int(series[SERIES[0]].sum()) != n or commercial != expected:
        raise ValueError('Série temporal inconsistente com os agregados')
    tags = pd.DataFrame(q['Q03'],columns=['tag','posts']).rename(columns={'tag':'Hashtag','posts':'Publicações'})
    scope = pd.DataFrame(q['Q04'],columns=['scope','posts'])
    scope['Contexto'] = scope['scope'].map(lambda x: LABELS.get(x,x))
    if int(scope['posts'].sum()) != n:
        raise ValueError('Cobertura lexical inconsistente com o total')
    scope['Percentual (%)'] = (100*scope['posts']/n).round(2)
    scope = scope[['Contexto','posts','Percentual (%)']].rename(columns={'posts':'Publicações'})
    likes = pd.DataFrame(q['Q06'],columns=['theme','n_com_curtidas','media_curtidas'])
    likes['Categoria'] = likes['theme'].map(lambda x:LABELS.get(x,x))
    likes['media_curtidas'] = pd.to_numeric(likes['media_curtidas'], errors='raise').round(2)
    likes = likes[['Categoria','n_com_curtidas','media_curtidas']].rename(columns={'n_com_curtidas':'Registros com curtidas','media_curtidas':'Média de curtidas'})
    return {'metadata':m,'queries':q,'theme':theme,'series':series,'tags':tags,'scope':scope,'likes':likes,
            'commercial':commercial,'acceptance':100*n/quality['recebidos']}


def temporal_view(series, mode):
    if mode not in ('Diária','Mensal'):
        raise ValueError('Granularidade inválida')
    return series if mode=='Diária' else series.resample('MS').sum()
