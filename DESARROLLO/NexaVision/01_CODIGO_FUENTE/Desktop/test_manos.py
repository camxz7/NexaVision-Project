import unittest
from types import SimpleNamespace
from manos import format_hands

class TestManos(unittest.TestCase):
    def test_sin_manos(self):
        self.assertEqual(format_hands([], [], list), [])
    def test_gesto_reconocido(self):
        g = SimpleNamespace(category_name="Open_Palm", score=.9)
        self.assertEqual(format_hands([[1]], [[g]], list), [{"p": [1], "name": "Open_Palm", "score": .9}])
    def test_sin_gesto_conserva_mano(self):
        self.assertEqual(format_hands([[1]], [[]], list)[0]["p"], [1])
        self.assertEqual(format_hands([[1]], [[]], list)[0]["name"], "")
    def test_falta_lista_de_gestos(self):
        self.assertEqual(len(format_hands([[1], [2]], [], list)), 2)
    def test_segunda_mano_sin_clasificacion(self):
        g = SimpleNamespace(category_name="Closed_Fist", score=.8)
        hands = format_hands([[1], [2]], [[g]], list)
        self.assertEqual([x["name"] for x in hands], ["Closed_Fist", ""])
    def test_gestos_extra_se_ignoran(self):
        self.assertEqual(format_hands([], [[]], list), [])

if __name__ == "__main__":
    unittest.main()
