import unittest
import json
import numpy as np
from wifi import Sensor
from detector import Alerta,Detector,en_zona

class Pruebas(unittest.TestCase):
    def test_zone(self):
        self.assertTrue(en_zona([30,0,20,60],(20,40,30,30)))
        self.assertFalse(en_zona([70,0,20,60],(20,40,30,30)))

    def test_confirmation(self):
        a=Alerta()
        for _ in range(2):
            self.assertEqual(a.update({'Persona'}),[])
        self.assertEqual(a.update({'Persona'}),['Persona'])
        for _ in range(10):
            self.assertEqual(a.update({'Persona'}),[])
        for _ in range(6):
            a.update(set())
        self.assertFalse(a.active)

    def test_interruption(self):
        a=Alerta()
        for _ in range(8):
            a.update({'Animal'})
            a.update(set())
        self.assertFalse(a.active)

    def test_no_signal(self):
        d=Detector()
        for size in [(200,300),(400,100),(400,400)]:
            for value in (0,128,255):
                self.assertEqual(d.detect(np.full((*size,3),value,np.uint8)),[])

    def test_csi(self):
        s=Sensor()
        for bad in ['','garbage','CSI_DATA,1','CSI_DATA,0,32,0,"[null]"']:
            self.assertFalse(s.feed(bad))
        def send(data):
            self.assertTrue(s.feed('CSI_DATA,0,64,0,"'+json.dumps(data)+'"'))
        for _ in range(102):
            send([10,0]*32)
        self.assertEqual(s.status(),'CSI estable')
        for _ in range(2):
            send([10,0,40,0]*16)
            send([10,0]*32)
        self.assertTrue(s.status().startswith('Cambio'))
        s.last-=4
        self.assertEqual(s.status(),'Sin datos CSI')

if __name__=='__main__':
    unittest.main()
