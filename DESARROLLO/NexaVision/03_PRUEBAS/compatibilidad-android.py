import unittest, xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'01_CODIGO_FUENTE/Android/android'
manifest=ET.parse(root/'AndroidManifest.xml').getroot()
sdk=manifest.find('uses-sdk')
ns='{http://schemas.android.com/apk/res/android}'
minimum=int(sdk.get(ns+'minSdkVersion'))
target=int(sdk.get(ns+'targetSdkVersion'))
class AndroidConfig(unittest.TestCase):
    def test_minimum(self):self.assertEqual(minimum,29)
    def test_old_versions(self):
        for api in (23,24,25,26,27,28):self.assertLess(api,minimum)
    def test_android_10_to_16(self):
        for api in range(29,37):self.assertGreaterEqual(api,minimum)
    def test_no_maximum(self):self.assertIsNone(sdk.get(ns+'maxSdkVersion'))
    def test_target(self):self.assertGreaterEqual(target,35)
    def test_build_minimum_matches(self):self.assertIn('--min-api 29',(root/'build.sh').read_text())
    def test_signing_key_persistent(self):
        s=(root/'build.sh').read_text();self.assertIn('NEXAVISION_KEYSTORE',s);self.assertNotIn('keytool -genkeypair',s)
if __name__=='__main__':unittest.main(verbosity=2)
