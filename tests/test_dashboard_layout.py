import unittest
from html.parser import HTMLParser
import base64
import xml.etree.ElementTree as ET
import pandas as pd
from scripts.dashboard_layout import bars, donut, timeline, kpis, cards, brand, sidebar_footer
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.dashboard_model import SCOPE, SERIES

NS={'s':'http://www.w3.org/2000/svg'}
class Images(HTMLParser):
    def __init__(self, html):
        super().__init__(); self.images=[]; self.tags=[]; self.feed(html)
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag=='img': self.images.append(dict(attrs))
    def svg(self, i):
        src=self.images[i]['src']; assert src.startswith('data:image/svg+xml;base64,')
        return ET.fromstring(base64.b64decode(src.split(',',1)[1],validate=True))

class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.frame=pd.DataFrame({SERIES[0]:[2,3],SERIES[1]:[1,2]},index=pd.to_datetime(['2026-09-30','2026-10-01']))
        self.scope=pd.DataFrame({'Contexto':SCOPE,'Publicações':[109,107,84]})
    def test_escaped_labels_and_null(self):
        html=bars(pd.DataFrame({'name':['<a>','b'],'value':[4,None]}),'name','value')
        self.assertIn('&lt;a&gt;',html); self.assertIn('N/D',html); self.assertNotIn('<a>',html)
    def test_donut_all_counts(self):
        html=donut(self.scope); images=Images(html)
        for value in ['109 · 36,3%','107 · 35,7%','84 · 28,0%']: self.assertIn(value,html)
        self.assertNotIn('svg',images.tags); root=images.svg(0)
        self.assertEqual(len(root.findall('s:circle',NS)),3)
        self.assertEqual(root.find('s:text',NS).text,'300')
    def test_time_daily_and_monthly(self):
        for mode,date in [('Diária','30/09/2026'),('Mensal','09/2026')]:
            images=Images(timeline(self.frame,mode)); self.assertNotIn('svg',images.tags)
            root=images.svg(0); self.assertEqual(len(root.findall('.//s:polyline',NS)),2)
            self.assertIn(date,ET.tostring(root,encoding='unicode'))
    def test_kpi_icons_are_images(self):
        html=kpis({'metadata':{'total':300},'commercial':89,'queries':list(range(6)),'acceptance':100})
        images=Images(html); self.assertNotIn('svg',images.tags); self.assertEqual(len(images.images),4)
        for i in range(4): self.assertIsNotNone(images.svg(i).find('s:g',NS))
    def test_both_charts_survive_html_only_structure(self):
        images=Images(cards({'series':self.frame,'scope':self.scope},'Diária',['time','scope']))
        self.assertNotIn('svg',images.tags); self.assertEqual(len(images.images),2)
        self.assertTrue(all(x.get('alt') for x in images.images))
        self.assertEqual(len(images.svg(0).findall('.//s:polyline',NS)),2)
        self.assertEqual(len(images.svg(1).findall('s:circle',NS)),3)

    def test_compact_brand_uses_existing_image(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp); (path/'lateral.webp').write_bytes(b'example')
            html=brand(path); images=Images(html)
            self.assertEqual(len(images.images),1)
            self.assertEqual(images.images[0]['class'],'ex-brand-art')
            self.assertEqual(base64.b64decode(images.images[0]['src'].split(',')[1]),b'example')
            self.assertIn('ex-brand-copy',html); self.assertNotIn('background-image',html)
    def test_footer_keeps_disclosure_and_repository(self):
        html=sidebar_footer()
        self.assertIn('Dados sintéticos',html)
        self.assertIn('https://github.com/leoosalles/eixao-lazer-analytics',html)
