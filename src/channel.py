"""Ivan Sheng: simplified attenuation + AWGN channel for the EECS 50 NFC model.

Model: r[k] = gain * x[k] + w[k]
       w[k] ~ N(0, sigma**2), independent across samples.

This is a baseband educational model, NOT a physical NFC field model.
"""

import numpy as np


def apply_channel(x, gain, sigma, rng):
    """Return the received signal after attenuation and independent noise.

    Parameters
    ----------
    x : one-dimensional array
        Real-valued transmitted baseband amplitude samples (typically 0 or 1).
    gain : float
        Channel attenuation, 0 < gain <= 1.
    sigma : float
        Noise standard deviation, sigma >= 0 (variance is sigma**2).
    rng : numpy.random.Generator
        Pass in a seeded generator so experiments are reproducible.

    Returns
    -------
    numpy.ndarray
        Float array with the same length and order as x.
    """
    x = np.asarray(x, dtype=float)

    if x.ndim != 1 or x.size == 0 or not np.isfinite(x).all():
        raise ValueError("x must be a nonempty, finite, one-dimensional signal")
    if not np.isfinite(gain) or not (0 < gain <= 1):
        raise ValueError("gain must satisfy 0 < gain <= 1")
    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("sigma must be nonnegative and finite")
    if not isinstance(rng, np.random.Generator):
        raise TypeError("rng must be a numpy.random.Generator")

    noise = rng.normal(loc=0.0, scale=sigma, size=x.size)
    return gain * x + noise
