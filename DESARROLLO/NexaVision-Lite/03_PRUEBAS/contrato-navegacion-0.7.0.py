from pathlib import Path
from html.parser import HTMLParser
import unittest
root=Path(__file__).resolve().parents[1]
web=root/'01_CODIGO_FUENTE/Desktop/web';html=(web/'index.html').read_text();css=(web/'style.css').read_text();js=(web/'app.js').read_text()
class Scan(HTMLParser):
 def __init__(self):super().__init__();self.attrs={};self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.attrs[a['id']]=(tag,a)
  if 'data-panel' in a:self.links.append(a)
scan=Scan();scan.feed(html)
class Navigation(unittest.TestCase):
 def test_panels(self):self.assertEqual([a['data-panel'] for a in scan.links],['inicio','modulos','ajustes','ayuda'])
 def test_initial(self):
  self.assertNotIn('hidden',scan.attrs['inicio'][1])
  for k in ['modulos','ajustes','ayuda']:self.assertIn('hidden',scan.attrs[k][1])
 def test_controls(self):
  for a in scan.links:self.assertEqual(a['aria-controls'],a['data-panel'])
 def test_fixed_bottom(self):self.assertIn('.bottom-nav.navigation{position:fixed',css);self.assertIn('env(safe-area-inset-bottom)',css)
 def test_current(self):self.assertEqual([x['data-panel'] for x in scan.links if x.get('aria-current')=='page'],['inicio'])
 def test_capture_on_tab_change(self):self.assertIn("if(activePanel!=='inicio')",js);self.assertIn("if(changed){cropMode(false);refresh()",js)
 def test_stop_global(self):self.assertIn('id="stop-global"',html);self.assertIn("$('stop').onclick=$('stop-global').onclick",js)
 def test_lite_controls_hidden(self):self.assertIn('body.lite [data-full-only]{display:none!important}',css);self.assertIn('if(EDITION.lite)',js)
if __name__=='__main__':unittest.main(verbosity=2)
