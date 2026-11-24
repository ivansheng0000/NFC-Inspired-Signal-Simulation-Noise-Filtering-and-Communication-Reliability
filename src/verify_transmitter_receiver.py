# Leo Pan
"""Run: python src/verify_transmitter_receiver.py"""
import unittest
import numpy as np
from transmitter import generate_bits, ook_modulate
from baseline_receiver import decode_single, single_sample_values
from channel import apply_channel
from run_experiments import simulate


class TransmitterReceiverTests(unittest.TestCase):
    'Verify transmitter and baseline receiver.'

    def test_ook_waveform_and_input_preservation(self):
        'Check rectangular pulses and input preservation.'
        bits = np.array([1, 0, 1])
        np.testing.assert_array_equal(ook_modulate(bits, 3), [1,1,1,0,0,0,1,1,1])
        np.testing.assert_array_equal(bits, [1,0,1])

    def test_middle_sample_selection(self):
        'Check middle-of-bit sampling positions.'
        np.testing.assert_array_equal(single_sample_values(np.arange(12), 4), [2,6,10])

    def test_noiseless_recovery_under_attenuation(self):
        'Ensure exact recovery under attenuation without noise.'
        bits = np.array([0,1,1,0])
        for ns in (1, 2, 8):
            for gain in (.1, .6, 1):
                rx = apply_channel(ook_modulate(bits, ns), gain, 0, np.random.default_rng(50))
                np.testing.assert_array_equal(decode_single(rx, ns, gain), bits)

    def test_seeded_link_matches_reference(self):
        "Compare the full seeded chain with Zesen's reference."
        rng = np.random.Generator(np.random.PCG64(50))
        bits = generate_bits(2000, 32, rng)
        tx = ook_modulate(bits, 8)
        rx = apply_channel(tx, 1, np.sqrt(.5), rng)
        rb, rt, rr, decisions = simulate(50, 8, 1, np.sqrt(.5))
        for actual, expected in ((bits,rb),(tx,rt),(rx,rr)):
            np.testing.assert_array_equal(actual, expected)
        np.testing.assert_array_equal(decode_single(rx, 8, 1), decisions['single'])

    def test_invalid_signal_parameters_are_rejected(self):
        'Reject invalid bits, counts, timing and gains.'
        for call in (lambda: ook_modulate([2], 8), lambda: ook_modulate([0], 0),
                     lambda: single_sample_values([0,1,0], 2),
                     lambda: decode_single([0,1], 1, 0)):
            with self.assertRaises(ValueError):
                call()


if __name__ == '__main__':
    unittest.main(verbosity=2)
