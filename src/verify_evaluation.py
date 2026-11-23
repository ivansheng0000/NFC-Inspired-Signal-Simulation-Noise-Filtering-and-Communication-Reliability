"""Meaningful correctness checks for counts, integration alignment and theory."""
import math
import numpy as np
from evaluation import evaluate_bits, integrate_and_dump
from run_experiments import simulate, theory
from verify_reproduction import compare_metrics

compare_metrics({'errors': 3, 'probability': .1 + 1e-16}, {'errors': 3, 'probability': .1})
for changed in [{'errors': 4, 'probability': .1}, {'errors': 3, 'probability': .1001}]:
    try:
        compare_metrics(changed, {'errors': 3, 'probability': .1})
    except AssertionError:
        pass
    else:
        raise AssertionError('Reproduction check must reject changed counts or material drift')

r=evaluate_bits([0,1,1,0,1,0,0,1],[0,0,1,0,1,0,1,1],4)
assert r['bit_errors']==2 and r['ber']==.25 and r['message_success']==0
r=evaluate_bits([0,1,1,0,1,0,0,1],[0,1,1,0,1,0,1,1],4)
assert r['message_success']==.5
try:
    evaluate_bits([0,1,1],[0,1,1],2)
except ValueError:
    pass
else:
    raise AssertionError('Incomplete messages must be rejected')
for ns in [1,2,8]:
    x=np.random.default_rng(0).normal(size=ns*100)
    via_convolution=np.convolve(x,np.ones(ns)/ns,mode='full')[ns-1:len(x):ns]
    np.testing.assert_allclose(integrate_and_dump(x,ns),via_convolution,atol=1e-14)
    bits,_,_,decoded=simulate(50,ns,.6,0.)
    for name in ['single','average']:
        assert evaluate_bits(bits,decoded[name])['bit_errors']==0
    bits,_,_,decoded=simulate(51,ns,1.,math.sqrt(.5))
    for name in ['single','average']:
        observed=evaluate_bits(bits,decoded[name])['ber']
        p=theory(1.,math.sqrt(.5),1 if name=='single' else ns)
        assert abs(observed-p)<6*math.sqrt(p*(1-p)/bits.size)+1/bits.size
print('PASS: known error/message counts; incomplete-message rejection;')
print('PASS: aligned mean equals FIR convolution at bit ends; noiseless decoding;')
print('PASS: reference BER agrees with Gaussian prediction within six standard errors.')
