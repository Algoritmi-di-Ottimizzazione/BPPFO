"""
BPPFO - read instances, compute bounds, heuristics, and solve with Gurobi / CP-SAT.

Use:
  python main.py INSTANCE.BPPFI [other ...] [--solvers gurobi cpsat] [--time 120] [--no-warm]
"""

import argparse, math, time

from utilities import check, read_bppfi, gap
from solvers import solve_gurobi, solve_cpsat
from bounds import L1, L2, best_upper
from models import Result

SOLVERS = {"gurobi": solve_gurobi, "cpsat": solve_cpsat}


def print_table(results):
    """One row per method; -1.0 (= not available) is printed as '-'."""
    print(f"\n{'method':<24}{'value':>7}{'bound':>8}{'gap':>9}  {'status':<14}{'time(s)':>9}")
    for r in results:
        value = "-" if r.value < 0 else f"{r.value:.0f}"
        bound = "-" if r.bound < 0 else f"{r.bound:.2f}"
        print(f"{r.solver:<24}{value:>7}{bound:>8}{gap(r):>9}  {r.status:<14}{r.time:>9.2f}")

def run_instance(path, a):
    """Read the instance, compute bounds, run heuristics and solvers, and print a summary table."""

    # read the instance and compute the quick bounds
    bppfi = read_bppfi(path)

    l1 = L1(bppfi)
    l2 = L2(bppfi)
    lb = max(l1, l2)

    t0 = time.time()

    # best First Fit solution: list of bins
    ub = best_upper(bppfi)                       
    assert check(bppfi, ub), "First Fit returned an invalid solution"

    # the heuristic is the first row of the table
    results = [Result("First Fit (best of 3)", len(ub), lb, "HEURISTIC", time.time() - t0)]

    # exact solvers, all started from the same First Fit solution
    warm = None if a.no_warm else ub
    for name in a.solvers:
        try:
            results.append(SOLVERS[name](bppfi, time_limit=a.time, warm=warm, lb=lb))
        except ImportError as e:
            print(f"[{name}] not available ({e})")

    print(f"\n-> {bppfi.file_name} | n_elements={bppfi.n_elements} | C={bppfi.C}  ===")
    print(f"L1={l1} |  L2={l2} |  First-Fit best={len(ub)}")

    print_table(results)

    # summary: best value and best lower bound over ALL methods
    best_value = min(r.value for r in results if r.value >= 0)
    best_lb = max([lb] + [math.ceil(r.bound - 1e-6) for r in results if r.bound >= 0])   # bins are integers
    proven = best_value <= best_lb
    print(f"\nBest solution: {best_value:.0f} bin | lower bound: {best_lb} | optimality proven: {'YES' if proven else 'no'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("instances", nargs="+")
    ap.add_argument("--solvers", nargs="*", default=["gurobi", "cpsat"], choices=list(SOLVERS))
    ap.add_argument("--time", type=int, default=120, help="seconds for each solver")
    ap.add_argument("--no-warm", action="store_true", help="do not pass the warm start to the solvers")
    args = ap.parse_args()
    
    for p in args.instances: 
        run_instance(p, args)
