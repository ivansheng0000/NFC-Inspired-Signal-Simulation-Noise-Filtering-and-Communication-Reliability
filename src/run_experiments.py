"""Reproducible sweeps using integrated team modules by default.

Use --engine reference for the independent original evaluator fixture.
Both engines use received total sample SNR, including OOK DC, not Eb/N0.
"""
import csv
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from evaluation import evaluate_bits, combine, integrate_and_dump

ROOT = Path(__file__).resolve().parents[1]
SEEDS = [50, 51, 52, 53, 54]
MESSAGES = 2000
LENGTH = 32


def theory(gain, sigma, ns):
    return .5 * math.erfc(gain * math.sqrt(ns) / (2 * sigma * math.sqrt(2)))


def simulate(seed, ns, gain, sigma):
    rng = np.random.Generator(np.random.PCG64(seed))
    bits = rng.integers(0, 2, MESSAGES * LENGTH, dtype=np.uint8)
    tx = np.repeat(bits.astype(float), ns)
    rx = gain * tx + rng.normal(0, sigma, tx.size)
    single = rx.reshape(-1, ns)[:, ns // 2]
    avg = integrate_and_dump(rx, ns)
    return bits, tx, rx, {'single': single >= gain/2,
                          'average': avg >= gain/2,
                          'average_fixed_threshold': avg >= .5}


def run(output_dir=ROOT, engine="integrated"):
    from integrated_link import simulate_integrated
    simulator = simulate_integrated if engine == "integrated" else simulate
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for folder in ['results', 'figures']:
        (output_dir/folder).mkdir(exist_ok=True)
    rows = []
    cases = [('snr', x, 8, 1., math.sqrt(.5 / 10**(x/10)))
             for x in [-8, -4, 0, 4, 8, 12]]
    cases += [('gain', x, 8, x, .25) for x in [1., .8, .6, .4, .2, .1]]
    cases += [('samples', x, x, 1., math.sqrt(.5)) for x in [1, 2, 4, 8, 16, 32]]
    for experiment, value, ns, gain, sigma in cases:
        records = {name: [] for name in ['single', 'average', 'average_fixed_threshold']}
        for seed in SEEDS:
            bits, _, _, decisions = simulator(seed, ns, gain, sigma)
            for name, decoded in decisions.items():
                records[name].append(evaluate_bits(bits, decoded, LENGTH))
        for name, trials in records.items():
            row = dict(experiment=experiment, value=value, receiver=name,
                       ns=ns, gain=gain, sigma=sigma, **combine(trials))
            if name != 'average_fixed_threshold':
                row['theory_ber'] = theory(gain, sigma, 1 if name=='single' else ns)
                row['theory_message_success'] = (1-row['theory_ber'])**LENGTH
            rows.append(row)
    (output_dir/'results/metrics.json').write_text(json.dumps(rows, indent=2))
    with (output_dir/'results/metrics.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader(); writer.writerows(rows)
    generated_at = datetime.now(timezone.utc)
    manifest = dict(date=generated_at.date().isoformat(),
                    generated_at_utc=generated_at.isoformat(), seeds=SEEDS, generator='PCG64',
                    numpy=np.__version__, matplotlib=matplotlib.__version__,
                    python=platform.python_version(), messages_per_seed=MESSAGES,
                    message_length=LENGTH, bits_per_point=MESSAGES*LENGTH*len(SEEDS),
                    snr_definition='(g^2/2)/sigma^2; total OOK sample power including DC',
                    threshold='g/2 (ideal gain knowledge); fixed 0.5 diagnostic also saved',
                    engine=engine, model='baseband OOK, perfect timing, independent AWGN',
                    interval='two-sided 95% Wilson; Bernoulli independence assumed')
    (output_dir/'results/manifest.json').write_text(json.dumps(manifest, indent=2))
    plot(rows, output_dir, simulator)
    print(f'EECS 50 | Zesen Long | Evaluation & Integration | {generated_at.date()}')
    print(f'NumPy {np.__version__}; Matplotlib {matplotlib.__version__}; seeds={SEEDS}')
    print('Each operating point: 320000 bits; 10000 messages of 32 bits.')
    print(f'{engine} OOK model; ideal gain/timing; independent Gaussian sample noise.')
    print('SNR = (g^2/2)/sigma^2 (total sample power, not Eb/N0).')
    for exp, val in [('snr',0),('gain',.2),('samples',1),('samples',8)]:
        for r in rows:
            if r['experiment']==exp and r['value']==val and r['receiver']!='average_fixed_threshold':
                print(f"{exp}={val:g}, {r['receiver']:7s}: errors={r['bit_errors']:6d}; "
                      f"BER={r['ber']:.6f}; message success={r['message_success']:.4f}")
    print('Saved metrics.csv, metrics.json, manifest.json and figures/performance.png.')


def plot(rows, output_dir=ROOT, simulator=simulate):
    plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False})
    fig, axs = plt.subplots(2,2, figsize=(11,7.5), layout='constrained')
    colors = {'single':'#a34d23', 'average':'#14577e','average_fixed_threshold':'#777777'}
    names = {'single':'Single sample, gain-aware', 'average':'Per-bit average, gain-aware',
             'average_fixed_threshold':'Average, fixed threshold 0.5'}
    for exp, ax, xlabel, metric in [
        ('snr',axs[0,0],'Received sample SNR (dB)','ber'),
        ('gain',axs[0,1],'Channel gain g (noise sigma = 0.25)','message_success'),
        ('samples',axs[1,0],'Samples per bit (sample SNR = 0 dB)','ber')]:
        for name in (['single','average','average_fixed_threshold'] if exp=='gain' else ['single','average']):
            data=sorted([r for r in rows if r['experiment']==exp and r['receiver']==name],key=lambda r:r['value'])
            xs=[r['value'] for r in data]; ys=[r[metric] for r in data]
            ci='ber_ci95' if metric=='ber' else 'message_ci95'
            ax.errorbar(xs,ys,yerr=[[max(0,r[metric]-r[ci][0]) for r in data],
                                  [max(0,r[ci][1]-r[metric]) for r in data]],
                        label=names[name],color=colors[name],marker='o',markersize=4,capsize=2)
            if metric=='ber':
                ax.plot(xs,[r['theory_ber'] for r in data],':',color=colors[name],alpha=.8)
        ax.set(xlabel=xlabel,ylabel='BER' if metric=='ber' else '32-bit message success rate')
        if metric=='ber': ax.set_yscale('symlog',linthresh=1e-5);ax.set_ylim(0,.5)
        else: ax.set_ylim(-.03,1.03)
        ax.grid(alpha=.2); ax.legend(fontsize=7.5)
    bits,tx,rx,_=simulator(50,8,1.,math.sqrt(.5))
    ax=axs[1,1];n=12*8
    ax.plot(np.arange(n)/8,rx[:n],color='#87959e',lw=.8,label='Noisy samples')
    ax.step(np.arange(n)/8,tx[:n],where='post',color='#14577e',lw=1.5,label='Transmitted OOK')
    means=integrate_and_dump(rx,8)[:12]
    ax.scatter(np.arange(12)+.5,means,s=20,color='#a34d23',label='Per-bit average')
    ax.axhline(.5,color='black',ls='--',lw=.7,label='Threshold g/2')
    ax.set(xlabel='Bit interval',ylabel='Amplitude',title='Waveform example: seed 50, SNR 0 dB')
    ax.legend(fontsize=7.5,ncol=2);ax.grid(alpha=.2)
    fig.suptitle('NFC-inspired OOK simulation — evaluation results',fontsize=14)
    fig.supxlabel('320,000 bits / point; 10,000 messages of 32 bits; seeds 50–54. Error bars: 95% Wilson intervals.\n'
                  'Dotted lines: Gaussian theory. Zero observed errors are not proof of zero BER. Ideal timing and gain.',fontsize=9)
    fig.savefig(Path(output_dir)/'figures/performance.png',dpi=180)
    plt.close(fig)


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT,
                        help='Output root containing results/ and figures/ (default: repository root)')
    parser.add_argument('--engine', choices=['integrated', 'reference'], default='integrated')
    args = parser.parse_args()
    run(args.output_dir, args.engine)
