<p align="center">
  <img src="docs/assets/banner.svg" alt="NFC-inspired signal simulation — noise, filtering and communication reliability" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/ivansheng0000/NFC-Inspired-Signal-Simulation-Noise-Filtering-and-Communication-Reliability/actions/workflows/evaluation.yml"><img src="https://github.com/ivansheng0000/NFC-Inspired-Signal-Simulation-Noise-Filtering-and-Communication-Reliability/actions/workflows/evaluation.yml/badge.svg?branch=main" alt="Evaluation checks" /></a>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&amp;logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/Model-OOK%20%2B%20AWGN-137C80" alt="OOK and AWGN model" />
  <img src="https://img.shields.io/badge/EECS%2050-Fall%202026-D59545" alt="EECS 50 Fall 2026" />
</p>

# NFC Inspired Signal Simulation

**Noise, filtering, and communication reliability** · UC Irvine EECS 50

[**View complete source code**](src) · [**Read the final report**](docs/report/EECS50_NFC_Signal_Final_Report.pdf) · [**Open the presentation**](docs/slides/EECS50_Completed_Presentation_Final.pdf)

How much can a simple receiver improve a noisy digital link? This project studies
an NFC-inspired, baseband OOK signal with adjustable attenuation and Gaussian
noise. We compare single-sample threshold decisions with per-bit averaging,
measuring both bit errors and complete-message reliability.

**Final validation (December 2, 2026):** The transmitter, AWGN channel,
convolution FIR receiver and evaluation framework are integrated. All existing
module checks passed, and all 18 operating points reproduced the reference
counts. Integrated results are in [results/integrated](results/integrated).
Run `python src/run_experiments.py --engine integrated --output-dir artifacts/latest`.
The independent reference remains available with `--engine reference`.

## Final report and presentation

