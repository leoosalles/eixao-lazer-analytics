import json
import tempfile
import unittest
from pathlib import Path
from scripts.dashboard_model import load_gold, temporal_view


class DashboardModelTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'indicadores.json'
        self.data={'metadata':{'origin':'sintetico','total':2,'start':'2026-01-01','end':'2026-02-01',
             'quality':{'recebidos':2,'aceitos':2,'rejeitados':0}},'queries':{
             'Q01':[{'theme':'vestuario_acessorios','posts':1},{'theme':'esporte','posts':2}],
             'Q02':[{'day_utc':'2026-01-01','posts':1},{'day_utc':'2026-02-01','posts':1}],
             'Q03':[{'tag':'teste','posts':1}], 'Q04':[{'scope':'direto','posts':2}],
             'Q05':[{'day_utc':'2026-02-01','posts':1}],
             'Q06':[{'theme':'vestuario_acessorios','n_com_curtidas':0,'media_curtidas':None},{'theme':'esporte','n_com_curtidas':2,'media_curtidas':3.5}]}}
    def load(self):
        self.path.write_text(json.dumps(self.data),encoding='utf-8')
        return load_gold(self.path)
    def test_totals_and_zero_fill(self):
        v=self.load(); self.assertEqual(v['commercial'],1); self.assertEqual(v['acceptance'],100)
        self.assertEqual(len(v['series']),32); self.assertEqual(v['series'].iloc[1].sum(),0)
        self.assertEqual(temporal_view(v['series'],'Mensal')['Publicações'].tolist(),[1,1])
    def test_null_mean(self):
        import pandas as pd
        self.assertTrue(pd.isna(self.load()['likes']['Média de curtidas'].iloc[0]))
    def test_wrong_origin(self):
        self.data['metadata']['origin']='real'
        with self.assertRaises(ValueError): self.load()
    def test_inconsistent_total(self):
        self.data['queries']['Q02'][0]['posts']=9
        with self.assertRaises(ValueError): self.load()
    def test_empty_commercial(self):
        self.data['queries']['Q05']=[]; self.data['queries']['Q01'][0]['posts']=0
        self.assertEqual(self.load()['commercial'],0)
