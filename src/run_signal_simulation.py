# Leo Pan
"""Run the modular link, export evaluator-compatible NPZs, and plot signals."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from transmitter import generate_bits, ook_modulate
from channel import apply_channel
from baseline_receiver import decode_single, single_sample_values
from filtering import decode_average, bit_averages, moving_average_fir
from evaluation import evaluate_bits


def run_signal_simulation():
    'Run both receivers on identical noisy data, evaluate and save plots/NPZ.'
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--messages', type=int, default=2000)
    p.add_argument('--message-length', type=int, default=32)
    p.add_argument('--samples-per-bit', type=int, default=8)
    p.add_argument('--gain', type=float, default=1.0)
    noise = p.add_mutually_exclusive_group()
    noise.add_argument('--snr-db', type=float, default=None)
    noise.add_argument('--noise-std', type=float, default=None)
    p.add_argument('--seed', type=int, default=50)
    p.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parents[1] / 'artifacts' / 'signal_simulation')
    a = p.parse_args()
    rng = np.random.default_rng(a.seed)
    bits = generate_bits(a.messages, a.message_length, rng)
    tx = ook_modulate(bits, a.samples_per_bit)
    sigma = a.noise_std if a.noise_std is not None else a.gain / np.sqrt(2) * 10 ** (-(0.0 if a.snr_db is None else a.snr_db) / 20)
    rx = apply_channel(tx, a.gain, sigma, rng)
    results, decisions = {}, {}
    for method in ('single', 'average'):
        if method == 'single':
            decoded = decode_single(rx, a.samples_per_bit, a.gain)
            values = single_sample_values(rx, a.samples_per_bit)
        else:
            decoded = decode_average(rx, a.samples_per_bit, a.gain)
            values = bit_averages(rx, a.samples_per_bit)
        results[method] = evaluate_bits(bits, decoded, a.message_length)
        decisions[method] = (decoded, values)
    a.output_dir.mkdir(parents=True, exist_ok=True)
    for method, (decoded, _) in decisions.items():
        np.savez_compressed(a.output_dir / f'{method}.npz', truth=bits, decoded=decoded)
    metadata = dict(seed=a.seed, samples_per_bit=a.samples_per_bit, gain=a.gain,
                    noise_std=sigma, message_length=a.message_length,
                    threshold=a.gain/2, model='baseband OOK; perfect timing; known gain; iid AWGN',
                    snr_definition='g^2/(2*sigma^2), including DC, not Eb/N0')
    (a.output_dir / 'metrics.json').write_text(json.dumps(dict(parameters=metadata, results=results), indent=2))
    ns = a.samples_per_bit
    count = min(12, bits.size)
    t = np.arange(count * ns) / ns
    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True, layout='constrained')
    axes[0].step(t, tx[:t.size], where='post', label='Transmitted envelope')
    axes[1].plot(t, rx[:t.size], color='gray', alpha=.7, label='Received samples')
    axes[1].scatter(np.arange(count) + (ns//2)/ns, decisions['single'][1][:count], label='Single-sample decisions', s=18)
    axes[2].plot(t, moving_average_fir(rx, ns)[:t.size], label='Causal moving average')
    axes[2].scatter(np.arange(count) + (ns-1)/ns, decisions['average'][1][:count], label='Bit-end decisions', s=18)
    for i, ax in enumerate(axes):
        if i: ax.axhline(a.gain/2, linestyle='--', color='black', label='Threshold g/2')
        ax.set_ylabel('Amplitude'); ax.grid(alpha=.2); ax.legend(loc='upper right')
    axes[2].set_xlabel('Time in bit intervals')
    fig.suptitle('Modular OOK simulation: transmission, noise, and convolution')
    fig.savefig(a.output_dir / 'waveforms.png', dpi=160)
    plt.close(fig)
    print(json.dumps(results, indent=2))
    print(f'Outputs: {a.output_dir.resolve()}')


if __name__ == '__main__':
    run_signal_simulation()
