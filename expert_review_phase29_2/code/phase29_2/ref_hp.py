"""Independent high-precision reference (plain decimal +,-,*,/ at a fixed high precision; NOT an interval method).
Used only for differential checks; agreement is evidence, not proof."""
from decimal import Decimal, localcontext


def _exp_neg(x, P):
    k = 0
    while x > Decimal("0.001"):
        x /= 2; k += 1
    s = t = Decimal(1); j = 0
    while True:
        j += 1; t = -t * x / j; s += t
        if abs(t) < Decimal(10) ** (-P - 10): break
    for _ in range(k): s = s * s
    return s


def _atan_inv(n, P):
    x = Decimal(1) / n; x2 = x * x; s = t = x; k = 1
    while True:
        t = -t * x2; k += 2; s += t / k
        if abs(t) < Decimal(10) ** (-P - 10): return s


def pi(P=400):
    with localcontext() as c:
        c.prec = P
        return 48 * _atan_inv(18, P) + 32 * _atan_inv(57, P) - 20 * _atan_inv(239, P)


def exp_neg(x, P=400):
    with localcontext() as c:
        c.prec = P + 20
        return +_exp_neg(Decimal(x), P)


def erfc(y, P=400):
    y = Decimal(y)
    with localcontext() as c:
        c.prec = P + 40
        p = pi(P + 40)
        sp = Decimal(1.7724538509055159)
        for _ in range(14): sp = (sp + p / sp) / 2
        if y <= 6:
            c.prec = P + 80
            y2 = y * y; t = y; s = y; k = 0
            while True:
                k += 1; t = -t * y2 / k; add = t / (2 * k + 1); s += add
                if k > y2 + 2 and abs(add) < Decimal(10) ** (-P - 60): break
            return 1 - 2 * s / sp
        def cf(N):
            f = y
            for kk in range(N, 0, -1): f = y + (Decimal(kk) / 2) / f
            return f
        N = 64
        while abs(cf(N) - cf(N + 1)) / cf(N) > Decimal(10) ** (-P):
            N *= 2
        return _exp_neg(y * y, P + 40) / sp / ((cf(N) + cf(N + 1)) / 2)
