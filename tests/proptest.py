"""Minimal seeded property-testing harness (Hypothesis is not installed in the build environment).
Each property is checked on `n` random cases drawn from a fixed seed; failures report the case."""
import random


def for_all(gen, prop, n=200, seed=12345):
    rnd = random.Random(seed)
    for i in range(n):
        case = gen(rnd)
        assert prop(*case) if isinstance(case, tuple) else prop(case), f"property failed on case {i}: {case!r}"
