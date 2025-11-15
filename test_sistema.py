import unittest
from sistema_bancario import (
    CuentaAhorro,
    CuentaCorriente,
    CuentaInversion,
    procesar_cuentas,
)


class TestSistemaBancario(unittest.TestCase):

    def test_creacion_cuenta_ahorro(self):
        c = CuentaAhorro("001", 1000)
        self.assertEqual(c.numero, "001")
        self.assertEqual(c.saldo, 1000)

    def test_interes_cuenta_ahorro(self):
        c = CuentaAhorro("001", 1000)
        c.calcular_interes()
        self.assertAlmostEqual(c.saldo, 1020)

    def test_comision_cuenta_corriente(self):
        c = CuentaCorriente("002", 1000, 500, 100)
        c.aplicar_comision()
        self.assertEqual(c.saldo, 900)

    def test_sobregiro_valido(self):
        c = CuentaCorriente("002", 1000, 500, 0)
        self.assertTrue(c.retirar(1300))  # dentro del sobregiro
        self.assertEqual(c.saldo, -300)

    def test_sobregiro_excedido(self):
        c = CuentaCorriente("002", 1000, 500, 0)
        self.assertFalse(c.retirar(2000))  # supera el sobregiro permitido

    def test_rendimiento_inversion(self):
        c = CuentaInversion("003", 1000, 0.10)
        c.calcular_interes()
        self.assertEqual(c.saldo, 1100)

    def test_transferencia(self):
        a = CuentaAhorro("001", 500)
        b = CuentaAhorro("002", 0)

        # Transferencia manual con monto
        monto = 200
        a.retirar(monto)
        b.depositar(monto)

        self.assertEqual(a.saldo, 300)
        self.assertEqual(b.saldo, 200)

    def test_operador_mayor_que(self):
        a = CuentaAhorro("001", 1000)
        b = CuentaAhorro("002", 500)
        self.assertTrue(a > b)

    def test_procesamiento_polimorfico(self):
        a = CuentaAhorro("001", 1000)
        b = CuentaCorriente("002", 1000, 100, 50)
        c = CuentaInversion("003", 1000, 0.10)

        procesar_cuentas([a, b, c])

        # Ahorro → interés 2%
        self.assertAlmostEqual(a.saldo, 1020)

        # Corriente → -comisión 50
        self.assertEqual(b.saldo, 950)

        # Inversión → +10%
        self.assertEqual(c.saldo, 1100)


if __name__ == "__main__":
    unittest.main()
