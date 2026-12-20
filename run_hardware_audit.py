"""
run_hardware_audit.py
Audits a locally saved raw QRNG measurement JSON file (bitstrings only),
compares it against Von Neumann debiasing and a classical PRNG baseline,
and saves balance and bit-frequency charts.
"""

import json
import os
import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from stats_audit import audit_bitstream, format_audit_table, von_neumann_extract

# Set QRNG_CAPTURE_PATH in your environment or pass a local redacted JSON file.
DEFAULT_CAPTURE = Path("cloud_capture_tmp") / "sample_qrng_capture.json"
CAPTURE_PATH = Path(os.environ.get("QRNG_CAPTURE_PATH", DEFAULT_CAPTURE))
OUT_DIR = Path("outputs")


def plot_balance_chart(rows: list[dict], output_path: Path) -> None:
    """Save a grouped bar chart comparing 0% and 1% bit frequencies."""
    fig, ax = plt.subplots(figsize=(7, 4))
    labels = [r["source"] for r in rows]
    x = np.arange(len(labels))
    ax.bar(x - 0.18, [r["p0"] * 100 for r in rows], width=0.36, label="0 (%)")
    ax.bar(x + 0.18, [r["p1"] * 100 for r in rows], width=0.36, label="1 (%)")
    ax.axhline(50, linestyle="--", linewidth=1, label="Ideal 50%")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Percentage")
    ax.set_title("QRNG Bit Balance Audit (Redacted Hardware Run)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def plot_bit_frequency_histogram(
    raw_bits: str, debiased_bits: str, output_path: Path
) -> None:
    """Save a side-by-side bit-value frequency (0 vs 1 count) chart."""
    raw_counts = [raw_bits.count("0"), raw_bits.count("1")]
    deb_counts = [debiased_bits.count("0"), debiased_bits.count("1")]

    fig, axes = plt.subplots(1, 2, figsize=(8, 3.8), sharey=False)
    for ax, counts, title in zip(
        axes,
        [raw_counts, deb_counts],
        ["Raw Hardware Bits", "Von Neumann Debiased"],
    ):
        ax.bar(["0", "1"], counts)
        expected = sum(counts) / 2.0
        ax.axhline(expected, linestyle="--", linewidth=1, label="Expected 50%")
        ax.set_title(title)
        ax.set_xlabel("Bit State")
        ax.set_ylabel("Count")
        ax.set_ylim(0, max(counts) * 1.22 if counts else 1)
        ax.legend(loc="upper right")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def main() -> None:
    if not CAPTURE_PATH.exists():
        raise FileNotFoundError(
            f"Capture file not found at {CAPTURE_PATH}. "
            "Set the QRNG_CAPTURE_PATH environment variable to your local JSON file."
        )

    data = json.loads(CAPTURE_PATH.read_text(encoding="utf-8"))
    raw_bits = data.get("raw_bits") or "".join(
        s.replace(" ", "") for s in data.get("shot_strings", [])
    )
    debiased_bits = von_neumann_extract(raw_bits)

    rng = random.Random(42)
    prng_bits = "".join("1" if rng.random() >= 0.5 else "0" for _ in range(len(raw_bits)))

    rows = [
        audit_bitstream("QPU Raw", raw_bits),
        audit_bitstream("QPU Von Neumann", debiased_bits),
        audit_bitstream("Classical PRNG", prng_bits),
    ]

    print("=== STATISTICAL AUDIT (HARDWARE CAPTURE) ===")
    print(format_audit_table(rows))

    OUT_DIR.mkdir(exist_ok=True)
    balance_path = OUT_DIR / "qrng_hardware_audit.png"
    freq_path = OUT_DIR / "qrng_bit_frequency.png"
    plot_balance_chart(rows, balance_path)
    plot_bit_frequency_histogram(raw_bits, debiased_bits, freq_path)
    print(f"\nSaved chart: {balance_path}")
    print(f"Saved frequency chart: {freq_path}")


if __name__ == "__main__":
    main()