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

SOLVER = {"gurobi": solve_gurobi, "cpsat": solve_cpsat}


def print_table(results):
    """One row per method; -1.0 (= not available) is printed as 'None'."""

    print(f"\n{'method':<24}{'sol_n_bin':>7}{'bound':>8}{'gap':>9}; {'status':<14}{'time(s)':>9}")
    for r in results:
        sol_n_bin = "None" if r.sol_n_bin < 0 else f"{r.sol_n_bin:.0f}"
        l_bound = "None" if r.l_bound < 0 else f"{r.l_bound:.2f}"
        print(f"{r.solver:<24}{sol_n_bin:>7}{l_bound:>8}{gap(r):>9}; {r.status:<14}{r.time:>9.2f}")

def run_instance(path, args):
    """Read the instance, compute bounds, run heuristics and solvers, and print a summary table."""

    #Instance acquisition and lower bounds calculation
    bppfi = read_bppfi(path)
    l1 = L1(bppfi)
    l2 = L2(bppfi)
    lb = max(l1, l2)

    #Upper Bound and First Fit solution calculation with time used
    t0 = time.time()
    bf_sol = best_upper(bppfi)   #best First Fit solution: list of bins
    ub = len(bf_sol)             #upper bound produced by best upper solution     
    assert (check(bppfi, ub), "First Fit returned an invalid solution")

    #Upper and Lower Bounds saved in the first position of results list
    results = [Result("Best Upper First Fit", ub, lb, "HEURISTIC", time.time() - t0)]

    #Calculation using the specified solvers of the solution for the given instance
    warm = None if args.no_warm else ub
    for name in args.solvers:
        try:
            results.append(SOLVER[name](bppfi, time_limit=args.time, warm=warm, lb=lb))
        except ImportError as e:
            print(f"[{name}] not available ({e})")

    print(f"\n-> {bppfi.file_name} | n_elements={bppfi.n_elements} | C={bppfi.C}  ===")
    print(f"L1={l1} |  L2={l2} |  First-Fit best={ub}")

    print_table(results)

    # summary: best sol_n_bin and best lower bound over ALL methods
    best_sol_n_bin = min(r.sol_n_bin for r in results if r.sol_n_bin >= 0)
    best_lb = max([lb] + [math.ceil(r.l_bound - 1e-6) for r in results if r.l_bound >= 0])   # bins are integers
    is_optimal_sol = best_sol_n_bin <= best_lb
    print(f"\nNumber of best solution bin: {best_sol_n_bin:.0f} | lower bound: {best_lb} | optimality proven: {'YES' if is_optimal_sol else 'no'}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("instances", nargs="+")
    ap.add_argument("--solvers", nargs="*", default=["gurobi", "cpsat"], choices=list(SOLVER))
    ap.add_argument("--time", type=int, default=120, help="seconds for each solver")
    ap.add_argument("--no-warm", action="store_true", help="do not pass the warm start to the solvers")
    args = ap.parse_args()
    
    for p in args.instances: 
        run_instance(p, args)
