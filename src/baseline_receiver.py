# Leo Pan
"""Single-sample OOK detection with known gain and aligned bit timing."""
import numpy as np


def single_sample_values(received, samples_per_bit):
    'Extract the middle sample of each bit.'
    if isinstance(samples_per_bit, (bool, np.bool_)) or not isinstance(samples_per_bit, (int, np.integer)) or samples_per_bit < 1:
        raise ValueError("samples_per_bit must be a positive integer")
    received = np.asarray(received, dtype=float)
    if received.ndim != 1 or not received.size or not np.isfinite(received).all():
        raise ValueError("received must be a nonempty finite 1-D array")
    if received.size % samples_per_bit:
        raise ValueError("received must contain complete bit intervals")
    return received.reshape(-1, samples_per_bit)[:, samples_per_bit // 2]


def decode_single(received, samples_per_bit, gain, threshold=None):
    'Compare middle samples with a threshold to recover bits.'
    if not np.isfinite(gain) or not 0 < gain <= 1:
        raise ValueError("gain must satisfy 0 < gain <= 1")
    threshold = gain / 2 if threshold is None else threshold
    if not np.isfinite(threshold):
        raise ValueError("threshold must be finite")
    return (single_sample_values(received, samples_per_bit) >= threshold).astype(np.uint8)
