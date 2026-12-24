"""How many runs per arm does it take to see a difference? Exact power of Fisher's two-sided test, standard library only.

    python experiments/sample_size.py            the table in docs/experiments.md
    python experiments/sample_size.py 0.6 0.2    one pair of rates
"""
import functools
import sys
from math import comb


@functools.cache
def fisher(a: int, b: int, n: int) -> float:
    """Two-sided p for a of n against b of n."""
    total, all_ways = a + b, comb(2 * n, a + b)
    ways = lambda x: comb(n, x) * comb(n, total - x)
    here = ways(a)
    return sum(ways(x) for x in range(max(0, total - n), min(n, total) + 1) if ways(x) <= here) / all_ways


def power(p: float, q: float, n: int, alpha: float = 0.05) -> float:
    chance = lambda k, r: comb(n, k) * r**k * (1 - r) ** (n - k)
    return sum(chance(a, p) * chance(b, q) for a in range(n + 1) for b in range(n + 1) if fisher(a, b, n) <= alpha)


def runs(p: float, q: float, wanted: float = 0.8) -> int:
    n = 3
    while power(p, q, n) < wanted:
        n += 1 if n < 30 else 5
    return n


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(runs(*map(float, sys.argv[1:])))
        sys.exit()
    print("| Own code in arm 1 | in arm 2 | Runs per arm for 80% power | Power with 5 runs | with 10 runs |\n|---|---|---|---|---|")
    for p, q in ((1.0, 0.0), (0.9, 0.1), (0.8, 0.2), (0.6, 0.1), (0.6, 0.2), (0.5, 0.2), (0.5, 0.3)):
        print(f"| {p:.0%} | {q:.0%} | {runs(p, q)} | {power(p, q, 5):.0%} | {power(p, q, 10):.0%} |")
