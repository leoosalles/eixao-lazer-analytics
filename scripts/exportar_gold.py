"""Exporta os resultados agregados do log Beeline Q01–Q06, sem recalcular consultas."""
import argparse
import csv
import hashlib
import json
import math
import re
import tempfile
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

SCHEMAS = {
    'Q01': ('theme', 'posts'), 'Q02': ('day_utc', 'posts'),
    'Q03': ('tag', 'posts'), 'Q04': ('scope', 'posts'),
    'Q05': ('day_utc', 'posts'), 'Q06': ('theme', 'n_com_curtidas', 'media_curtidas'),
}
MARKER = re.compile(r'^\d+: jdbc:hive2:.*?>\s*--\s*(Q0[1-6])(?: opcional)?:', re.M)


def parse_log(text, db):
    if not re.search(r'Connected to: Apache Hive \(version 4\.0\.1\)', text):
        raise ValueError('Versao/conexao Hive nao reconhecida no log')
    if not re.search(r'Compiling command\([^\n]*\): USE ' + re.escape(db) + r'\s*$', text, re.M):
        raise ValueError('Banco esperado nao identificado no log')
    if re.search(r'^\s*(?:ERROR\s*:|Error:|FAILED:)|OutOfMemoryError', text, re.M):
        raise ValueError('Log contem erro de execucao')
    marks = list(MARKER.finditer(text))
    if [m.group(1) for m in marks] != list(SCHEMAS):
        raise ValueError('Esperadas exatamente Q01 a Q06 em ordem')
    result = {}
    for i, m in enumerate(marks):
        q = m.group(1)
        part = text[m.end():marks[i+1].start() if i+1 < len(marks) else len(text)]
        tables = [tuple(v.strip() for v in line.strip()[1:-1].split('|'))
                  for line in part.splitlines() if line.strip().startswith('|') and line.strip().endswith('|')]
        counts = re.findall(r'^\s*(\d+) rows? selected \(', part, re.M)
        if not tables or tables[0] != SCHEMAS[q] or len(counts) != 1 or int(counts[0]) != len(tables)-1:
            raise ValueError(f'{q}: cabecalho ou quantidade de linhas inconsistente')
        if not re.search(r'\bSUCCESS\s*$', part, re.M) or not re.search(r'Completed executing command', part):
            raise ValueError(f'{q}: conclusao de job nao comprovada')
        rows = []
        for values in tables[1:]:
            if len(values) != len(SCHEMAS[q]):
                raise ValueError(f'{q}: largura da linha invalida')
            row = dict(zip(SCHEMAS[q], values))
            for k in ('posts', 'n_com_curtidas'):
                if k in row:
                    row[k] = int(row[k])
                    if row[k] < 0: raise ValueError(f'{q}: contagem negativa')
            if 'media_curtidas' in row:
                v = row['media_curtidas']
                row['media_curtidas'] = None if v.upper() == 'NULL' else float(v)
                if row['media_curtidas'] is not None and (not math.isfinite(row['media_curtidas']) or row['media_curtidas'] < 0):
                    raise ValueError(f'{q}: media invalida')
                if (row['n_com_curtidas'] == 0) != (row['media_curtidas'] is None):
                    raise ValueError(f'{q}: denominador inconsistente')
            rows.append(row)
        key = SCHEMAS[q][0]
        if any(not r[key] or r[key].upper() == 'NULL' for r in rows) or len({r[key] for r in rows}) != len(rows):
            raise ValueError(f'{q}: chaves invalidas ou duplicadas')
        result[q] = rows
    return result


