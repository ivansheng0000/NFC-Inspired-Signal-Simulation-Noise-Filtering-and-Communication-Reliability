# Connecting teammate modules

The evaluation module accepts decoded bits independently of how the transmitter,
channel, or receiver is implemented. This keeps metric definitions consistent
when replacing the reference components with team modules.

## NPZ contract

Export two arrays named `truth` and `decoded`:

| Field | Requirement |
| :-- | :-- |
| Shape | Equal-length, nonempty, one-dimensional arrays |
| Values | Binary `0` and `1` only; boolean arrays are accepted |
| Alignment | Matching bit order, timing and message boundaries |
| Message length | Positive integer dividing the complete bit count |

Strip training and preamble bits consistently from **both arrays** before
evaluation. A receiver that drops bits must also provide the matching truth
slice; equal lengths alone do not establish correct alignment.

```python
import numpy as np

# Replace these example arrays with outputs from the integrated system.
truth = np.array([0, 1, 1, 0, 1, 0, 0, 1], dtype=np.uint8)
decoded = np.array([0, 1, 1, 0, 1, 0, 1, 1], dtype=np.uint8)
np.savez_compressed("receiver_output.npz", truth=truth, decoded=decoded)
```

```bash
python src/evaluation.py receiver_output.npz --message-length 4
```

This example has one error in eight bits (`BER = 0.125`) and one successful
message out of two (`message_success = 0.5`). Output includes pooled counts and
95% intervals. The checked-in reference NPZ contains a larger 32-bit-message run:

```bash
python src/evaluation.py results/example_reference_receiver_output.npz --message-length 32
```

## Python interface

Add `src/` to your module path, or set `PYTHONPATH=src` when running a script:

```python
from evaluation import evaluate_bits

metrics = evaluate_bits(truth, decoded, message_length=4)
print(metrics["ber"], metrics["message_success"])
```

## Fair comparison checklist

1. Reuse the same transmitted bits and received channel samples for receivers.
2. Record gain, noise variance, sample SNR convention, `Ns`, and message length.
3. State whether a threshold uses known gain, a preamble estimate, or a fixed value.
4. Check FIR sampling points and account for any filter delay.
5. Verify noiseless recovery before running the noisy sweeps.
6. Preserve raw counts, random seeds, and model assumptions with the results.

Burst noise, timing errors and correlated samples invalidate the simple
independence assumptions behind some current theory comparisons and intervals.
Record those changes explicitly when extending the model.
