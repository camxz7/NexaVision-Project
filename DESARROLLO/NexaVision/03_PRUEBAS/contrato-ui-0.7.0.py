from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import re, unittest, subprocess, sys, os
from urllib.request import urlopen
from urllib.error import HTTPError
root=Path(__file__).resolve().parents[1]
web=root/'01_CODIGO_FUENTE/Desktop/web'
inst=Path(os.environ.get('NEXAVISION_INSTALLERS',root/'INSTALADORES'))
class Scan(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.attrs={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id']);self.attrs[a['id']]=(tag,a)
html=(web/'index.html').read_text()
scan=Scan();scan.feed(html)
class UI(unittest.TestCase):
    def test_ids_unicos(self):self.assertTrue(all(x==1 for x in Counter(scan.ids).values()))
    def test_contrato_js(self):
        ids=set(re.findall(r"\$\('([^']+)'\)",(web/'app.js').read_text()))
        self.assertFalse(ids-set(scan.ids))
    def test_fuentes(self):
        for key in ('camera','share','file','stop','reset'):self.assertEqual(scan.attrs[key][0],'button')
    def test_estado_inicial(self):
        for key in ('stop','reset'):self.assertIn('disabled',scan.attrs[key][1])
        for key in ('palmas','facial','lines'):self.assertIn('checked',scan.attrs[key][1])
    def test_modulos(self):
        for key in ('dedos','palmas','facial','brazos','cuerpo','fast','zoom','extended','lines'):
            self.assertEqual(scan.attrs[key][1]['type'],'checkbox')
    def test_navegacion(self):
        for anchor in re.findall(r'href="#([^"]+)"',html):self.assertIn(anchor,scan.ids)
    def test_resultados(self):
        for key in ('body','hands','face','motion','detalle','secondary','hint'):self.assertIn(key,scan.ids)
    def test_escalas(self):self.assertIn('width=device-width',html)
    def test_copias(self):
        for other in (root/'01_CODIGO_FUENTE/Android/web',inst/'macOS/NexaVision.app/Contents/Resources/web'):
            for f in ('index.html','style.css','app.js','performance.mjs'):self.assertEqual((web/f).read_bytes(),(other/f).read_bytes())
    def test_http(self):
        with subprocess.Popen([sys.executable,str(web.parent/'puente.py'),'--no-browser'],stdout=subprocess.PIPE,text=True) as proc:
            try:
                url=re.search(r'http://127\.0\.0\.1:\d+',proc.stdout.readline()).group()
                for f in ('index.html','style.css','app.js','performance.mjs','models/gesture_recognizer.task','models/pose_landmarker_lite.task','models/face_landmarker.task','wasm/vision_wasm_internal.wasm'):
                    with urlopen(url+'/'+f,timeout=10) as r:self.assertEqual(r.read(),(web/f).read_bytes())
                with self.assertRaises(HTTPError) as ctx:urlopen(url+'/no-existe')
                self.assertEqual(ctx.exception.code,404)
            finally:proc.terminate();proc.wait()
if __name__=='__main__':unittest.main(verbosity=2)
