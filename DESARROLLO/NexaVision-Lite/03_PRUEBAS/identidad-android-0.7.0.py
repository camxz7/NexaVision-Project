from pathlib import Path
import os,struct,zipfile,unittest
root=Path(__file__).resolve().parents[1]
inst=Path(os.environ.get("NEXAVISION_INSTALLERS",root/"INSTALADORES"))
apk=inst/"Android/NexaVision-Lite-Android-0.7.0-prueba.apk"
def parse():
 with zipfile.ZipFile(apk) as z:
  d=z.read("AndroidManifest.xml");res=z.read("resources.arsc")
  typ,h,size=struct.unpack_from("<HHI",d,0);assert typ==3 and size==len(d)
  i=8;strings=[];tags={}
  while i<len(d):
   t,h,s=struct.unpack_from("<HHI",d,i);assert s>=h>=8 and i+s<=len(d)
   if t==1:
    count,styles,flags,start,_=struct.unpack_from("<IIIII",d,i+8);assert not flags&0x100 and styles==0
    for j in range(count):
     o=i+start+struct.unpack_from("<I",d,i+h+j*4)[0];n=struct.unpack_from("<H",d,o)[0]
     assert o+2+n*2+2<=i+s and d[o+2+n*2:o+4+n*2]==b"\0\0"
     strings.append(d[o+2:o+2+n*2].decode("utf-16le"))
   if t==0x102:
    _,tag,start,size,count=struct.unpack_from("<IIHHH",d,i+16);a={}
    for j in range(count):
     off=i+16+start+j*size
     _,name,raw,_,_,tp,v=struct.unpack_from("<IIIHBBI",d,off)
     a[strings[name]]=strings[v] if tp==3 else v
    tags.setdefault(strings[tag],[]).append(a)
   i+=s
  assert i==len(d)
  p=struct.unpack_from("<H",res,2)[0]
  packages=[]
  while p<len(res):
   t,h,s=struct.unpack_from("<HHI",res,p);assert s>=h>=8
   if t==0x200:packages.append(res[p+12:p+268].decode("utf-16le").split("\0",1)[0])
   p+=s
  return tags,packages
class Identity(unittest.TestCase):
 def test_package(self):self.assertEqual(parse()[0]["manifest"][0]["package"],"local.nexavision.liteui")
 def test_app_label(self):self.assertEqual(parse()[0]["application"][0]["label"],"NexaVision Lite")
 def test_resource_package(self):self.assertEqual(parse()[1],["local.nexavision.liteui"])
 def test_version(self):self.assertEqual(parse()[0]["manifest"][0]["versionName"],"0.7.0");self.assertEqual(parse()[0]["manifest"][0]["versionCode"],12)
 def test_classes(self):self.assertEqual(parse()[0]["activity"][0]["name"],"local.puente.gestos.Main");self.assertEqual(parse()[0]["service"][0]["name"],"local.puente.gestos.Projection")
 def test_compatibility(self):self.assertEqual(parse()[0]["uses-sdk"][0]["minSdkVersion"],29);self.assertGreaterEqual(parse()[0]["uses-sdk"][0]["targetSdkVersion"],35)
if __name__=="__main__":unittest.main(verbosity=2)
