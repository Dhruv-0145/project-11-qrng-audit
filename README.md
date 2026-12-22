# Project 11: True Quantum Random Number Generator (QRNG)

An 8-qubit Hadamard superposition QRNG pipeline built with Qiskit, featuring asymmetric readout-noise simulation, Von Neumann debiasing, and statistical verification against a classical PRNG baseline.

## Repository Structure
- `qrng_circuit.py` — Builds the 8-qubit Hadamard superposition and measurement circuit.
- `stats_audit.py` — Implements Von Neumann debiasing, Shannon entropy, Pearson's chi-square goodness-of-fit test (`df=1`), Wald–Wolfowitz runs test, and rejection sampling.
- `simulate_qrng.py` — Runs a reproducible local Qiskit Aer simulation with asymmetric readout noise (`P(1|0) = 0.02`, `P(0|1) = 0.12`), debiases the output, and generates rejection-sampled dice rolls and a 128-bit hex token.
- `run_hardware_audit.py` — Audits a locally saved QRNG JSON capture against Von Neumann debiasing and a seeded classical PRNG baseline, and saves balance and bit-frequency charts.
- `examples/sample_qrng_capture.json` — Minimal sanitized fixture (4 shots, bitstrings only) showing the expected input schema.
- `requirements.txt` — Python dependencies.

## Setup
bash
pip install -r requirements.txt

Usage
1. Run the Noisy Aer Simulation & Debiasing Demo
python simulate_qrng.py

2. Run the Hardware Capture Audit
Using the included sanitized sample fixture:

PowerShell (Windows):
$env:QRNG_CAPTURE_PATH="examples\sample_qrng_capture.json"
python run_hardware_audit.py

macOS / Linux / Git Bash:
QRNG_CAPTURE_PATH=examples/sample_qrng_capture.json python run_hardware_audit.py

Charts are saved to outputs/qrng_hardware_audit.png and outputs/qrng_bit_frequency.png.

## Key Results Summary (Audited Hardware Run)

| Source | Bits | 0/1 Split | Entropy | Pearson p | Runs p | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| QPU Raw | 4,096 | 51.25% / 48.75% | 0.9996 | 0.1110 | 0.8090 | PASS |
| QPU Von Neumann | 1,019 | 52.40% / 47.60% | 0.9983 | 0.1248 | 0.3682 | PASS |
| Classical PRNG | 4,096 | 49.02% / 50.98% | 0.9997 | 0.2113 | 0.5998 | PASS |

## Privacy & Data Hygiene
Full raw hardware capture JSON files, backend identifiers, timestamps, and job IDs are intentionally excluded from version control (via `.gitignore`) for privacy hygiene. Only the minimal sanitized schema fixture (`examples/sample_qrng_capture.json`) is committed. Audited metrics, terminal captures, and charts are documented in the accompanying presentation deck.

Utilised Google Gemini for refining the presentation and code.