| Material | View | Editable version |
| :-- | :-- | :-- |
| Final report | [PDF](docs/report/EECS50_NFC_Signal_Final_Report.pdf) · [Live Google Doc](https://docs.google.com/document/d/15b-H6kWOXehH3acLOAEYXwbRPMDzsJR32VdhYF24M0E/edit) | [Word](docs/report/EECS50_NFC_Signal_Final_Report.docx) |
| Completed presentation — 6 slides / 4 minutes | [PDF](docs/slides/EECS50_Completed_Presentation_Final.pdf) | [PowerPoint](docs/slides/EECS50_Completed_Presentation_Final.pptx) |
| Fillable research presentation template — 6 slides | [PDF](docs/slides/EECS50_Fillable_Template_Ready.pdf) | [PowerPoint](docs/slides/EECS50_Fillable_Template_Ready.pptx) |

![Latest six-slide presentation overview](docs/assets/presentation_overview.png)

The presentation and report link back to this repository. The completed deck
contains editable charts and clickable links to the full code and online report.
The report PDF and Word snapshot were refreshed from the live Google Doc on
December 4, 2026. The latest six-slide deck includes everyday tap examples, an
embedded averaging animation, and the three-curve threshold comparison on slide 4.
Code links open the relevant source files; the final slide links to GitHub and the report.
The live Google Doc may change after this export.

[Four-minute speaker script](docs/slides/speaker_script.txt) ·
[Speaker handout PDF](docs/slides/EECS50_4min_Presentation_Transcript.pdf) ·
[Template source and attribution](docs/slides/TEMPLATE_SOURCES.txt) ·
[Deliverable guide](docs/DELIVERABLES.md) ·
[Final integration validation](docs/FINAL_VALIDATION.md)

[Quick start](#quick-start) · [Results](#reference-results) ·
[Methods](docs/METHODS.md) · [Integration guide](docs/INTEGRATION.md) ·
[Team](#team-and-progress)

## Signal chain

```mermaid
flowchart LR
    A[Binary messages] --> B[OOK amplitude envelope]
    B --> C[Attenuation + AWGN]
    C --> D[Single-sample decision]
    C --> E[Per-bit averaging]
    D --> F[BER + message success]
    E --> F
```

## Quick start

Use **Python 3.12**. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# Check metric counts, message boundaries, FIR alignment and Gaussian theory
python src/verify_evaluation.py
python src/verify_channel.py
python src/verify_filtering.py
python src/verify_transmitter_receiver.py

# Run all sweeps without replacing the checked-in reference snapshot
python src/run_experiments.py --output-dir artifacts/latest

# Evaluate a saved receiver output through the integration interface
python src/evaluation.py results/example_reference_receiver_output.npz --message-length 32
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in
PowerShell. Running `python src/run_experiments.py` without `--output-dir`
regenerates `results/` and `figures/` in the repository root.

## Reference results

![Integrated BER, message reliability, sampling sweep and waveform](figures/integrated_performance.png)

At **received sample SNR = 0 dB**, gain **g = 1**, and **8 samples per bit**:

| Receiver | Incorrect bits / 320,000 | BER | Successful 32-bit messages / 10,000 |
| :-- | --: | --: | --: |
| Single sample | 76,916 | 0.24036 | 1 (0.01%) |
| Per-bit average | 7,384 | 0.02308 | 4,727 (47.27%) |

Averaging reduced measured BER by approximately **10.4×** in this ideal model.
The result depends on independent sample noise, correct symbol timing, and a
gain-aware threshold. SNR includes OOK’s DC power and is **sample SNR, not Eb/N0**.
Increasing samples per bit adds independent observations at fixed per-sample
noise; it does not demonstrate a free gain at fixed physical bandwidth or energy.

Every operating point pools **five seeds**, **320,000 bits**, and **10,000
messages**. CSV/JSON records include counts and 95% Wilson intervals. The
checked-in [manifest](results/manifest.json) identifies the November 22, 2026
reference run; fresh runs record their execution time separately.

[Raw metrics](results/metrics.csv) · [Structured metrics](results/metrics.json) ·
[Recorded output](results/run_output.txt) · [Verification output](results/verification.txt)

## Repository map

```text
src/
  evaluation.py          BER, message success, confidence intervals, NPZ interface
  integrated_link.py     Adapter connecting team transmitter, channel and receivers
  run_experiments.py     Integrated/reference sweeps, plots and metadata
  verify_evaluation.py   Metric, synchronization and analytical checks
  verify_reproduction.py Exact count checks and portable float comparison
results/                Curated reference data and an example receiver output
figures/                Measured performance figure
docs/                   Model assumptions and teammate integration contract
docs/report/            Final report PDF and editable Word snapshot
docs/slides/            Completed presentation, fillable template and script
.github/workflows/      Automated evaluation and reproducibility checks
```

## Team and progress

| Team member | Technical area | Current repository status |
| :-- | :-- | :-- |
| Leyan Pan | Transmitter and baseline receiver | Implemented and integrated; module checks passed |
| Ivan Sheng | Channel and digital filtering | Implemented and integrated; module checks passed |
| **Zesen Long** | **Evaluation and integration** | **Metrics, sweeps, plots, reference checks, and NPZ interface included** |

The integrated simulation exports waveform plots and evaluator-compatible NPZ files. This is an
educational simulation, with no antenna, RF hardware, or payment protocol.

## Completed work and future extensions

- [x] Implement BER and complete-message success measurements.
- [x] Run SNR, attenuation, and samples-per-bit sweeps.
- [x] Compare measured BER with ideal Gaussian predictions.
- [x] Define a reusable interface for teammates’ decoded bit arrays.
- [x] Integrate the team’s transmitter, channel, and convolution receiver.
- [x] Verify the modular demonstration and export aligned receiver arrays.
- [x] Prepare the final report and six-slide presentation with code links.
- [ ] Evaluate preamble-based thresholds, timing offsets, and non-white noise.
- [ ] Deliver the in-person classroom presentation.

## Development

Follow the [integration guide](docs/INTEGRATION.md) when connecting modules and
the [contribution notes](CONTRIBUTING.md) when proposing changes. Automated checks
run on pushes and pull requests. They verify the evaluator, exercise the NPZ
interface, and reproduce the numerical reference metrics. Counts and record
structure must match exactly; floating-point fields allow only roundoff-scale
differences (`rtol = 1e-12`, `atol = 1e-15`) across operating systems.

AI assistance in code preparation and documentation is described in
[AI assistance](docs/AI_ASSISTANCE.md). Technical claims should be checked against
the source, recorded counts, and stated model assumptions.

## Modular signal simulation

Verify the transmitter and single-sample receiver:

```bash
python src/verify_transmitter_receiver.py
```

Run the transmitter, channel, single-sample receiver, and averaging receiver
on the same noisy signal, then save metrics, bit arrays, and waveform plots:

```bash
python src/run_signal_simulation.py
python src/run_signal_simulation.py --noise-std 0 --output-dir artifacts/noiseless
```

Default outputs are in `artifacts/signal_simulation/`: `single.npz`,
`average.npz`, `metrics.json`, and `waveforms.png`. The simulation entry
function is `run_signal_simulation()`.

