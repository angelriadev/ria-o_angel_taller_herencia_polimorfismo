from abc import ABC, abstractmethod
from datetime import datetime
from typing import List


# ==========================================================
# SISTEMA DE LOGS
# ==========================================================

def registrar_log(mensaje: str):
    """Registra una transacción en el archivo log."""
    with open("transacciones.log", "a") as f:
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{ahora}] {mensaje}\n")


# ==========================================================
# PARSEADOR DE VALORES (soporta %)
# ==========================================================

def parsear_valor(valor: str, base: float = None) -> float:
    """
    Convierte '10%', '5%', '0.10' o '50000' a número.
    Si es porcentaje, usa el valor base (saldo inicial).
    """
    valor = valor.strip()

    if valor.endswith("%"):
        if base is None:
            raise ValueError("Se requiere un valor base para calcular porcentajes.")
        numero = float(valor[:-1]) / 100
        return base * numero

    return float(valor)


# ==========================================================
# CLASE ABSTRACTA
# ==========================================================

class CuentaBancaria(ABC):

    def __init__(self, numero: str, saldo_inicial: float):
        self.numero = numero
        self.saldo = saldo_inicial

    @abstractmethod
    def calcular_interes(self):
        pass

    @abstractmethod
    def aplicar_comision(self):
        pass

    def depositar(self, monto: float):
        self.saldo += monto
        registrar_log(f"Depósito en cuenta {self.numero}: +${monto}")

    def retirar(self, monto: float):
        if self.saldo >= monto:
            self.saldo -= monto
            registrar_log(f"Retiro en cuenta {self.numero}: -${monto}")
            return True
        return False

    # ==========================================================
    # OPERADOR +  → TRANSFERENCIAS
    # ==========================================================
    def __add__(self, otra):
        """Transfiere todo el dinero de self a otra cuenta."""
        monto = self.saldo
        otra.saldo += monto
        self.saldo = 0
        registrar_log(f"Transferencia: {self.numero} -> {otra.numero} por ${monto}")

        return otra

    # ==========================================================
    # OPERADOR > COMPARAR SALDOS
    # ==========================================================
    def __gt__(self, otra):
        return self.saldo > otra.saldo

    # ==========================================================
    # REPRESENTACIÓN DE TEXTO
    # ==========================================================
    def __str__(self):
        return f"{self.__class__.__name__}-{self.numero}: Saldo ${self.saldo:,.0f}"


# ==========================================================
# CUENTA AHORRO
# ==========================================================

class CuentaAhorro(CuentaBancaria):
    TASA = 0.02  # 2% anual

    def calcular_interes(self):
        interes = self.saldo * self.TASA
        self.saldo += interes
        registrar_log(f"Interés aplicado a {self.numero}: +${interes}")
        return interes

    def aplicar_comision(self):
        pass  # Sin comisiones en esta cuenta

    def __str__(self):
        return f"CuentaAhorro-{self.numero}: Saldo ${self.saldo:,.0f} (Interés: 2%)"


# ==========================================================
# CUENTA CORRIENTE
# ==========================================================

class CuentaCorriente(CuentaBancaria):

    def __init__(self, numero, saldo_inicial, sobregiro_max, comision_mensual):
        super().__init__(numero, saldo_inicial)
        self.sobregiro_max = sobregiro_max
        self.comision_mensual = comision_mensual

    def retirar(self, monto: float):
        if self.saldo - monto >= -self.sobregiro_max:
            self.saldo -= monto
            registrar_log(
                f"Retiro CC {self.numero}: -${monto} (Sobregiro: {self.saldo})"
            )
            return True
        return False

    def calcular_interes(self):
        return 0  # No genera interés

    def aplicar_comision(self):
        self.saldo -= self.comision_mensual
        registrar_log(f"Comisión mensual CC {self.numero}: -${self.comision_mensual}")

    def __str__(self):
        sobregiro = "Sobregiro usado" if self.saldo < 0 else "Normal"
        return f"CuentaCorriente-{self.numero}: Saldo ${self.saldo:,.0f} ({sobregiro})"


