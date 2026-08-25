from __future__ import annotations

import hashlib
import math

_MAX = float(1 << 64)


def draw(seed: int, namespace: str, *parts: object) -> float:
    key = "|".join([str(seed), namespace, *[str(p) for p in parts]])
    digest = hashlib.sha256(key.encode()).digest()
    return int.from_bytes(digest[:8], "big") / _MAX


def draw_int(seed: int, namespace: str, lo: int, hi: int, *parts: object) -> int:
    if hi <= lo:
        return lo
    return lo + int(draw(seed, namespace, *parts) * (hi - lo))


def draw_lognormal(seed: int, namespace: str, mu: float, sigma: float, *parts: object) -> float:
    u1 = max(1e-12, draw(seed, namespace + ":u1", *parts))
    u2 = draw(seed, namespace + ":u2", *parts)
    z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return math.exp(mu + sigma * z)


def draw_normal(seed: int, namespace: str, mu: float, sigma: float, *parts: object) -> float:
    u1 = max(1e-12, draw(seed, namespace + ":n1", *parts))
    u2 = draw(seed, namespace + ":n2", *parts)
    z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return mu + sigma * z


def draw_beta(seed: int, namespace: str, alpha: float, beta: float, *parts: object) -> float:
    x = _gamma(seed, namespace + ":a", alpha, *parts)
    y = _gamma(seed, namespace + ":b", beta, *parts)
    total = x + y
    return x / total if total > 0 else 0.5


def _gamma(seed: int, namespace: str, shape: float, *parts: object) -> float:
    total = 0.0
    k = max(1, int(round(shape)))
    for i in range(k):
        u = max(1e-12, draw(seed, f"{namespace}:{i}", *parts))
        total += -math.log(u)
    return total * (shape / k)


def choice(seed: int, namespace: str, options: list[str], weights: list[float], *parts: object) -> str:
    total = sum(weights)
    r = draw(seed, namespace, *parts) * total
    acc = 0.0
    for opt, w in zip(options, weights, strict=True):
        acc += w
        if r <= acc:
            return opt
    return options[-1]


def clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))
