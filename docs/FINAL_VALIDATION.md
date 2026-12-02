# Final integrated validation

Date: December 2, 2026.

The default sweep engine now calls transmitter.generate_bits and ook_modulate, channel.apply_channel, baseline_receiver.decode_single, and filtering.decode_average. The common evaluator measures every receiver on identical received samples.

All existing evaluation, channel, filtering, and transmitter/receiver checks passed locally. All 18 operating points (five seeds per point, 320000 bits and 10000 messages) reproduced the reference record counts. Floating point fields agree within the existing roundoff tolerance. The independent reference engine remains callable.

The modular demo also ran successfully and exported waveforms, metrics and aligned NPZ files. Automated checks now cover all four verification scripts, both sweep engines, reference reproduction and the integrated demo.

Results remain conditional on exact bit timing, known channel gain, OOK amplitudes 0/1 and independent Gaussian sample noise. Increasing samples per bit at fixed noise variance adds independent observations. No physical NFC distance, RF compliance or payment-system performance is claimed.
