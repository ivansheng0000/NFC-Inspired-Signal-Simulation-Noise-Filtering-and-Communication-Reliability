"""Verify Ivan's attenuation + AWGN channel module independently.

Run from the project root:
    python src/verify_channel.py

This script tests channel.py only. It does NOT test FIR filtering or detection.
Zesen's simulate() is used once as an existing reference for the channel output.
"""

import numpy as np

from channel import apply_channel
from run_experiments import simulate  # Zesen's reference implementation


def test_noiseless_attenuation():
    """With sigma=0, r[k] should equal gain*x[k] exactly."""
    x = np.array([0.0, 1.0, 1.0, 0.0])
    original_x = x.copy()
    rng = np.random.Generator(np.random.PCG64(42))

    received = apply_channel(x, gain=0.6, sigma=0.0, rng=rng)

    np.testing.assert_allclose(received, 0.6 * x)
    np.testing.assert_array_equal(x, original_x)  # Do not modify input.
    assert received.shape == x.shape
    print("PASS: noiseless attenuation and input preservation")


def test_repeatable_noise():
    """The same seed and inputs must produce identical noisy signals."""
    x = np.array([1.0, 0.0, 1.0, 0.0])
    rng1 = np.random.Generator(np.random.PCG64(123))
    rng2 = np.random.Generator(np.random.PCG64(123))

    received1 = apply_channel(x, gain=0.8, sigma=0.3, rng=rng1)
    received2 = apply_channel(x, gain=0.8, sigma=0.3, rng=rng2)

    np.testing.assert_array_equal(received1, received2)
    assert not np.array_equal(received1, 0.8 * x)  # Noise was added.
    print("PASS: repeatable AWGN with a fixed PCG64 seed")


def test_noise_statistics():
    """A large AWGN sample should have approximately mean 0 and std sigma."""
    rng = np.random.Generator(np.random.PCG64(21))
    x = np.zeros(100_000)
    sigma = 0.25
    received = apply_channel(x, gain=1.0, sigma=sigma, rng=rng)

    assert abs(np.mean(received)) < 0.01
    assert abs(np.std(received) - sigma) < 0.01
    print("PASS: AWGN mean near zero and standard deviation near sigma")


def test_invalid_inputs():
    """The channel should reject invalid signals and channel parameters."""
    rng = np.random.Generator(np.random.PCG64(1))
    bad_cases = [
        ([], 0.8, 0.2, rng),              # Empty signal
        ([[0.0, 1.0]], 0.8, 0.2, rng),   # Not 1-D
        ([0.0, np.nan], 0.8, 0.2, rng),  # Nonfinite samples
        ([0.0, 1.0], 0.0, 0.2, rng),     # Invalid gain
        ([0.0, 1.0], 1.2, 0.2, rng),     # Gain > 1
        ([0.0, 1.0], 0.8, -0.1, rng),    # Negative sigma
        ([0.0, 1.0], 0.8, 0.2, None),    # Missing Generator
    ]
    for x, gain, sigma, generator in bad_cases:
        try:
            apply_channel(x, gain, sigma, generator)
        except (TypeError, ValueError):
            continue
        raise AssertionError(f"Expected invalid input to fail: {x}, {gain}, {sigma}")
    print("PASS: invalid inputs are rejected")


def test_against_zesen_reference():
    """Recreate the channel in one of Zesen's seeded reference experiments."""
    seed, samples_per_bit, gain, sigma = 50, 8, 1.0, np.sqrt(0.5)
    # IMPORTANT: Zesen generates bits using this SAME RNG before generating noise.
    rng = np.random.Generator(np.random.PCG64(seed))
    bits = rng.integers(0, 2, 2000 * 32, dtype=np.uint8)
    transmitted = np.repeat(bits.astype(float), samples_per_bit)
    received = apply_channel(transmitted, gain, sigma, rng)

    ref_bits, ref_transmitted, ref_received, _ = simulate(
        seed, samples_per_bit, gain, sigma
    )
    np.testing.assert_array_equal(bits, ref_bits)
    np.testing.assert_array_equal(transmitted, ref_transmitted)
    np.testing.assert_array_equal(received, ref_received)
    print("PASS: exact channel output matches Zesen's seeded reference")


def main():
    test_noiseless_attenuation()
    test_repeatable_noise()
    test_noise_statistics()
    test_invalid_inputs()
    test_against_zesen_reference()
    print("\nAll channel tests passed.")


if __name__ == "__main__":
    main()
