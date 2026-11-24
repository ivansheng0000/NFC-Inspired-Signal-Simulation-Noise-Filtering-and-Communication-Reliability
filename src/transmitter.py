# Leo Pan
"""Binary messages and normalized baseband OOK amplitude envelopes.

Educational model:
    bit 0 -> amplitude 0
    bit 1 -> amplitude 1

This does not simulate the 13.56 MHz RF carrier.
"""

import numpy as np


def _positive_integer(value, name):
    'Validate positive integer counts; reject floats and booleans.'
    if (
        isinstance(value, (bool, np.bool_))
        or not isinstance(value, (int, np.integer))
        or value < 1
    ):
        raise ValueError(f"{name} must be a positive integer")
    return int(value)


def generate_bits(message_count, message_length, rng):
    'Generate equiprobable bits for complete messages using the supplied RNG.'
    message_count = _positive_integer(message_count, "message_count")
    message_length = _positive_integer(message_length, "message_length")

    if not isinstance(rng, np.random.Generator):
        raise TypeError("rng must be a numpy.random.Generator")

    return rng.integers(
        low=0,
        high=2,
        size=message_count * message_length,
        dtype=np.uint8,
    )


def ook_modulate(bits, samples_per_bit):
    'Repeat each bit to form a rectangular OOK amplitude envelope.'
    samples_per_bit = _positive_integer(
        samples_per_bit, "samples_per_bit"
    )
    bits = np.asarray(bits)

    if bits.ndim != 1 or bits.size == 0:
        raise ValueError("bits must be a nonempty one-dimensional array")

    if not np.isin(bits, [0, 1]).all():
        raise ValueError("bits must contain only 0 and 1")

    return np.repeat(bits.astype(float), samples_per_bit)