"""Verify Ivan's FIR averaging + bit detection module independently.

Run from the project root:
    python src/verify_filtering.py

This script tests filtering.py, using synthetic samples and Zesen's reference
receiver outputs. It does NOT import or test Ivan's channel.py. It also saves
an optional reference-input NPZ for Zesen's evaluation interface.
"""

from pathlib import Path

import numpy as np

from filtering import moving_average_fir, bit_averages, decode_average
from evaluation import evaluate_bits, integrate_and_dump
from run_experiments import simulate  # Zesen's reference data, not Ivan's channel


ROOT = Path(__file__).resolve().parents[1]


def test_fir_convolution():
    """An N-point averaging FIR must be convolution with h=[1/N]*N."""
    received = np.array([0.8, 1.2, 1.0, 0.6, 0.1, -0.1, 0.2, 0.0])
    n = 4
    h = np.ones(n) / n
    expected = np.convolve(received, h, mode="full")
    actual = moving_average_fir(received, n)

    np.testing.assert_allclose(actual, expected)
    assert len(actual) == len(received) + n - 1
    print("PASS: moving-average FIR computes the full convolution")


def test_bit_alignment():
    """Samples at bit ends must equal direct per-bit means."""
    for n in (1, 2, 4, 8):
        received = np.arange(4 * n, dtype=float)
        fir = moving_average_fir(received, n)
        expected = received.reshape(-1, n).mean(axis=1)

        np.testing.assert_allclose(fir[n - 1:len(received):n], expected)
        np.testing.assert_allclose(bit_averages(received, n), expected)
        np.testing.assert_allclose(bit_averages(received, n),
                                   integrate_and_dump(received, n))
    print("PASS: convolution alignment equals integrate-and-dump")


def test_noiseless_bit_recovery():
    """With known gain and no noise, every transmitted OOK bit is recovered."""
    truth = np.array([1, 0, 1, 1, 0, 0, 1, 0], dtype=np.uint8)
    n, gain = 8, 0.6
    received = gain * np.repeat(truth.astype(float), n)

    decoded = decode_average(received, n, gain=gain)
    np.testing.assert_array_equal(decoded, truth)
    assert decoded.dtype == np.uint8
    print("PASS: noiseless OOK bits recover exactly at gain < 1")


def test_threshold_selection():
    """Gain-aware and fixed thresholds can give different results."""
    truth = np.array([0, 1, 0, 1], dtype=np.uint8)
    n, gain = 4, 0.3
    received = gain * np.repeat(truth.astype(float), n)

    gain_aware = decode_average(received, n, gain=gain)       # threshold 0.15
    fixed = decode_average(received, n, gain=gain, threshold=0.5)

    np.testing.assert_array_equal(gain_aware, truth)
    assert np.any(fixed != truth)
    print("PASS: gain-aware threshold corrects attenuation mismatch")


def test_invalid_inputs():
    """Reject incomplete bit blocks, invalid N, or invalid gain."""
    bad_cases = [
        ([1.0, 0.0, 1.0], 2, 0.8),   # Incomplete bit interval
        ([1.0, 0.0], 0, 0.8),       # Invalid samples_per_bit
        ([1.0, 0.0], 1.5, 0.8),     # Noninteger samples_per_bit
        ([1.0, 0.0], 1, 0.0),       # Invalid gain
    ]
    for samples, n, gain in bad_cases:
        try:
            decode_average(samples, n, gain)
        except (TypeError, ValueError):
            continue
        raise AssertionError(f"Expected invalid input to fail: {samples}, {n}, {gain}")
    print("PASS: invalid inputs are rejected")


def test_against_zesen_reference():
    """Compare our FIR detector with Zesen's reference on identical noisy input."""
    seed, n, gain, sigma = 50, 8, 1.0, np.sqrt(0.5)
    truth, _, received, ref_decisions = simulate(seed, n, gain, sigma)

    decoded = decode_average(received, n, gain)
    np.testing.assert_array_equal(decoded, ref_decisions["average"])

    metrics = evaluate_bits(truth, decoded, message_length=32)
    assert metrics["bits"] == 2000 * 32

    # Preserve the original verify_ivan.py NPZ export behavior for integration.
    output = ROOT / "artifacts" / "ivan" / "receiver_output.npz"
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output, truth=truth, decoded=decoded)

    print("PASS: decoded bits exactly match Zesen's reference")
    print(f"Reference-input BER = {metrics['ber']:.6f}")
    print(f"Reference-input message success = {metrics['message_success']:.4f}")
    print(f"Saved: {output.relative_to(ROOT)}")
    print("Evaluate NPZ: python src/evaluation.py "
          "artifacts/ivan/receiver_output.npz --message-length 32")


def main():
    test_fir_convolution()
    test_bit_alignment()
    test_noiseless_bit_recovery()
    test_threshold_selection()
    test_invalid_inputs()
    test_against_zesen_reference()
    print("\nAll filtering tests passed.")


if __name__ == "__main__":
    main()