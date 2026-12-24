from pathlib import Path
import unittest,zipfile,re,struct,os
root=Path(__file__).resolve().parents[1];web=root/'01_CODIGO_FUENTE/Desktop/web'
inst=Path(os.environ.get('NEXAVISION_INSTALLERS',root/'INSTALADORES'))
html=(web/'index.html').read_text();css=(web/'style.css').read_text();js=(web/'app.js').read_text()
class MobileLayout(unittest.TestCase):
 def test_logo_inline(self):self.assertEqual(html.count('<svg class="logo"'),2);self.assertNotIn('<img src="puente.svg"',html)
 def test_safe_area(self):self.assertIn('viewport-fit=cover',html);self.assertIn('max(34px,env(safe-area-inset-top))',css);self.assertIn("classList.add('native')",js)
 def test_stage_independent(self):self.assertIn('height:clamp(290px,48vh,470px)',css);self.assertIn('object-fit:contain',css);self.assertIn('position:absolute;inset:0;width:100%;height:100%',css)
 def test_scroll_without_crop(self):self.assertIn('touch-action:pan-y',css);self.assertIn('if(source&&cropping',js)
 def test_explicit_crop(self):self.assertIn('id="crop-toggle"',html);self.assertIn('aria-pressed="false"',html);self.assertIn('cropMode(false)',js)
 def test_reset(self):self.assertIn('id="reset-view"',html);self.assertIn("$('reset').onclick=$('reset-view').onclick=resetCrop",js)
 def test_android_mime_source(self):self.assertIn('image/svg+xml',(root/'01_CODIGO_FUENTE/Android/android/Main.java').read_text())
 def test_apk_stored_alignment(self):
  p=inst/'Android/NexaVision-Lite-Android-0.7.0-prueba.apk'
  with zipfile.ZipFile(p) as z,p.open('rb') as f:
   for i in z.infolist():
    if i.compress_type==0:
     f.seek(i.header_offset+26);n,e=struct.unpack('<HH',f.read(4));self.assertEqual((i.header_offset+30+n+e)%4,0)
 def test_apk_version(self):
  with zipfile.ZipFile(inst/'Android/NexaVision-Lite-Android-0.7.0-prueba.apk') as z:
   d=z.read('AndroidManifest.xml');self.assertIn('0.7.0'.encode('utf-16le'),d)
   p=8;res=[];values={}
   while p<len(d):
    typ,h,n=struct.unpack_from('<HHI',d,p)
    if typ==0x180:res=list(struct.unpack_from('<'+'I'*((n-h)//4),d,p+h))
    if typ==0x102:
     _,_,start,size,count=struct.unpack_from('<IIHHH',d,p+16)
     for i in range(count):
      _,idx,_,_,_,t,v=struct.unpack_from('<IIIHBBI',d,p+16+start+i*size)
      if idx<len(res):values[res[idx]]=v
    p+=n
   self.assertEqual(values[0x0101021b],12);self.assertEqual(values[0x0101020c],29)
if __name__=='__main__':unittest.main(verbosity=2)