# ==========================================================
# CUENTA DE INVERSION
# ==========================================================

class CuentaInversion(CuentaBancaria):

    def __init__(self, numero, saldo_inicial, rendimiento_anual):
        super().__init__(numero, saldo_inicial)
        self.rendimiento_anual = rendimiento_anual

    def calcular_interes(self):
        ganancia = self.saldo * self.rendimiento_anual
        self.saldo += ganancia
        registrar_log(f"Rendimiento aplicado a {self.numero}: +${ganancia}")
        return ganancia

    def aplicar_comision(self):
        pass

    def __str__(self):
        return f"CuentaInversion-{self.numero}: Saldo ${self.saldo:,.0f} (Rendimiento: {self.rendimiento_anual*100}%)"


# ==========================================================
# FUNCION POLIMÓRFICA
# ==========================================================

def procesar_cuentas(cuentas: List[CuentaBancaria]):
    """Aplica interés y comisión según el tipo de cuenta."""
    for cuenta in cuentas:
        cuenta.calcular_interes()
        cuenta.aplicar_comision()
        registrar_log(f"Procesamiento mensual de cuenta {cuenta.numero}")


# ==========================================================
# MENÚ INTERACTIVO
# ==========================================================

def menu():
    cuentas = {}

    while True:
        print("\n=== SISTEMA BANCARIO ===")
        print("1. Crear cuenta ahorro")
        print("2. Crear cuenta corriente")
        print("3. Crear cuenta inversión")
        print("4. Depositar")
        print("5. Retirar")
        print("6. Transferir")
        print("7. Procesar mensual")
        print("8. Ver cuentas")
        print("9. Salir")

        op = input("Seleccione una opción: ")

        if op == "1":
            n = input("Número: ")
            s = float(input("Saldo inicial: "))
            cuentas[n] = CuentaAhorro(n, s)

        elif op == "2":
            n = input("Número: ")
            saldo_inicial = float(input("Saldo inicial: "))

            # Sobregiro
            entrada_sobregiro = input("Sobregiro máximo (puede ser 10%): ")
            so = parsear_valor(entrada_sobregiro, base=saldo_inicial)

            # Comisión
            entrada_comision = input("Comisión mensual (10% o valor fijo): ")
            c = parsear_valor(entrada_comision, base=saldo_inicial)

            cuentas[n] = CuentaCorriente(n, saldo_inicial, so, c)

        elif op == "3":
            n = input("Número: ")
            s = float(input("Saldo inicial: "))
            entrada_rend = input("Rendimiento anual (8% o 0.085): ")
            r = parsear_valor(entrada_rend, base=1)  # base 1 para usar 8% = 0.08
            cuentas[n] = CuentaInversion(n, s, r)

        elif op == "4":
            n = input("Número: ")
            m = float(input("Monto: "))
            cuentas[n].depositar(m)

        elif op == "5":
            n = input("Número: ")
            m = float(input("Monto: "))
            cuentas[n].retirar(m)

        elif op == "6":
            a = input("Cuenta origen: ")
            b = input("Cuenta destino: ")
            monto = float(input("Monto a transferir: "))

            if cuentas[a].retirar(monto):
                cuentas[b].depositar(monto)
                registrar_log(f"Transferencia: {a} -> {b} por ${monto}")
                print("Transferencia realizada.")
            else:
                print("Fondos insuficientes o sobregiro excedido.")

        elif op == "7":
            procesar_cuentas(list(cuentas.values()))
            print("\nProcesamiento mensual completado.\n")
            print("--- ESTADO DE CUENTAS ACTUALIZADO ---")
            for c in cuentas.values():
                print(c)

        elif op == "8":
            print("\n--- ESTADO DE CUENTAS ---")
            for c in cuentas.values():
                print(c)

        elif op == "9":
            print("Saliendo...")
            break

        else:
            print("Opción no válida")


# Ejecutar el menú
if __name__ == "__main__":
    menu()
