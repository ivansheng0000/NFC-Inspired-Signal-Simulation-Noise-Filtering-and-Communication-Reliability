"""Team transmitter, channel and receivers connected to the common evaluator."""
import numpy as np
from transmitter import generate_bits, ook_modulate
from channel import apply_channel
from baseline_receiver import decode_single
from filtering import decode_average

def simulate_integrated(seed, ns, gain, sigma):
    rng = np.random.Generator(np.random.PCG64(seed))
    truth = generate_bits(2000, 32, rng)
    tx = ook_modulate(truth, ns)
    rx = apply_channel(tx, gain, sigma, rng)
    decisions = dict(single=decode_single(rx, ns, gain),
                     average=decode_average(rx, ns, gain),
                     average_fixed_threshold=decode_average(rx, ns, gain, threshold=.5))
    return truth, tx, rx, decisions
