"""
simulate_qrng.py
Reproducible local simulation of an 8-qubit QRNG with asymmetric readout
noise using Qiskit Aer, followed by Von Neumann debiasing and utility demos.
"""

import secrets
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError

from qrng_circuit import build_qrng_circuit
from stats_audit import (
    audit_bitstream,
    format_audit_table,
    rejection_sample_ints,
    von_neumann_extract,
)


def main() -> None:
    qc = build_qrng_circuit(num_qubits=8)

    # Asymmetric readout error: P(1|0) = 0.02, P(0|1) = 0.12
    readout_err = ReadoutError([[0.98, 0.02], [0.12, 0.88]])
    noise_model = NoiseModel()
    noise_model.add_all_qubit_readout_error(readout_err)

    sim = AerSimulator(noise_model=noise_model)
    tqc = transpile(qc, sim, optimization_level=0)
    memory = sim.run(tqc, shots=8192, memory=True).result().get_memory(tqc)

    noisy_bits = "".join(s.replace(" ", "") for s in memory)
    debiased_bits = von_neumann_extract(noisy_bits)

    rows = [
        audit_bitstream("Noisy Aer (Raw)", noisy_bits),
        audit_bitstream("Noisy Aer (Von Neumann)", debiased_bits),
    ]
    print("=== NOISY SIMULATOR & DEBIASING AUDIT ===")
    print(format_audit_table(rows))

    dice = rejection_sample_ints(debiased_bits, 1, 6, count=8)
    token_hex = "".join(
        f"{int(debiased_bits[i:i+8], 2):02x}" for i in range(0, 128, 8)
    )
    print(f"\nRejection-sampled dice (1..6): {dice}")
    print(f"Debiased 128-bit hex token   : {token_hex}")
    print(f"secrets.token_hex(16) check  : {secrets.token_hex(16)[:16]}... (reference)")


if __name__ == "__main__":
    main()