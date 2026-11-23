"""Compare reference JSON: exact structure/counts, portable floating-point tolerance."""
import argparse
import json
import math
from pathlib import Path


def compare_metrics(actual, expected, path='$'):
    """Allow only roundoff-scale differences in floating-point fields.

    Integer counts, array order, dictionary keys and text must match exactly.
    Platform C math implementations may differ in their last bits for erfc.
    """
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            raise AssertionError(f'{path}: dictionary keys differ')
        for key in expected:
            compare_metrics(actual[key], expected[key], f'{path}.{key}')
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise AssertionError(f'{path}: list length or type differs')
        for i, (a, b) in enumerate(zip(actual, expected)):
            compare_metrics(a, b, f'{path}[{i}]')
    elif isinstance(expected, float):
        if (type(actual) not in (int, float) or not math.isfinite(actual)
                or not math.isfinite(expected)
                or not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-15)):
            raise AssertionError(f'{path}: {actual!r} differs from {expected!r}')
    elif type(actual) is not type(expected) or actual != expected:
        raise AssertionError(f'{path}: {actual!r} differs from {expected!r}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('actual', type=Path)
    parser.add_argument('expected', type=Path)
    args = parser.parse_args()
    compare_metrics(json.loads(args.actual.read_text()), json.loads(args.expected.read_text()))
    print('PASS: reference counts and structure match; floats agree within roundoff tolerance.')
