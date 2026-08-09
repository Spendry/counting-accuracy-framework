#!/usr/bin/env python3
"""
Counting Accuracy Framework: optimal group-size calculator
==========================================================
Implements the three cost functions from the Grouped Counting Error Model and
finds the group size (stack size) n that minimizes each one, for a given task.

    python counting_optimizer.py

Dependency-free (standard library only). Every formula is taken directly from
grouped-counting-error-model.md:

    Part I  error probability   E(n)         sections 3-5
    Part II rework effort       E_effort(n)  sections 10-13
    Part III throughput time    T_total(n)   sections 18-19

One modeling choice the paper leaves implicit is made explicit here: the recount
breach probability B_r substitutes the recount rate for the original rate, and
since Part II parameterizes breach by sigma (a random-walk step deviation), the
recount is taken to scale sigma by the fidelity r, i.e. sigma_recount = r * sigma.
Any other link between r and sigma changes only Part II/III, not Part I.
"""

import math


def phi(x):
    """Standard normal CDF."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def k_of(N, n):
    """Group count k = N / n, rounded to nearest integer (section 2), min 1."""
    return max(1, round(N / n))


# --- Part I: error probability (sections 3-5) ------------------------------

def p_load(p_base, alpha, n):
    """Load-adjusted per-increment error p(n) = p_base * (1 + alpha*ln n)."""
    return p_base if n <= 1 else p_base * (1.0 + alpha * math.log(n))


def error_prob(n, N, p_base, alpha):
    """E: probability the whole count carries at least one surviving error."""
    k = k_of(N, n)
    pn = p_load(p_base, alpha, n)
    GE = 1.0 - (1.0 - pn) ** n            # raw group error
    PGE = GE * GE                          # propagated (boundary-protected)
    qt = p_base * (1.0 + 0.3 * alpha * math.log(k)) if k > 1 else p_base
    TE = 1.0 - (1.0 - qt) ** k            # tally error
    return 1.0 - ((1.0 - PGE) ** k) * (1.0 - TE)


# --- Part II: rework effort (sections 10-13) -------------------------------

def breach(n, T, sigma):
    """B(n,T): probability a stack of n breaches tolerance T (random walk)."""
    return 2.0 * (1.0 - phi(T / (sigma * math.sqrt(n))))


def attempts(n, T, sigma, r):
    """A(n,T,r): expected attempts to clear a flagged stack."""
    Br = breach(n, T, r * sigma)          # recount: sigma scaled by fidelity r
    return 1.0 + Br / (1.0 - Br)


def rework_effort(n, N, T, sigma, r):
    """E_effort: expected items counted per session, including recounts."""
    k = k_of(N, n)
    return N + k * breach(n, T, sigma) * attempts(n, T, sigma, r) * n


# --- Part III: throughput time (sections 18-19) ---------------------------

def throughput(n, N, T, sigma, r, t_item, t_bound, s):
    """T_total: total active counting + verification + rework time, seconds."""
    k = k_of(N, n)
    B = breach(n, T, sigma)
    A = attempts(n, T, sigma, r)
    return t_item * N + t_bound * k + k * B * (A - 1.0) * (t_item * s * n + t_bound)


# --- optimizer -------------------------------------------------------------

def optimal_n(objective, n_max):
    """Return (best_n, best_value) scanning n = 1..n_max."""
    best_n, best_v = 1, float("inf")
    for n in range(1, n_max + 1):
        v = objective(n)
        if v < best_v:
            best_n, best_v = n, v
    return best_n, best_v


def _demo():
    # Representative case, section 20. p_base, alpha, and s are the mid-range
    # values that section omits; the paper's Part I range is p_base 0.003-0.005,
    # alpha 0.2-0.4, and Part III's recount slowdown s is 1.2-2.0.
    N, T, sigma, r, t_item, t_bound = 1000, 1.0, 0.15, 0.3, 1.0, 4.0
    p_base, alpha, s = 0.004, 0.3, 1.5
    nmax = 300

    ne, _ = optimal_n(lambda n: error_prob(n, N, p_base, alpha), nmax)
    nr, _ = optimal_n(lambda n: rework_effort(n, N, T, sigma, r), nmax)
    nt, _ = optimal_n(lambda n: throughput(n, N, T, sigma, r, t_item, t_bound, s), nmax)

    print(f"Representative task: N={N}, T={T}, sigma={sigma}, r={r}, "
          f"t_item={t_item}s, t_bound={t_bound}s, s={s}, p_base={p_base}, alpha={alpha}\n")
    print(f"  Part I   error-probability optimal n : {ne:>3}   (paper: ~10)")
    print(f"  Part II  rework-time optimal n       : {nr:>3}   (paper: ~2, a flat valley; see below)")
    print(f"  Part III throughput optimal n        : {nt:>3}   (paper: ~90)\n")

    print("  Rework effort is nearly flat across small n, so its minimum is shallow:")
    for n in (1, 2, 3, 5, 10):
        print(f"    n={n:>2}: E_effort = {rework_effort(n, N, T, sigma, r):.4f} items")
    print("  The paper's '~2' and this scan's '1' sit in the same flat bottom.\n")

    print("  Same task, three targets, three answers: the point of the framework.")


if __name__ == "__main__":
    _demo()
