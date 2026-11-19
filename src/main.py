"""
BPPFO - read instances, compute bounds, heuristics, and solve with Gurobi / CP-SAT.

Use:
  python main.py INSTANCE.BPPFI [other ...] [--solvers gurobi cpsat gurobi_opt cpsat_opt] [--time 120] [--no-warm]
"""

import argparse, math, os

from utilities import check, read_bppfi, gap
from solvers import solve_gurobi, solve_cpsat, solve_gurobi_opt, solve_cpsat_opt, best_upper
from bounds import L1, L2

SOLVER = {
    "gurobi": solve_gurobi,
    "cpsat": solve_cpsat,
    "gurobi_opt": solve_gurobi_opt,
    "cpsat_opt": solve_cpsat_opt,
}


def print_table(results):
    """One row per method; -1.0 (= not available) is printed as 'None'."""

    print(f"\n{'method':<24}{'sol_n_bin':>7}{'bound':>8}{'gap':>9}; {'status':<14}{'time(s)':>9}")
    for r in results:
        sol_n_bin = "None" if r.sol_n_bin < 0 else f"{r.sol_n_bin:.0f}"
        l_bound = "None" if r.l_bound < 0 else f"{r.l_bound:.2f}"
        print(f"{r.solver:<24}{sol_n_bin:>7}{l_bound:>8}{gap(r):>9}; {r.status:<14}{r.time:>9.6f}")

def run_instance(path, args):
    """Read the instance, compute bounds, run heuristics and solvers, and print a summary table."""

    # Instance acquisition and lower bounds calculation
    bppfi = read_bppfi(path)
    l1 = L1(bppfi)
    l2 = L2(bppfi)
    lb = max(l1, l2)

    # Upper Bound and First Fit solution calculation
    results = [best_upper(bppfi, lb)]

    bf_sol = results[0].bin_composition  # Extract the bin composition from the Result object
    ub = len(bf_sol)                     # Upper bound produced by best upper solution     
    assert check(bppfi, bf_sol), "First Fit returned an invalid solution"

    # Setting parameters for the solvers
    warm = None if args.no_warm else bf_sol
    lb_warm = None if args.no_lb else lb
    threads = args.threads if (args.threads > 0) else (os.cpu_count() or 1)
    
    # Calculation using the specified solvers of the solution for the given instance
    for name in args.solvers:
        try:
            results.append(SOLVER[name](bppfi, time_limit=args.time, warm=warm, lb=lb_warm, workers=threads))
        except ImportError as e:
            print(f"[{name}] not available ({e})")

    print(f"\n-> {bppfi.file_name} | n_elements={bppfi.n_elements} | C={bppfi.C}  ===")
    print(f"L1={l1} |  L2={l2} |  First-Fit best={ub}")

    print_table(results)

    # Prints the best solution and lower bound found by the solvers, and if optimality is proven
    best_sol_n_bin = min(r.sol_n_bin for r in results if r.sol_n_bin >= 0)
    best_lb = max([lb] + [math.ceil(r.l_bound - 1e-6) for r in results if r.l_bound >= 0])   # Bins are integers
    is_optimal_sol = best_sol_n_bin <= best_lb
    print(f"\nNumber of best solution bin: {best_sol_n_bin:.0f} | lower bound: {best_lb} | optimality proven: {'YES' if is_optimal_sol else 'no'}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("instances", nargs="+")
    ap.add_argument("--solvers", nargs="*", default=["gurobi", "cpsat", "gurobi_opt"], choices=list(SOLVER))
    ap.add_argument("--time", type=int, default=180, help="seconds for each solver")
    ap.add_argument("--no-warm", action="store_true", help="do not pass the warm start to the solvers")
    ap.add_argument("--no-lb", action="store_true", help="do not pass the lower bound to the solvers")
    ap.add_argument("--threads", type=int, default=0, help="same number of threads for every solver")
    args = ap.parse_args()
    
    for p in args.instances: 
        run_instance(p, args)
