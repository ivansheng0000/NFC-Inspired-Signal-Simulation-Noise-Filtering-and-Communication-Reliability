"""Zesen Long's evaluation utilities; independent of transmitter/channel code."""
import math
import numpy as np


def wilson(successes, count):
    """Two-sided 95% Wilson score interval for independent Bernoulli trials."""
    if count <= 0 or not 0 <= successes <= count:
        raise ValueError("Require count > 0 and 0 <= successes <= count")
    z = 1.959963984540054
    p = successes / count
    denom = 1 + z * z / count
    center = (p + z * z / (2 * count)) / denom
    half = z * math.sqrt(p * (1 - p) / count + z * z / (4 * count**2)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def evaluate_bits(truth, decoded, message_length=32):
    """Compare aligned 1-D bits; messages are consecutive nonoverlapping blocks.

    Incomplete messages and nonbinary inputs are rejected, never truncated.
    Each supplied bit array must use the same message ordering and alignment.
    """
    truth, decoded = np.asarray(truth), np.asarray(decoded)
    if truth.ndim != 1 or truth.shape != decoded.shape or truth.size == 0:
        raise ValueError("Require nonempty, aligned, equal-length 1-D bit arrays")
    if not isinstance(message_length, int) or message_length < 1 or truth.size % message_length:
        raise ValueError("message_length must be positive and divide the bit count")
    if not np.isin(truth, [0, 1]).all() or not np.isin(decoded, [0, 1]).all():
        raise ValueError("Inputs must contain only binary values")
    errors = truth != decoded
    bit_errors = int(errors.sum())
    message_ok = ~errors.reshape(-1, message_length).any(axis=1)
    n_messages = int(message_ok.size)
    successes = int(message_ok.sum())
    return dict(bit_errors=bit_errors, bits=int(truth.size),
                ber=bit_errors / truth.size,
                ber_ci95=wilson(bit_errors, truth.size),
                messages=n_messages, message_successes=successes,
                message_success=successes / n_messages,
                message_ci95=wilson(successes, n_messages))


def combine(records):
    """Pool counts across independent trials, rather than averaging percentages."""
    n = sum(r['bits'] for r in records)
    e = sum(r['bit_errors'] for r in records)
    m = sum(r['messages'] for r in records)
    s = sum(r['message_successes'] for r in records)
    return dict(bits=n, bit_errors=e, ber=e/n, ber_ci95=wilson(e, n),
                messages=m, message_successes=s, message_success=s/m,
                message_ci95=wilson(s, m))


def integrate_and_dump(samples, samples_per_bit):
    """Aligned rectangular matched integration (reference only, not a teammate module)."""
    samples = np.asarray(samples)
    if samples.ndim != 1 or samples_per_bit < 1 or samples.size % samples_per_bit:
        raise ValueError("Samples must contain complete aligned symbols")
    return samples.reshape(-1, samples_per_bit).mean(axis=1)


def evaluate_npz(path, message_length=32):
    """Integration boundary: teammate exports truth and decoded as 1-D binary arrays."""
    with np.load(path, allow_pickle=False) as data:
        return evaluate_bits(data['truth'], data['decoded'], message_length)


if __name__ == '__main__':
    import argparse, json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('npz', help='NPZ containing truth and decoded bit arrays')
    parser.add_argument('--message-length', type=int, default=32)
    args = parser.parse_args()
    print(json.dumps(evaluate_npz(args.npz, args.message_length), indent=2))
