import datetime as dt
import unittest
from unittest.mock import patch
import urllib.error
from scripts.diagnostico_cobertura import classify, summarize, fetch

class TestCoverage(unittest.TestCase):
    def test_context(self):
        self.assertEqual(classify('Eixão do Lazer e corrida')[0], 'direto')
        self.assertEqual(classify('#EixaodoLazer')[0], 'direto')
        self.assertEqual(classify('Brasília política')[0], 'nao_confirmado')
        self.assertEqual(classify('Eixão em Brasília: ciclismo')[0], 'eixao_contextual')
        self.assertEqual(classify('Brasília: feira de cultura')[0], 'brasilia_tematico')
    def test_count(self):
        start = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        end = dt.datetime(2026, 1, 3, tzinfo=dt.timezone.utc)
        p = {'uri':'at://did:example:fake/app.bsky.feed.post/1', 'record':{'text':'Eixão do Lazer', 'createdAt':'2026-01-02T00:00:00Z', 'langs':['pt']}, 'likeCount':0}
        r = summarize([p,p,{'uri':'invalid'},dict(p,uri='at://fake/2',record={'text':'Brasília','createdAt':'invalid'})],start,end)
        self.assertEqual(r['retornados'], 4)
        self.assertEqual(r['unicos_validos'], 1)
        self.assertEqual(r['rejeicoes']['duplicado'],1)
        self.assertEqual(r['metricas_disponiveis_em_candidatos'], {'likeCount':1})
        self.assertNotIn('uri',str(r))
    def test_http_error(self):
        now = dt.datetime.now(dt.timezone.utc)
        with patch('urllib.request.urlopen',side_effect=urllib.error.HTTPError('https://example.invalid',429,'limit',{},None)):
            self.assertEqual(fetch('teste',now,now,1,10),([],0,'HTTP_429'))
    def test_date_offset(self):
        start = dt.datetime(2026,1,1,tzinfo=dt.timezone.utc)
        end = start + dt.timedelta(days=1)
        p = {'uri':'at://fake/1','record':{'text':'Eixão do Lazer','createdAt':'2025-12-31T22:00:00-03:00'}}
        self.assertEqual(summarize([p],start,end)['primeira_data_candidata_utc'],'2026-01-01')

if __name__ == '__main__': unittest.main()
