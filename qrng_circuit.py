"""
qrng_circuit.py
Constructs an n-qubit Hadamard superposition circuit for true quantum
random number generation (QRNG).
"""

from qiskit import QuantumCircuit


def build_qrng_circuit(num_qubits: int = 8) -> QuantumCircuit:
    """
    Create an n-qubit QRNG circuit.

    Each qubit is initialized in |0>, placed into an equal superposition
    via a Hadamard gate (H), and measured in the computational basis.
    """
    qc = QuantumCircuit(num_qubits, num_qubits, name="qrng_8q")
    qc.h(range(num_qubits))
    qc.barrier()
    qc.measure(range(num_qubits), range(num_qubits))
    return qc


if __name__ == "__main__":
    circuit = build_qrng_circuit(8)
    print(circuit.draw(output="text"))