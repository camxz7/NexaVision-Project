import json
import os
import subprocess
import sys
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import monitor
from sensores.enlace import windows, dbm, current, Meter, sample

class Enlace(unittest.TestCase):
    def test_windows_es(self):
        self.assertEqual(windows("Nombre : Wi-Fi\r\n Señal : 86%")['value'],86)
    def test_windows_en(self):
        self.assertEqual(windows("State : connected\nSignal : 45 %")['value'],45)
    def test_windows_encoding(self):
        self.assertEqual(windows("Se�al : 61%")['value'],61)
    def test_no_ids(self):
        info=windows("SSID : privada\nBSSID : 01:02:03:04:05:06\nSeñal : 45%")
        self.assertNotIn('privada',str(info))
        self.assertNotIn('01:02',str(info))
    def test_ethernet(self):
        self.assertIsNone(windows('There is no wireless interface on the system.')['value'])
    def test_disconnect(self):
        self.assertIsNone(windows('State : disconnected\nSignal: 0%')['value'])
    def test_permission_denied(self):
        self.assertIn('restringió',windows('Se necesita permiso de ubicación')['state'])
    def test_invalid(self):
        for data in ['Signal : 120%','noise','SSID : Señal: 90%','Signal : 65','']:
            self.assertIsNone(windows(data)['value'])
    def test_two_adapters(self):
        self.assertIsNone(windows('Signal: 21%\nSignal: 91%')['value'])
    def test_linux(self):
        cmd=Mock(side_effect=[(0,'phy#0\n Interface wlp2s0'),(0,'Connected to aabbcc\n signal: -61 dBm')])
        self.assertEqual(current('Linux',cmd),sample('Enlace activo',-61,'dBm'))
        cmd.assert_called_with(['iw','dev','wlp2s0','link'])
    def test_linux_disconnected(self):
        self.assertIsNone(dbm('Not connected.')['value'])
    def test_mac(self):
        self.assertEqual(current('Darwin',Mock(return_value=(0,'-63\n')))['value'],-63)
        self.assertIsNone(current('Darwin',Mock(return_value=(0,'0')))['value'])
    def test_missing(self):
        self.assertIn('Falta',current('Linux',Mock(side_effect=FileNotFoundError))['state'])
    def test_timeout(self):
        self.assertIsNone(current('Windows',Mock(side_effect=subprocess.TimeoutExpired('netsh',4)))['value'])
    def test_refresh(self):
        meter=Meter(Mock(side_effect=[windows('Signal: 64%'),windows('disconnected'),windows('Signal: 79%')]))
        with patch('sensores.enlace.time.monotonic',side_effect=[0,0,.3,1.2,1.2,2.8,2.8]):
            self.assertEqual([meter.read()['value'] for _ in range(4)],[64,64,None,79])
    def test_ble_gap(self):
        h=monitor.Pulsera()
        self.assertFalse(h.feed(b'bad',0))
        self.assertTrue(h.feed(bytes(6),1))
        self.assertEqual(h.status(3),'Sin datos recientes')
    def test_demo_gap(self):
        self.assertIsNone(monitor.demo(20)['wifi']['value'])
        self.assertIsNotNone(monitor.demo(24)['wifi']['value'])

class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=monitor.make_server(monitor.Inputs())
        cls.server.inputs.meter=Meter(lambda: windows('Señal : 82%'))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(2)
    def request(self,path,**extra):
        c=HTTPConnection(self.server.addr,timeout=4)
        try:
            c.request('GET',path,headers={'X-Puente':self.server.token,**extra})
            r=c.getresponse()
            return r.status,r.read()
        finally:
            c.close()
    def test_api(self):
        self.assertEqual(json.loads(self.request('/muestra')[1])['wifi']['value'],82)
    def test_cross_origin(self):
        self.assertEqual(self.request('/muestra',Origin='https://example.org')[0],403)
    def test_token(self):
        self.assertEqual(self.request('/muestra',**{'X-Puente':'bad'})[0],403)
    def test_host(self):
        self.assertEqual(self.request('/muestra',Host='example.org')[0],403)
    def test_read_only(self):
        self.assertEqual(self.request('/../monitor.py')[0],404)
    def test_demo_bounds(self):
        self.assertEqual(self.request('/demo',**{'X-Step':'-2'})[0],400)
    def test_mode(self):
        a=self.request('/demo',**{'X-Step':'11'})
        self.assertEqual(json.loads(a[1])['mode'],'demo')
        self.assertEqual(json.loads(self.request('/muestra')[1])['mode'],'local')

if __name__=='__main__':
    unittest.main(verbosity=2)
