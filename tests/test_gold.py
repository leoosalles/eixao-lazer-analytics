import copy
import unittest
from scripts.exportar_gold import SCHEMAS, parse_log, validate

DB='eixao_sintetico_demo01'
# Miniatura artificial exclusivamente para testes do parser, sem dados de entrada.
ROWS=[('vestuario_acessorios','1'),('2026-09-01','1'),('teste','1'),('direto','1'),('2026-09-01','1'),('vestuario_acessorios','1','2.0')]

def fixture():
    s=['Connected to: Apache Hive (version 4.0.1)',f'INFO : Compiling command(x): USE {DB}']
    for (q, fields),row in zip(SCHEMAS.items(),ROWS):
        s.extend([f'0: jdbc:hive2://localhost/default> -- {q}'+(' opcional:' if q=='Q06' else ':'), 'INFO : Stage SUCCESS','INFO : Completed executing command', '| '+' | '.join(fields)+' |','| '+' | '.join(row)+' |','1 row selected (1 seconds)'])
    return '\n'.join(s)

class GoldTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_log(fixture(),DB)['Q06'][0]['media_curtidas'],2.0)
    def test_error(self):
        with self.assertRaises(ValueError): parse_log(fixture()+'\nERROR : falha',DB)
    def test_truncated(self):
        with self.assertRaises(ValueError): parse_log(fixture().rsplit('\n',1)[0],DB)
    def test_wrong_db(self):
        with self.assertRaises(ValueError): parse_log(fixture(),'outro')
    def test_consistency(self):
        result=parse_log(fixture(),DB)
        manifest={'origin':'sintetico','start':'2026-09-01','end':'2026-09-30','n':1}
        quality={**manifest,'partial':False,'quality':{'aceitos':1,'recebidos':1,'rejeitados':0}}
        self.assertEqual(validate(result,quality,manifest),1)
        bad=copy.deepcopy(result); bad['Q05'][0]['posts']=2
        with self.assertRaises(ValueError): validate(bad,quality,manifest)
