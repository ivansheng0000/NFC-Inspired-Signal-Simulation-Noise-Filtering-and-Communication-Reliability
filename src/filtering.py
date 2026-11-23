"""Ivan Sheng: FIR moving-average filtering and OOK bit decisions.

Assumptions: exact bit timing, N samples per bit, known channel gain for the
usual gain-aware threshold. The full FIR convolution is sampled at bit ends.
"""

import numpy as np


def _check_samples(samples, samples_per_bit):
    """Validate a sample stream consisting of complete aligned bit intervals."""
    samples = np.asarray(samples, dtype=float)
    if not isinstance(samples_per_bit, (int, np.integer)) or isinstance(samples_per_bit, (bool, np.bool_)) or samples_per_bit < 1:
        raise ValueError("samples_per_bit must be a positive integer")
    if samples.ndim != 1 or samples.size == 0 or not np.isfinite(samples).all():
        raise ValueError("samples must be a nonempty, finite, 1-D array")
    if samples.size % samples_per_bit != 0:
        raise ValueError("sample count must be divisible by samples_per_bit")
    return samples


def moving_average_fir(samples, samples_per_bit):
    """Convolve samples with an N-tap rectangular FIR averaging filter.

    h[n] = 1/N for n=0,...,N-1, and 0 elsewhere.
    Returns the *full* convolution, including its N-1 trailing samples.
    """
    samples = _check_samples(samples, samples_per_bit)
    h = np.ones(samples_per_bit, dtype=float) / samples_per_bit
    return np.convolve(samples, h, mode="full")


def bit_averages(received, samples_per_bit):
    """Sample FIR output at the end of each complete bit interval.

    If N=4, sample indices are 3, 7, 11, ... in zero-based indexing.
    The final convolution tail is discarded. This matches the project's
    aligned integrate-and-dump reference algorithm.
    """
    received = _check_samples(received, samples_per_bit)
    filtered = moving_average_fir(received, samples_per_bit)
    return filtered[samples_per_bit - 1: received.size: samples_per_bit]


def decode_average(received, samples_per_bit, gain, threshold=None):
    """Return one decoded 0/1 bit per bit interval using the FIR averages.

    Default threshold is gain/2 (ideal known-gain assumption). Supply
    threshold=0.5 to study threshold mismatch under attenuation.
    """
    if not np.isfinite(gain) or not (0 < gain <= 1):
        raise ValueError("gain must satisfy 0 < gain <= 1")
    if threshold is None:
        threshold = gain / 2
    if not np.isfinite(threshold):
        raise ValueError("threshold must be finite")

    means = bit_averages(received, samples_per_bit)
    return (means >= threshold).astype(np.uint8)