def validate(result, quality, manifest):
    if quality['origin'] != 'sintetico' or manifest['origin'] != 'sintetico' or quality['partial']:
        raise ValueError('Este exportador foi validado apenas para lote sintetico completo')
    start, end = date.fromisoformat(manifest['start']), date.fromisoformat(manifest['end'])
    if start > end or (quality['start'], quality['end']) != (manifest['start'], manifest['end']):
        raise ValueError('Intervalos inconsistentes')
    n = quality['quality']['aceitos']
    if n <= 0 or quality['quality']['recebidos'] != n + quality['quality']['rejeitados'] or manifest['n'] != quality['quality']['recebidos']:
        raise ValueError('Contagens de qualidade inconsistentes')
    for q in ('Q02', 'Q04'):
        if sum(r['posts'] for r in result[q]) != n:
            raise ValueError(f'{q}: total difere do lote')
    themes = {r['theme']: r['posts'] for r in result['Q01']}
    if any(v > n for v in themes.values()) or any(r['posts'] > n for r in result['Q03']):
        raise ValueError('Contagem por categoria/hashtag acima do lote')
    daily = {r['day_utc']: r['posts'] for r in result['Q02']}
    for r in result['Q02'] + result['Q05']:
        if not start <= date.fromisoformat(r['day_utc']) <= end:
            raise ValueError('Data fora do intervalo')
    if any(r['posts'] > daily.get(r['day_utc'], 0) for r in result['Q05']) or sum(r['posts'] for r in result['Q05']) != themes.get('vestuario_acessorios', 0):
        raise ValueError('Q05 inconsistente com Q01/Q02')
    if {r['theme'] for r in result['Q06']} != set(themes) or any(r['n_com_curtidas'] > themes[r['theme']] for r in result['Q06']):
        raise ValueError('Q06 inconsistente com Q01')
    return n


def export(log, quality_path, manifest_path, out):
    log, quality_path, manifest_path, out = map(Path, (log, quality_path, manifest_path, out))
    if out.exists(): raise FileExistsError(f'{out} ja existe; preserve-o e escolha outro destino')
    raw = log.read_bytes()
    result = parse_log(raw.decode('utf-8'), 'eixao_sintetico_demo01')
    quality = json.loads(quality_path.read_text(encoding='utf-8'))
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    n = validate(result, quality, manifest)
    metadata = {'version':'0.3.0', 'origin':'sintetico', 'lot':'demo01', 'database':'eixao_sintetico_demo01',
                'start':manifest['start'], 'end':manifest['end'], 'seed':manifest['seed'], 'total':n,
                'quality':quality['quality'], 'method':'exportacao de resultados Beeline existentes; sem recalculo Hive',
                'log_name':log.name, 'log_sha256':hashlib.sha256(raw).hexdigest(),
                'exported_at':datetime.now(timezone.utc).isoformat(),
                'query_rows':{q:len(rows) for q,rows in result.items()},
                'jobs_success':len(re.findall(r'\bSUCCESS\s*$',raw.decode('utf-8'),re.M)),
                'source_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (quality_path,manifest_path)}}
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix='.gold-', dir=out.parent))
    try:
        for q, rows in result.items():
            with (temp/f'{q.lower()}.csv').open('w',newline='',encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=SCHEMAS[q]); writer.writeheader(); writer.writerows(rows)
        (temp/'indicadores.json').write_text(json.dumps({'metadata':metadata,'queries':result},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if out.exists(): raise FileExistsError(out)
        temp.rename(out)
    finally:
        if temp.exists(): shutil.rmtree(temp)
    return metadata


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--log',required=True,type=Path)
    p.add_argument('--qualidade',type=Path,default=Path('local/lotes/sintetico/demo01/qualidade.json'))
    p.add_argument('--manifesto',type=Path,default=Path('local/sintetico/demo01/manifesto.json'))
    p.add_argument('--saida',type=Path,default=Path('local/gold/sintetico/demo01'))
    a=p.parse_args()
    try: print(json.dumps(export(a.log,a.qualidade,a.manifesto,a.saida),ensure_ascii=False,indent=2))
    except (ValueError,OSError,KeyError,TypeError) as e: p.exit(2,f'Exportacao interrompida: {e}\n')

if __name__ == '__main__': main()
