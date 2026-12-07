"""Sondagem de cobertura: não salva textos, URIs nem autores."""
import argparse
import collections
import datetime as dt
import json
import pathlib
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

API = 'https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts'
QUERIES = ('Eixão do Lazer', 'Eixão', 'Brasília lazer', 'Brasília corrida',
           'Brasília ciclismo', 'Brasília feira', 'Brasília eventos',
           'Brasília vestuário esportivo', 'Brasília acessórios esportivos')
THEMES = {
    'esporte': r'\b(corrida|correr|ciclismo|pedal|bicicleta|caminhada|esporte\w*)\b',
    'lazer_cultura': r'\b(lazer|cultura|evento\w*|feira\w*|show\w*|parque\w*)\b',
    'vestuario_acessorios': r'\b(vestuario|camiseta\w*|bone\w*|viseira\w*|ecobag\w*|acessorio\w*|roupa\w*)\b',
}

def normalize(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.casefold())
                   if not unicodedata.combining(c))

def classify(text):
    t = normalize(text)
    direct = bool(re.search(r'\beixao\s+(?:do\s+)?lazer\b|#eixaodolazer\b', t))
    eixao = bool(re.search(r'\beixao\b', t))
    local = bool(re.search(r'\b(brasilia|brasiliense\w*|distrito federal)\b', t))
    themes = [k for k, p in THEMES.items() if re.search(p, t)]
    scope = ('direto' if direct else 'eixao_contextual' if eixao and local and themes
             else 'brasilia_tematico' if local and themes else 'nao_confirmado')
    return scope, themes

def parse_date(s):
    try:
        x = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        return x.astimezone(dt.timezone.utc) if x.tzinfo else None
    except (TypeError, ValueError, AttributeError):
        return None

def summarize(posts, start, end):
    seen = set(); scopes = collections.Counter(); themes = collections.Counter()
    languages = collections.Counter(); rejects = collections.Counter(); days = []
    fields = collections.Counter(); returned = 0
    for p in posts:
        returned += 1
        if not isinstance(p, dict):
            rejects['registro_invalido'] += 1; continue
        rec = p.get('record'); uri = p.get('uri')
        if not isinstance(rec, dict) or not isinstance(uri, str) or not uri.startswith('at://'):
            rejects['campos_essenciais'] += 1; continue
        text = rec.get('text'); date = parse_date(rec.get('createdAt'))
        if not isinstance(text, str) or not text.strip() or date is None:
            rejects['texto_ou_data_invalida'] += 1; continue
        if not start <= date <= end:
            rejects['fora_do_periodo'] += 1; continue
        if uri in seen:
            rejects['duplicado'] += 1; continue
        seen.add(uri)
        scope, tags = classify(text); scopes[scope] += 1
        if scope == 'nao_confirmado':
            continue
        themes.update(tags); days.append(date.date().isoformat())
        langs = rec.get('langs')
        languages.update(set(x for x in langs if isinstance(x, str)) or {'indefinido'} if isinstance(langs, list) else {'indefinido'})
        for field in ('likeCount', 'replyCount', 'repostCount', 'quoteCount'):
            value = p.get(field)
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                fields[field] += 1
    return {'retornados': returned, 'unicos_validos': len(seen), 'escopos_lexicais': dict(scopes),
            'rejeicoes': dict(rejects), 'temas_nao_exclusivos': dict(themes),
            'idiomas_nao_exclusivos': dict(languages), 'metricas_disponiveis_em_candidatos': dict(fields),
            'primeira_data_candidata_utc': min(days) if days else None,
            'ultima_data_candidata_utc': max(days) if days else None}

def fetch(query, start, end, pages, limit):
    posts = []; cursor = None; cursors = set(); completed = 0; error = None
    for _ in range(pages):
        params = {'q': query, 'sort': 'latest', 'limit': limit,
                  'since': start.isoformat(), 'until': end.isoformat()}
        if cursor: params['cursor'] = cursor
        req = urllib.request.Request(API + '?' + urllib.parse.urlencode(params),
                                     headers={'Accept': 'application/json', 'User-Agent': 'EixaoLazerAcademicCoverage/0.1'})
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                payload = json.load(response)
            if not isinstance(payload, dict) or not isinstance(payload.get('posts'), list):
                error = 'resposta_sem_lista_posts'; break
            posts.extend(payload['posts']); completed += 1
            cursor = payload.get('cursor')
            if not cursor: break
            if not isinstance(cursor, str) or cursor in cursors:
                error = 'cursor_invalido_ou_repetido'; break
            cursors.add(cursor); time.sleep(0.75)
        except urllib.error.HTTPError as exc:
            error = 'HTTP_' + str(exc.code); break
        except (OSError, ValueError) as exc:
            error = type(exc).__name__; break
    return posts, completed, error

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dias', type=int, default=90, choices=range(1, 366), metavar='1-365')
    parser.add_argument('--paginas', type=int, default=1, choices=(1, 2, 3))
    parser.add_argument('--limite', type=int, default=50, choices=(10, 25, 50, 100))
    args = parser.parse_args()
    end = dt.datetime.now(dt.timezone.utc); start = end - dt.timedelta(days=args.dias)
    report = {'endpoint': API, 'inicio_utc': start.isoformat(), 'fim_utc': end.isoformat(),
              'paginas_maximas_por_busca': args.paginas, 'limite_por_pagina': args.limite,
              'consultas': [], 'aviso': 'Amostra limitada do indice de busca; classificacao lexical candidata, nao validacao humana nem censo.'}
    all_posts = []
    for q in QUERIES:
        posts, pages, error = fetch(q, start, end, args.paginas, args.limite)
        result = {'busca': q, 'paginas_recebidas': pages, 'erro': error,
                  'status': 'parcial' if error and pages else 'falha' if error else 'ok',
                  **summarize(posts, start, end)}
        report['consultas'].append(result); all_posts.extend(posts)
        print(q, '|', result['status'], '|', result['escopos_lexicais'], '|', error or '')
        if error in ('HTTP_429', 'HTTP_401', 'HTTP_403'):
            report['interrompido_por'] = error; break
        time.sleep(0.75)
    report['consolidado_sem_duplicatas_entre_buscas'] = summarize(all_posts, start, end)
    out = pathlib.Path('local/diagnostico'); out.mkdir(parents=True, exist_ok=True)
    name = out / ('cobertura_' + end.strftime('%Y%m%dT%H%M%S%fZ') + '.json')
    with name.open('x', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('Relatorio agregado:', name)

if __name__ == '__main__':
    main()
