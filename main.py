from math import pi

from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit.library import PhaseGate
from qiskit.quantum_info import Statevector


def create_qcalc(d: int) -> QuantumCircuit:
    if d <= 0:
        raise ValueError("d must be positive")

    x = QuantumRegister(d, "x")
    y = QuantumRegister(d, "y")
    z = QuantumRegister(1, "z")
    out = QuantumRegister(d, "out")

    qc = QuantumCircuit(x, y, z, out, name=f"QCalc_{d}")

    def controlled_phase(theta, controls, target):
        gate = PhaseGate(theta).control(len(controls))
        qc.append(gate, list(controls) + [target])

    def qft(reg):
        n = len(reg)

        for j in reversed(range(n)):
            qc.h(reg[j])

            for k in reversed(range(j)):
                theta = pi / (2 ** (j - k))
                controlled_phase(theta, [reg[k]], reg[j])

    def inverse_qft(reg):
        n = len(reg)

        for j in range(n):
            for k in range(j):
                theta = -pi / (2 ** (j - k))
                controlled_phase(theta, [reg[k]], reg[j])

            qc.h(reg[j])

    def draper_add(a, b, controls=()):
        n = len(a)

        if len(b) != n:
            raise ValueError("a and b must have the same length")

        qft(b)

        for i in range(n):
            for j in range(i, n):
                theta = pi / (2 ** (j - i))
                controlled_phase(theta, list(controls) + [a[i]], b[j])

        inverse_qft(b)

    qc.x(z[0])

    draper_add(x, out, controls=[z[0]])
    draper_add(y, out, controls=[z[0]])

    qc.x(z[0])

    for i in range(d):
        draper_add(
            a=x[: d - i],
            b=out[i:d],
            controls=[z[0], y[i]],
        )

    return qc


def set_int(qc: QuantumCircuit, qubits, value: int) -> None:
    for i, q in enumerate(qubits):
        if (value >> i) & 1:
            qc.x(q)


def read_int(bitstring: str, qubit_indices) -> int:
    n = len(bitstring)
    value = 0

    for i, q_index in enumerate(qubit_indices):
        bit = bitstring[n - 1 - q_index]
        value += int(bit) << i

    return value


def run_once(a: int, b: int, z_value: int, d: int) -> int:
    if not (0 <= a < 2**d):
        raise ValueError("a is out of range")
    if not (0 <= b < 2**d):
        raise ValueError("b is out of range")
    if z_value not in (0, 1):
        raise ValueError("z must be 0 or 1")

    qcalc = create_qcalc(d)

    total_qubits = 3 * d + 1
    qc = QuantumCircuit(total_qubits)

    x_bits = list(range(0, d))
    y_bits = list(range(d, 2 * d))
    z_bit = 2 * d
    out_bits = list(range(2 * d + 1, 3 * d + 1))

    set_int(qc, x_bits, a)
    set_int(qc, y_bits, b)

    if z_value == 1:
        qc.x(z_bit)

    qc = qc.compose(qcalc)

    state = Statevector.from_instruction(qc)
    probs = state.probabilities_dict()

    bitstring = max(probs, key=probs.get)
    return read_int(bitstring, out_bits)


def test_qcalc(d: int) -> None:
    modulus = 2**d

    for a in range(modulus):
        for b in range(modulus):
            got = run_once(a, b, 0, d)
            expected = (a + b) % modulus

            if got != expected:
                raise AssertionError(
                    f"addition failed: a={a}, b={b}, got={got}, expected={expected}"
                )

            got = run_once(a, b, 1, d)
            expected = (a * b) % modulus

            if got != expected:
                raise AssertionError(
                    f"multiplication failed: a={a}, b={b}, got={got}, expected={expected}"
                )

    print(f"All tests passed for d={d}")


def interactive_run() -> None:
    print("Enter d")
    d = int(input("> "))
    print(f"Using d={d}. Enter: a b z")
    print("z=0 gives a+b, z=1 gives a*b. Type q to quit.")

    while True:
        line = input("> ").strip()

        if line.lower() in {"q", "quit", "exit"}:
            break

        try:
            a_str, b_str, z_str = line.split()
            a = int(a_str)
            b = int(b_str)
            z_value = int(z_str)

            result = run_once(a, b, z_value, d)
            print(result)

        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    interactive_run()