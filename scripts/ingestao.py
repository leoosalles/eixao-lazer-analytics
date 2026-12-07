"""Normaliza arquivos autorizados ou busca Bluesky; Bronze minimizada e Silver TSV local."""
import argparse, collections, csv, datetime as dt, hashlib, hmac, json, os, re, time
from pathlib import Path
from scripts.diagnostico_cobertura import classify, normalize, parse_date, fetch, QUERIES
UTC=dt.timezone.utc
METRICS=('likes','comments','shares')
COLS=('post_key','day_utc','scope','themes','hashtags','lang','likes','comments','shares','origin','platform','source','collected_at')
ORIGINS=('sintetico','real_api','real_publico','real_organizacao')
def bsky_adapter(p):
    if not isinstance(p,dict): return {}
    rec=p.get('record'); rec=rec if isinstance(rec,dict) else {}
    langs=rec.get('langs'); langs=langs if isinstance(langs,list) else []
    return dict(post_id=p.get('uri'),created_at=rec.get('createdAt'),text=rec.get('text'),lang=next((x for x in langs if isinstance(x,str)),None),hashtags=rec.get('tags',[]),likes=p.get('likeCount'),comments=p.get('replyCount'),shares=p.get('repostCount'),origin='real_api',platform='bluesky',source='app.bsky.feed.searchPosts')
def clean_tag(x):
    return normalize(x.lstrip('#')) if isinstance(x,str) else ''
def safe_label(v): return isinstance(v,str) and bool(re.fullmatch(r'[a-zA-Z0-9_.:-]{1,100}',v))
def pseudo(row,key):
    val=row.get('post_id'); platform=row.get('platform')
    if not isinstance(val,str) or not val.strip() or not safe_label(platform): return None
    msg=(platform+'\x00'+val).encode(); return hmac.new(key,msg,hashlib.sha256).hexdigest()
def process(rows,origin,start,end,key,collected):
    bronze=[]; silver=[]; reject=collections.Counter(); seen=set(); total=0
    for raw in rows:
        total+=1
        if not isinstance(raw,dict): reject['registro_invalido']+=1; continue
        if raw.get('origin')!=origin: raise ValueError('Origem divergente: lote recusado')
        pid=pseudo(raw,key); text=raw.get('text'); date=parse_date(raw.get('created_at'))
        tags=raw.get('hashtags',[]); lang=raw.get('lang'); source=raw.get('source'); platform=raw.get('platform')
        scope,themes=classify(text) if isinstance(text,str) else ('nao_confirmado',[])
        # Sem autor, URI, texto livre ou hashtag arbitrária na persistência. Bronze é projeção minimizada.
        # Somente tags temáticas de lista controlada entram na Silver.
        allowed={'corrida','caminhada','ciclismo','pedal','bicicleta','lazer','convivencia','feira','cultura','evento','eventos','camiseta','camisetas','vestuario','bone','bones','viseira','viseiras','acessorio','acessorios','ecobag','eixaodolazer','brasilia','esporte','moda'}
        detected=set(re.findall(r'#([\w]+)',text)) if isinstance(text,str) else set()
        if isinstance(tags,list): detected.update(x for x in tags if isinstance(x,str))
        tags_clean=sorted({clean_tag(x) for x in detected}&allowed)
        metrics={m:raw.get(m) for m in METRICS}
        invalid_metric=any(v is not None and (type(v) is not int or v<0 or v>2**63-1) for v in metrics.values())
        reason=None
        if not pid or not safe_label(source): reason='identificador_ou_fonte'
        elif not isinstance(text,str) or not text.strip(): reason='texto_invalido'
        elif date is None: reason='data_invalida'
        elif not start<=date<end: reason='fora_periodo'
        elif not isinstance(tags,list) or any(not isinstance(x,str) for x in tags): reason='hashtags_invalidas'
        elif invalid_metric: reason='metrica_invalida'
        elif scope=='nao_confirmado': reason='irrelevante'
        elif pid in seen: reason='duplicado'
        norm=dict(post_key=pid,day_utc=date.date().isoformat() if date else None,scope=scope,themes=','.join(themes or ['outros']),hashtags=','.join(tags_clean),lang=lang if isinstance(lang,str) and re.fullmatch(r'[a-zA-Z0-9-]{1,20}',lang) else 'indefinido',**{m:v if type(v) is int and 0<=v<=2**63-1 else None for m,v in metrics.items()},origin=origin,platform=platform if safe_label(platform) else None,source=source if safe_label(source) else None,collected_at=collected)
        bronze.append(dict(norm,validation=reason or 'aceito', **({'synthetic_input': raw} if origin=='sintetico' else {})))
        if reason: reject[reason]+=1; continue
        seen.add(pid); silver.append(norm)
    return bronze,silver,dict(recebidos=total,aceitos=len(silver),rejeitados=sum(reject.values()),motivos=dict(reject))
