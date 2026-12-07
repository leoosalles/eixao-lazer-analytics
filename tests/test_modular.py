import unittest, datetime as dt, copy
from scripts.gerar_sinteticos import generate, fixtures
from scripts.ingestao import process, bsky_adapter
class TestModular(unittest.TestCase):
    def setUp(self):
        self.start=dt.datetime(2026,9,1,tzinfo=dt.timezone.utc); self.end=dt.datetime(2026,9,5,tzinfo=dt.timezone.utc)
        self.rows=generate(100,42,self.start.date(),self.end.date()-dt.timedelta(days=1))
    def run_rows(self,rows): return process(rows,'sintetico',self.start,self.end,b'test','2026-12-07T03:00:00Z')
    def test_reproducible(self):
        self.assertEqual(self.rows,generate(100,42,self.start.date(),self.end.date()-dt.timedelta(days=1)))
        self.assertNotEqual(self.rows,generate(100,43,self.start.date(),self.end.date()-dt.timedelta(days=1)))
    def test_valid(self):
        b,s,q=self.run_rows(self.rows); self.assertEqual(q['aceitos'],100); self.assertEqual(q['rejeitados'],0); self.assertEqual(len({r['post_key'] for r in s}),100)
        self.assertNotIn('text',b[0]); self.assertNotIn('author_id',s[0]); self.assertTrue(any(r['likes'] is None for r in s))
    def test_fixtures(self):
        b,s,q=self.run_rows(fixtures(self.rows)); self.assertEqual(q['aceitos'],2); self.assertEqual(q['rejeitados'],8); self.assertEqual(q['motivos']['duplicado'],1); self.assertEqual(q['motivos']['metrica_invalida'],2); self.assertEqual(q['recebidos'],len(s)+q['rejeitados']); self.assertIn('esporte',s[-1]['themes']); self.assertIn('vestuario_acessorios',s[-1]['themes'])
    def test_mixed(self):
        row=copy.deepcopy(self.rows[0]); row['origin']='real_api'
        with self.assertRaises(ValueError): self.run_rows([row])
    def test_adapter(self):
        r=bsky_adapter({'uri':'at://fake/post/1','record':{'text':'Eixão do Lazer','createdAt':'2026-09-02T00:00:00Z'},'likeCount':0}); self.assertEqual(r['likes'],0); self.assertIsNone(r['comments']); self.assertEqual(r['origin'],'real_api')
    def test_counts(self):
        _,s,q=self.run_rows(self.rows); from collections import Counter
        self.assertEqual(sum(Counter(r['day_utc'] for r in s).values()),q['aceitos']); self.assertGreaterEqual(sum(len(r['themes'].split(',')) for r in s),q['aceitos'])
if __name__=='__main__': unittest.main()
