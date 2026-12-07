"""Gerador demonstrativo, sem pessoas ou contas reais. Python >=3.9."""
import argparse, copy, datetime as dt, json, random
from pathlib import Path
VERSION='0.2.0'
UTC=dt.timezone.utc
TOPICS=[('esporte','Corrida e caminhada', ['corrida','caminhada']),('esporte','Ciclismo e pedal',['ciclismo','pedal']),('lazer_cultura','Lazer e convivência',['lazer','convivencia']),('lazer_cultura','Feira de cultura e eventos',['feira','cultura']),('vestuario_acessorios','Camisetas e vestuário esportivo',['camisetas','vestuario']),('vestuario_acessorios','Bonés, viseiras e acessórios',['bones','acessorios'])]
def generate(n, seed, start, end):
    if n<1 or end<start: raise ValueError('Quantidade ou período inválido')
    r=random.Random(seed); rows=[]
    seconds=((end-start).days+1)*86400
    base=dt.datetime.combine(start,dt.time(),UTC)
    for i in range(n):
        _, phrase, tags=r.choice(TOPICS)
        context=r.choice(['Eixão do Lazer','Eixão em Brasília','Brasília'])
        text=f'{context}: {phrase}. #'+ ' #'.join(tags)
        if r.random()<0.2: text+=' — feira e caminhada!'
        metrics=[None if r.random()<0.1 else r.randint(0,m) for m in (50,15,10)]
        rows.append(dict(post_id=f'sim-{seed}-{i:08d}',author_id=f'sim-autor-{r.randrange(max(1,n//4)):06d}',created_at=(base+dt.timedelta(seconds=r.randrange(seconds))).isoformat(),platform='rede_social_simulada',text=text,hashtags=tags,lang='pt',likes=metrics[0],comments=metrics[1],shares=metrics[2],origin='sintetico',source='gerador:'+VERSION))
    return rows

def fixtures(rows):
    base=rows[0]; out=[copy.deepcopy(base),copy.deepcopy(base)]
    for idx,(field,value) in enumerate([('text',None),('created_at','data-invalida'),('likes',-1),('comments','dez'),('text','Assunto sem relação'),('hashtags',42),('text','Eixão do Lazer: corrida e boné! #Corrida #Boné')]):
        row=copy.deepcopy(base); row.update(post_id=f'fixture-{idx}',**{field:value}); out.append(row)
    row=copy.deepcopy(base); row['post_id']='fixture-missing'; del row['created_at']; out.append(row)
    return out

def write_jsonl(path, rows):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        for row in rows: f.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--n',type=int,default=300); p.add_argument('--seed',type=int,default=42); p.add_argument('--inicio',type=dt.date.fromisoformat,required=True); p.add_argument('--fim',type=dt.date.fromisoformat,required=True); p.add_argument('--lote',default='demo01'); a=p.parse_args()
    import re
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',a.lote): p.error('lote inválido')
    rows=generate(a.n,a.seed,a.inicio,a.fim); now=dt.datetime.now(UTC).isoformat()
    if a.fim>dt.datetime.now(UTC).date(): p.error('fim futuro não permitido')
    out=Path('local/sintetico')/a.lote; out.mkdir(parents=True,exist_ok=False)
    write_jsonl(out/'posts.jsonl',rows); write_jsonl(out/'fixtures.jsonl',fixtures(rows))
    (out/'manifesto.json').write_text(json.dumps(dict(version=VERSION,generated_at=now,seed=a.seed,n=a.n,start=str(a.inicio),end=str(a.fim),origin='sintetico',distribution='temas (6 modelos), contextos (3) e segundos uniformes; sobreposição 20%; métricas nulas 10% independentes, demais uniformes 0..50/15/10; sem calibração empírica',fixtures=len(fixtures(rows))),ensure_ascii=False,indent=2),encoding='utf-8')
    print(out)
if __name__=='__main__': main()