def load_file(path):
    if path.suffix.lower()=='.csv':
        with path.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                for m in METRICS:
                    v=row.get(m); row[m]=None if v in ('',None) else int(v) if re.fullmatch(r'-?\d+',v) else v
                row['hashtags']=(row.get('hashtags') or '').split(',') if row.get('hashtags') else []
                yield row
    else:
        with path.open(encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try: yield json.loads(line)
                    except ValueError: yield None

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--origem',choices=ORIGINS,required=True); p.add_argument('--arquivo',type=Path); p.add_argument('--bluesky',action='store_true'); p.add_argument('--inicio',type=dt.date.fromisoformat,required=True); p.add_argument('--fim',type=dt.date.fromisoformat,required=True); p.add_argument('--lote',required=True); p.add_argument('--paginas',type=int,choices=(1,2,3),default=1); p.add_argument('--limite',type=int,choices=(10,25,50,100),default=50); p.add_argument('--procedencia',required=True,help='Referência documental não sensível da fonte e autorização'); a=p.parse_args()
    if bool(a.arquivo)==a.bluesky or (a.bluesky and a.origem!='real_api'): p.error('Escolha arquivo ou Bluesky com origem real_api')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',a.lote) or a.inicio>a.fim or a.fim>dt.datetime.now(UTC).date(): p.error('lote/período inválido')
    secret=os.environ.get('PSEUDONYM_KEY',''); key=secret.encode() if a.origem!='sintetico' else b'demo-only-not-a-real-secret'
    if a.origem!='sintetico' and len(key)<32: p.error('Defina PSEUDONYM_KEY localmente com pelo menos 32 caracteres')
    start=dt.datetime.combine(a.inicio,dt.time(),UTC); end=dt.datetime.combine(a.fim+dt.timedelta(days=1),dt.time(),UTC); now=dt.datetime.now(UTC).isoformat(); logs=[]
    if a.bluesky:
        rows=[]
        for q in QUERIES:
            posts,pages,error=fetch(q,start,end,a.paginas,a.limite); logs.append(dict(busca=q,paginas=pages,erro=error,retornados=len(posts))); rows.extend(map(bsky_adapter,posts))
            if error: break
            time.sleep(.75)
    else: rows=load_file(a.arquivo)
    bronze,silver,quality=process(rows,a.origem,start,end,key,now)
    out=Path('local/lotes')/a.origem/a.lote; out.mkdir(parents=True,exist_ok=False)
    for folder in ('bronze','silver'): (out/folder).mkdir()
    with (out/'bronze/posts.jsonl').open('x',encoding='utf-8') as f:
        for row in bronze: f.write(json.dumps(row,ensure_ascii=False)+'\n')
    with (out/'silver/posts.tsv').open('x',encoding='utf-8',newline='') as f:
        for row in silver: f.write('\t'.join('\\N' if row[c] is None else str(row[c]) for c in COLS)+'\n')
    manifest=dict(quality=quality,origin=a.origem,source_note=a.procedencia,created_at=now,start=str(a.inicio),end=str(a.fim),api_logs=logs,partial=any(x['erro'] for x in logs),input_sha256=hashlib.sha256(a.arquivo.read_bytes()).hexdigest() if a.arquivo else None,bronze_sha256=hashlib.sha256((out/'bronze/posts.jsonl').read_bytes()).hexdigest(),silver_sha256=hashlib.sha256((out/'silver/posts.tsv').read_bytes()).hexdigest())
    (out/'qualidade.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8'); print(out,quality)
    if not silver or manifest['partial']: raise SystemExit(2)
if __name__=='__main__': main()
