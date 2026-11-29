import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funcional"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "multiparadigma"))
import metricas as fn
from app import MotorLogico, DATOS

class TestFuncional(unittest.TestCase):
    def setUp(self): self.t = fn.cargar(DATOS)
    def test_horas(self): self.assertEqual(fn.horas(self.t[0]), 2.5)
    def test_abierto_sin_horas(self): self.assertIsNone(fn.horas(self.t[-1]))
    def test_inmutable(self):
        with self.assertRaises(Exception): self.t[0].usuarios = 0
    def test_usuarios(self): self.assertEqual(fn.usuarios_afectados(self.t), 85)
    def test_componer(self): self.assertEqual(fn.componer(lambda x: x+1, lambda x: x*2)(3), 7)

class TestLogico(unittest.TestCase):
    m = MotorLogico()
    def test_p1(self): self.assertEqual(self.m.prioridad("T001"), "p1")
    def test_p4(self): self.assertEqual(self.m.prioridad("T002"), "p4")
    def test_escala(self): self.assertEqual(self.m.escalamiento("T001"), "nivel3_y_jefatura")
    def test_cascada(self): self.assertEqual(self.m.cascada("erp"), ["erp", "red"])
    def test_reincidencia(self): self.assertTrue(any("repuestos-impresora-4" in r for r in self.m.reincidencias()))

if __name__ == "__main__": unittest.main()
