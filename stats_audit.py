"""
stats_audit.py
Post-processing and statistical verification utilities for QRNG bitstreams.
Includes Von Neumann debiasing, Shannon entropy, Pearson's chi-square
goodness-of-fit (df=1, 50/50 expected), Wald-Wolfowitz runs test, and
rejection sampling for bounded integers.
"""

import math
import numpy as np
from scipy.stats import chi2


def von_neumann_extract(bits: str) -> str:
    """
    Debias a bitstream by grouping non-overlapping pairs:
      '01' -> '0'
      '10' -> '1'
      '00' or '11' -> discarded
    """
    out = []
    limit = len(bits) - (len(bits) % 2)
    for i in range(0, limit, 2):
        pair = bits[i : i + 2]
        if pair == "01":
            out.append("0")
        elif pair == "10":
            out.append("1")
    return "".join(out)


def shannon_entropy(bits: str) -> float:
    """Compute binary Shannon entropy H(X) in bits per symbol (max = 1.0)."""
    if not bits:
        return 0.0
    arr = np.fromiter((1 if c == "1" else 0 for c in bits), dtype=np.int8)
    p1 = float(arr.mean())
    p0 = 1.0 - p1
    return float(-sum(p * math.log2(p) for p in (p0, p1) if p > 0.0))


def pearsons_chi2_binary_test(bits: str) -> tuple[float, float]:
    """
    Pearson's chi-square goodness-of-fit test for a 50/50 binary split (df = 1).
    Returns (chi2_statistic, p_value).
    """
    n = len(bits)
    if n == 0:
        return 0.0, 0.0
    observed = np.array([bits.count("0"), bits.count("1")], dtype=float)
    expected = np.array([n / 2.0, n / 2.0], dtype=float)
    stat = float(np.sum((observed - expected) ** 2 / expected))
    p_val = float(chi2.sf(stat, df=1))
    return stat, p_val


def runs_test_pvalue(bits: str) -> float:
    """
    Two-sided Wald-Wolfowitz runs test p-value for bit independence.
    Returns p-value in [0, 1]; values > 0.05 indicate no significant clustering.
    """
    arr = np.fromiter((1 if c == "1" else 0 for c in bits), dtype=np.int8)
    n1 = int(arr.sum())
    n0 = int(arr.size - n1)
    if n0 == 0 or n1 == 0:
        return 0.0
    runs = 1 + int(np.count_nonzero(arr[1:] != arr[:-1]))
    n = n0 + n1
    mean = (2.0 * n0 * n1) / n + 1.0
    var = (2.0 * n0 * n1 * (2.0 * n0 * n1 - n)) / ((n**2) * (n - 1.0))
    if var <= 0:
        return 0.0
    z = (runs - mean) / math.sqrt(var)
    return float(math.erfc(abs(z) / math.sqrt(2.0)))


def audit_bitstream(label: str, bits: str, alpha: float = 0.05) -> dict:
    """Run balance, entropy, and independence tests on a binary string."""
    n = len(bits)
    n0 = bits.count("0")
    n1 = n - n0
    chi2_stat, chi2_p = pearsons_chi2_binary_test(bits)
    runs_p = runs_test_pvalue(bits)
    ent = shannon_entropy(bits)
    verdict = "PASS" if (chi2_p > alpha and runs_p > alpha) else "FAIL (Biased)"
    return {
        "source": label,
        "bits": n,
        "p0": n0 / n if n else 0.0,
        "p1": n1 / n if n else 0.0,
        "entropy": ent,
        "chi2_stat": chi2_stat,
        "chi2_p": chi2_p,
        "runs_p": runs_p,
        "verdict": verdict,
    }


def rejection_sample_ints(bits: str, low: int, high: int, count: int = 8) -> list[int]:
    """Generate unbiased integers in [low, high] using rejection sampling."""
    span = high - low + 1
    width = span.bit_length()
    idx = 0
    draws = []
    while len(draws) < count and idx + width <= len(bits):
        val = int(bits[idx : idx + width], 2)
        idx += width
        if val < span:
            draws.append(low + val)
    return draws


def format_audit_table(rows: list[dict]) -> str:
    """Format audit result dictionaries into a clean monospace table."""
    lines = [
        "Source                   | Bits  | 0/1 Split       | Entropy | Pearson p | Runs p | Verdict",
        "-" * 99,
    ]
    for r in rows:
        split = f"{r['p0']*100:5.2f}%/{r['p1']*100:5.2f}%"
        lines.append(
            f"{r['source']:<24} | {r['bits']:<5} | {split:<15} | "
            f"{r['entropy']:.4f}  | {r['chi2_p']:.4f}    | {r['runs_p']:.4f} | {r['verdict']}"
        )
    return "\n".join(lines)