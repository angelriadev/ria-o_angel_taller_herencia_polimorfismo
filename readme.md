# Sistema Bancario con Herencia y Polimorfismo — Taller Python

Este proyecto implementa un sistema bancario completo utilizando:

- Herencia
- Clases abstractas (ABC)
- Polimorfismo
- Sobrecarga de operadores
- Manejo de errores
- Sistema de logs
- Menú interactivo

Cumple con todos los criterios del taller.

---

## 🏦 Tipos de Cuenta Implementados

### 1. **CuentaAhorro**

- Hereda de `CuentaBancaria`
- Genera interés del 2% anual
- No tiene comisiones

### 2. **CuentaCorriente**

- Tiene sobregiro máximo permitido
- Aplica comisión mensual
- No genera intereses
- Sobregiro respetando límite configurado

### 3. **CuentaInversion**

- Tiene rendimiento anual configurable
- No tiene comisiones

---

## 🔧 Funcionalidades Principales

### ✔ Sobrecarga de Operadores

- `+` → transferencia entre cuentas (versión original)
- `>` → comparar saldos entre cuentas

### ✔ Polimorfismo

La función:

```python
procesar_cuentas(lista_de_cuentas)
```
