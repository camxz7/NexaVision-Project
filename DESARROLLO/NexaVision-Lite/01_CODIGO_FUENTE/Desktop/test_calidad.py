import unittest
from calidad import visible,valid_hand,valid_gesture
class Quality(unittest.TestCase):
 def test_points(self):
  for p,expected in [([0,1,1],True),([.5,.5,.5],False),([float('nan'),.5,1],False),([.5,2,1],False),([.5,.5],False),([.5,.5,2],False)]:
   with self.subTest(p=p): self.assertEqual(visible(p),expected)
 def test_hand(self):
  for i in (0,5,9,13,17):
   with self.subTest(i=i):
    p=[[.5,.5,1] for _ in range(21)];p[i][2]=0;self.assertFalse(valid_hand(p))
 def test_gesture(self):
  p=[[.5,.5,1] for _ in range(21)]
  for name,score,expected in [('Victory',.9,'Victory'),('Victory',.74,''),('None',.99,''),('Open_Palm',1,'Open_Palm'),('Closed_Fist',float('nan'),''),('Pointing_Up',1.1,'')]:
   with self.subTest(name=name,score=score): self.assertEqual(valid_gesture(p,name,score),expected)
