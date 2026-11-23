# Model and evaluation methods

## Signal model

The educational link uses equiprobable bits, an OOK amplitude envelope with
levels 0 and 1, and `Ns` samples per bit:

$$r[k] = g x[k] + w[k], \qquad w[k] \sim \mathcal{N}(0,\sigma^2).$$

Gain `g` represents abstract attenuation. It is not calibrated to NFC distance,
antenna coupling, or RF measurements. Sample noise is independent and symbol
timing is ideal. These assumptions make receiver comparisons reproducible.

The received sample SNR is

$$\mathrm{SNR} = \frac{g^2/2}{\sigma^2}.$$

The factor `1/2` is the expected total power of equiprobable OOK levels, including
DC. This convention is not Eb/N0 or the variance of the zero-mean signal.

## Receivers

Both main receivers use a gain-aware threshold `g/2` on the same received data.

| Receiver | Decision statistic |
| :-- | :-- |
| Single sample | Sample at index `Ns // 2` within each bit interval |
| Per-bit average | Mean of the `Ns` samples in the aligned bit interval |
| Threshold diagnostic | Per-bit average with a fixed threshold of `0.5` |

Aligned averaging equals convolution with a length-`Ns` rectangular FIR kernel
`h[k] = 1/Ns`, observed at bit ends. The verification script checks that alignment.
The reference integrator is a validation fixture for the evaluator; it does not
represent delivery of a teammate’s filtering module.

## Experiment settings

| Sweep | Values | Fixed conditions |
| :-- | :-- | :-- |
| Sample SNR in dB | −8, −4, 0, 4, 8, 12 | `g = 1`, `Ns = 8` |
| Channel gain | 1, 0.8, 0.6, 0.4, 0.2, 0.1 | `sigma = 0.25`, `Ns = 8` |
| Samples per bit | 1, 2, 4, 8, 16, 32 | `g = 1`, sample SNR = 0 dB |

Each point uses PCG64 seeds 50–54, with 2,000 messages of 32 bits for each seed.
Counts are pooled: 320,000 bits and 10,000 messages per operating point. Seeds
are reused across conditions, so different parameter points are paired rather
than independent experiments.

## Metrics and confidence intervals

- **BER:** incorrect bits divided by all evaluated bits.
- **Message success:** messages containing no incorrect bits divided by all messages.
- **Uncertainty:** two-sided 95% Wilson score intervals, using independent
  Bernoulli bit trials for BER and independent message trials for message success.

An incomplete message is rejected; the evaluator never silently truncates it.
Zero observed errors still have a positive upper confidence bound. At 320,000
bits, the Wilson upper BER bound for zero errors is approximately `1.20e-5`.

## Analytical checks

For this ideal Gaussian model,

$$P_{b,\mathrm{single}} = Q\!\left(\frac{g}{2\sigma}\right), \qquad
P_{b,\mathrm{avg}} = Q\!\left(\frac{g\sqrt{N_s}}{2\sigma}\right).$$

Here `Q` is the standard Gaussian upper-tail probability. Independent bit errors
give complete-message success `(1 - BER)^32`. The check script tests measured BER
against the prediction within six standard errors at selected conditions.

Increasing `Ns` at fixed sample noise provides additional independent
observations. A fixed-bandwidth or fixed-bit-energy model requires a separate
noise and sampling calibration before drawing physical conclusions.

## Implementation references

- [NumPy random Generator](https://numpy.org/doc/stable/reference/random/generator.html)
- [Matplotlib savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html)

The equations above follow directly from the Gaussian distribution of each
receiver’s decision statistic. The project is NFC-inspired, not a complete
standards-compliant NFC implementation.
