"""
Benchmark Runner for BPPFO.

Runs selected instances on heuristics and exact solvers,
supporting both Warm-Start and No-Warm-Start modes in a single run.
Includes:
  - Global solver warm-up at startup (loading DLLs and initializing memory pools)
  - Automatic double-run for fast instances (t < 2s) taking min(t1, t2) to eliminate OS noise
  - Automatic resume to prevent re-computing completed runs
  - Guaranteed execution within time budgets

Usage examples:
  python src/benchmark.py --preset 45 --time 60 --modes warm no_warm
  python src/benchmark.py --preset 45 --time 90
"""

import argparse
import csv
import glob
import json
import math
import os
import sys
import time
from pathlib import Path

# Ensure src/ is in sys.path
SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from utilities import read_bppfi
from solvers import solve_gurobi, solve_cpsat, solve_gurobi_opt, solve_cpsat_opt, best_upper, first_fit
from bounds import L1, L2
from models import Instance

SOLVER = {
    "gurobi": solve_gurobi,
    "cpsat": solve_cpsat,
    "gurobi_opt": solve_gurobi_opt,
    "cpsat_opt": solve_cpsat_opt,
}

# 45 balanced instances: exactly 3 per (n, class) combination (covering W1, W2, W4)
PRESET_45 = [
    # n = 50 (N1) - 3 per class
    "N1C1W1_CL1_1_3_A.BPPFI", "N1C2W2_CL1_1_3_A.BPPFI", "N1C3W4_CL1_1_3_A.BPPFI",  # cl 1
    "N1C1W1_CL1_1_5_A.BPPFI", "N1C2W2_CL1_1_5_A.BPPFI", "N1C3W4_CL1_1_5_A.BPPFI",  # cl 2
    "N1C1W1_CL2_1_5_A.BPPFI", "N1C2W2_CL2_1_5_A.BPPFI", "N1C3W4_CL2_1_5_A.BPPFI",  # cl 3
    "N1C1W1_CL2_3_3_A.BPPFI", "N1C2W2_CL2_3_3_A.BPPFI", "N1C3W4_CL2_3_3_A.BPPFI",  # cl 4
    "N1C1W1_CL2_3_4_A.BPPFI", "N1C2W2_CL2_3_4_A.BPPFI", "N1C3W4_CL2_3_4_A.BPPFI",  # cl 5

    # n = 100 (N2) - 3 per class
    "N2C1W1_CL1_1_3_A.BPPFI", "N2C2W2_CL1_1_3_A.BPPFI", "N2C3W4_CL1_1_3_A.BPPFI",  # cl 1
    "N2C1W1_CL1_1_5_A.BPPFI", "N2C2W2_CL1_1_5_A.BPPFI", "N2C3W4_CL1_1_5_A.BPPFI",  # cl 2
    "N2C1W1_CL2_1_5_A.BPPFI", "N2C2W2_CL2_1_5_A.BPPFI", "N2C3W4_CL2_1_5_A.BPPFI",  # cl 3
    "N2C1W1_CL2_3_3_A.BPPFI", "N2C2W2_CL2_3_3_A.BPPFI", "N2C3W4_CL2_3_3_A.BPPFI",  # cl 4
    "N2C1W1_CL2_3_4_A.BPPFI", "N2C2W2_CL2_3_4_A.BPPFI", "N2C3W4_CL2_3_4_A.BPPFI",  # cl 5

    # n = 200 (N3) - 3 per class
    "N3C1W1_CL1_1_3_A.BPPFI", "N3C2W2_CL1_1_3_A.BPPFI", "N3C3W4_CL1_1_3_A.BPPFI",  # cl 1
    "N3C1W1_CL1_1_5_A.BPPFI", "N3C2W2_CL1_1_5_A.BPPFI", "N3C3W4_CL1_1_5_A.BPPFI",  # cl 2
    "N3C1W1_CL2_1_5_A.BPPFI", "N3C2W2_CL2_1_5_A.BPPFI", "N3C3W4_CL2_1_5_A.BPPFI",  # cl 3
    "N3C1W1_CL2_3_3_A.BPPFI", "N3C2W2_CL2_3_3_A.BPPFI", "N3C3W4_CL2_3_3_A.BPPFI",  # cl 4
    "N3C1W1_CL2_3_4_A.BPPFI", "N3C2W2_CL2_3_4_A.BPPFI", "N3C3W4_CL2_3_4_A.BPPFI",  # cl 5
]

# 15 instances: 1 per (n, class)
PRESET_15 = [
    "N1C1W1_CL1_1_3_A.BPPFI", "N1C2W2_CL1_1_5_A.BPPFI", "N1C3W4_CL2_1_5_A.BPPFI", "N1C1W2_CL2_3_3_A.BPPFI", "N1C2W1_CL2_3_4_A.BPPFI",
    "N2C1W1_CL1_1_3_A.BPPFI", "N2C2W2_CL1_1_5_A.BPPFI", "N2C3W4_CL2_1_5_A.BPPFI", "N2C1W2_CL2_3_3_A.BPPFI", "N2C2W1_CL2_3_4_A.BPPFI",
    "N3C1W1_CL1_1_3_A.BPPFI", "N3C2W2_CL1_1_5_A.BPPFI", "N3C3W4_CL2_1_5_A.BPPFI", "N3C1W2_CL2_3_3_A.BPPFI", "N3C2W1_CL2_3_4_A.BPPFI",
]


def parse_instance_metadata(filename):
    base = Path(filename).stem
    parts = base.split("_")
    prefix = parts[0]
    n_code = prefix[:2]
    n_map = {"N1": 50, "N2": 100, "N3": 200}
    n = n_map.get(n_code, 0)

    cl_tag = f"{parts[1]}_{parts[2]}_{parts[3]}"
    class_map = {
        "CL1_1_3": 1,
        "CL1_1_5": 2,
        "CL2_1_5": 3,
        "CL2_3_3": 4,
        "CL2_3_4": 5,
    }
    class_id = class_map.get(cl_tag, 0)
    seed = parts[4] if len(parts) > 4 else "A"
    return n, class_id, seed, prefix


def perform_global_warmup(solvers):
    """
    Solves a tiny 5-element problem with each solver once.
    Loads DLLs, thread pools, and memory structures into RAM to avoid cold-start bias.
    """
    print("[*] Performing global warm-up of solvers (loading DLLs & cache)...", end="", flush=True)
    dummy_inst = Instance(
        file_name="dummy_warmup",
        n_elements=5,
        C=100,
        weight=[10, 15, 20, 25, 30],
        fragility=[50, 50, 60, 70, 80],
        elements_file_position=[0, 1, 2, 3, 4]
    )
    for s_name in solvers:
        fn = SOLVER.get(s_name)
        if fn:
            try:
                fn(dummy_inst, time_limit=2, warm=None, lb=None, workers=1)
            except Exception:
                pass
    print(" Done.\n")


def load_existing_results(csv_path):
    completed = set()
    if not os.path.exists(csv_path):
        return completed
    try:
        with open(csv_path, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                inst = row.get("instance")
                solv = row.get("solver")
                mode = row.get("mode") or "warm"
                if inst and solv:
                    completed.add((inst, solv, mode))
    except Exception as e:
        print(f"[!] Warning reading existing CSV {csv_path}: {e}")
    return completed


def ensure_csv_schema(csv_path, expected_headers):
    """
    Checks if an existing CSV file matches the expected headers.
    If it has the legacy 16-column schema (missing 'mode' and 'warm_start'),
    it migrates it in-place by adding default values ('warm', True).
    """
    if not os.path.exists(csv_path):
        return
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
    if not header:
        return
    if "mode" not in header or "warm_start" not in header:
        print(f"[*] Migrating legacy CSV {csv_path} to current schema (adding 'mode' and 'warm_start')...")
        rows = []
        with open(csv_path, "r", encoding="utf-8") as f:
            d_reader = csv.DictReader(f)
            for r in d_reader:
                migrated = {k: r.get(k, "") for k in expected_headers}
                migrated["mode"] = r.get("mode") or "warm"
                migrated["warm_start"] = r.get("warm_start") or "True"
                rows.append(migrated)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=expected_headers)
            writer.writeheader()
            writer.writerows(rows)
        print(f"[*] Successfully migrated {len(rows)} existing rows in {csv_path}.")


def get_instance_sort_key(path):
    filename = os.path.basename(path)
    n, class_id, seed, prefix = parse_instance_metadata(filename)
    return (n, class_id, prefix, seed, filename)


def run_benchmark(instance_paths, solvers, modes, time_limit, threads, no_lb, out_csv, out_json, resume=True):
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    csv_headers = [
        "instance", "n", "class", "seed", "C", "L1", "L2", "LB_initial", "UB_first_fit",
        "solver", "mode", "warm_start", "sol_n_bin", "l_bound", "gap", "status", "time_sec", "is_optimal"
    ]

    if resume:
        ensure_csv_schema(out_csv, csv_headers)

    completed_runs = load_existing_results(out_csv) if resume else set()
    if completed_runs:
        print(f"[*] Resume active: found {len(completed_runs)} already completed solver-mode runs.")

    file_exists = os.path.exists(out_csv)
    mode_str = "a" if resume else "w"
    csv_file = open(out_csv, mode=mode_str, newline="", encoding="utf-8")
    writer = csv.DictWriter(csv_file, fieldnames=csv_headers)
    if not file_exists or not resume:
        writer.writeheader()
        csv_file.flush()

    # Perform global warm-up
    perform_global_warmup(solvers)

    total_instances = len(instance_paths)
    total_expected_runs = total_instances * len(solvers) * len(modes)
    print(f"=======================================================")
    print(f" BPPFO Benchmark Execution")
    print(f" Total instances: {total_instances}")
    print(f" Solvers:         {', '.join(solvers)}")
    print(f" Modes:           {', '.join(modes)}")
    print(f" Time Limit:      {time_limit}s per solver run")
    print(f" Total runs:      {total_expected_runs}")
    print(f" Output CSV:      {out_csv}")
    print(f" Output JSON:     {out_json}")
    print(f"=======================================================\n")

    start_bench_time = time.time()
    instance_times = []

    try:
        for idx, path in enumerate(instance_paths, 1):
            filename = os.path.basename(path)
            n, class_id, seed, prefix = parse_instance_metadata(filename)

            # Check if all runs already done for this instance
            missing_runs = [(s, m) for s in solvers for m in modes if (filename, s, m) not in completed_runs]
            if not missing_runs:
                print(f"[{idx:2d}/{total_instances:2d}] {filename} (n={n}, cl={class_id}) -> All runs already completed. Skipping.")
                continue

            inst_t0 = time.time()
            print(f"[{idx:2d}/{total_instances:2d}] Running {filename} (n={n}, cl={class_id}) [{prefix}]...")

            try:
                bppfi = read_bppfi(path)
            except Exception as e:
                print(f"   [!] Error reading {path}: {e}")
                continue

            l1 = L1(bppfi)
            l2 = L2(bppfi)
            lb = max(l1, l2)

            bu_res = best_upper(bppfi, lb)
            bf_sol = bu_res.bin_composition
            ub = len(bf_sol)
            lb_warm = None if no_lb else lb

            for s_name in solvers:
                solver_fn = SOLVER.get(s_name)
                if not solver_fn:
                    continue

                for m in modes:
                    if (filename, s_name, m) in completed_runs:
                        print(f"   -> {s_name:<12} [{m:<7}]: [Already completed]")
                        continue

                    warm_arg = bf_sol if (m == "warm") else None
                    is_warm_bool = (m == "warm")

                    try:
                        # Run 1
                        res = solver_fn(bppfi, time_limit=time_limit, warm=warm_arg, lb=lb_warm, workers=threads)
                        wall_time = res.time

                        # If run was very fast (t < 2.0s), repeat once and take min(t1, t2)
                        # to eliminate transient OS noise and scheduling jitter
                        if wall_time < 2.0 and res.status in ["OPTIMAL", "HEURISTIC"]:
                            try:
                                res2 = solver_fn(bppfi, time_limit=time_limit, warm=warm_arg, lb=lb_warm, workers=threads)
                                if res2.status in ["OPTIMAL", "HEURISTIC"] and res2.time < wall_time:
                                    wall_time = res2.time
                                    res = res2
                            except Exception:
                                pass

                        # Optimality check: proven optimal by solver status, or found solution matching proven lower bound
                        if res.status == "OPTIMAL":
                            is_opt = True
                        elif res.sol_n_bin > 0:
                            best_lb_val = max(lb, math.ceil(res.l_bound - 1e-6) if res.l_bound >= 0 else lb)
                            is_opt = (res.sol_n_bin <= best_lb_val)
                        else:
                            is_opt = False

                        # Compute numerical gap percentage
                        if is_opt:
                            gap_val = 0.0
                        elif res.sol_n_bin > 0 and res.l_bound >= 0:
                            gap_val = round(max(0.0, 100.0 * (res.sol_n_bin - res.l_bound) / res.sol_n_bin), 4)
                        else:
                            gap_val = -1.0

                        row = {
                            "instance": filename,
                            "n": n,
                            "class": class_id,
                            "seed": seed,
                            "C": bppfi.C,
                            "L1": l1,
                            "L2": l2,
                            "LB_initial": lb,
                            "UB_first_fit": ub,
                            "solver": s_name,
                            "mode": m,
                            "warm_start": is_warm_bool,
                            "sol_n_bin": res.sol_n_bin,
                            "l_bound": round(res.l_bound, 4),
                            "gap": gap_val,
                            "status": res.status,
                            "time_sec": round(wall_time, 4),
                            "is_optimal": is_opt,
                        }
                        writer.writerow(row)
                        csv_file.flush()
                        completed_runs.add((filename, s_name, m))

                        opt_str = "OPT" if is_opt else "SUB"
                        gap_str = f"{gap_val:6.2f}%" if gap_val >= 0 else "   N/A"
                        print(f"   -> {s_name:<12} [{m:<7}]: bins={res.sol_n_bin:2.0f} | lb={res.l_bound:5.2f} | gap={gap_str} | time={wall_time:6.2f}s [{opt_str}]")

                    except Exception as e:
                        print(f"   -> {s_name:<12} [{m:<7}]: FAILED with error: {e}")

            inst_elapsed = time.time() - inst_t0
            instance_times.append(inst_elapsed)

            remaining_inst = total_instances - idx
            if instance_times and remaining_inst > 0:
                avg_time = sum(instance_times[-5:]) / min(len(instance_times), 5)
                est_remaining_min = (avg_time * remaining_inst) / 60
                print(f"       (Done in {inst_elapsed:.1f}s | Est. remaining: {est_remaining_min:.1f} min)")

    finally:
        csv_file.close()
        rebuild_json_from_csv(out_csv, out_json)

    total_time = time.time() - start_bench_time
    print(f"\n=======================================================")
    print(f" Benchmark completed in {total_time/60:.2f} minutes ({total_time/3600:.2f} hours).")
    print(f" Saved to:")
    print(f"  - {out_csv}")
    print(f"  - {out_json}")
    print(f" Run 'python src/compare_results.py' to view comparison tables.")
    print(f"=======================================================\n")


def rebuild_json_from_csv(csv_path, json_path):
    if not os.path.exists(csv_path):
        return
    data = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            inst = row["instance"]
            if inst not in data:
                data[inst] = {
                    "instance": inst,
                    "n": int(row["n"]),
                    "class": int(row["class"]),
                    "seed": row["seed"],
                    "C": int(row["C"]),
                    "L1": int(row["L1"]),
                    "L2": int(row["L2"]),
                    "LB_initial": int(row["LB_initial"]),
                    "UB_first_fit": int(row["UB_first_fit"]),
                    "runs": []
                }
            data[inst]["runs"].append({
                "solver": row["solver"],
                "mode": row.get("mode") or "warm",
                "warm_start": str(row.get("warm_start", "True")).strip().lower() in ["true", "1", "yes"],
                "sol_n_bin": float(row["sol_n_bin"]) if row.get("sol_n_bin") else -1.0,
                "l_bound": float(row["l_bound"]) if row.get("l_bound") else -1.0,
                "gap": float(row["gap"]) if row.get("gap") else -1.0,
                "status": row.get("status", ""),
                "time_sec": float(row["time_sec"]) if row.get("time_sec") else 0.0,
                "is_optimal": str(row.get("is_optimal", "")).strip().lower() in ["true", "1", "yes"]
            })
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump(list(data.values()), jf, indent=2)


def get_known_optima_from_benchmarks(results_dir):
    """Scans existing benchmark CSV files to identify instances with proven optimal solutions."""
    optima = {}
    csv_files = glob.glob(str(results_dir / "benchmark_results*.csv"))
    for f in csv_files:
        try:
            with open(f, "r", encoding="utf-8") as fp:
                for row in csv.DictReader(fp):
                    inst = row.get("instance")
                    is_opt = str(row.get("is_optimal", "")).strip().lower() in ["true", "1", "yes"]
                    u_val = float(row.get("sol_n_bin", -1))
                    if inst and is_opt and u_val > 0:
                        optima[inst] = int(round(u_val))
        except Exception:
            pass
    return optima


def run_heuristics_benchmark(instance_paths, out_csv=None):
    """
    Evaluates both constructive heuristics:
      1. First Fit (FF) with natural order (non-decreasing fragility)
      2. Best-Upper First Fit (BUFF) with 3 orderings
    Records execution times, results (UB), and percentage gaps from Lower Bound L2 and from proven optimum z* (if known).
    """
    results_dir = ROOT_DIR / "results"
    optima_map = get_known_optima_from_benchmarks(results_dir)

    if out_csv is None:
        out_csv = str(results_dir / "heuristic_results.csv")
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    headers = [
        "instance", "n", "class", "seed", "C",
        "L1", "L2", "LB_initial", "z_star", "is_opt_known",
        "ub_ff", "time_ff_sec", "time_ff_ms", "gap_l2_ff", "gap_opt_ff",
        "ub_bu", "time_bu_sec", "time_bu_ms", "gap_l2_bu", "gap_opt_bu"
    ]

    rows = []
    print("\n=======================================================")
    print(" BPPFO Heuristic Benchmark Execution (FF vs Best-Upper)")
    print(f" Total instances: {len(instance_paths)}")
    print(f" Output CSV:      {out_csv}")
    print("=======================================================\n")

    t_start = time.time()

    for idx, path in enumerate(instance_paths, 1):
        filename = os.path.basename(path)
        n, class_id, seed, prefix = parse_instance_metadata(filename)
        bppfi = read_bppfi(path)

        l1 = L1(bppfi)
        l2 = L2(bppfi)
        lb = max(l1, l2)

        z_star = optima_map.get(filename, None)
        is_opt_known = (z_star is not None)

        # Measure First Fit (with microsecond benchmark repetitions if execution is faster than 1ms)
        t0_ff = time.perf_counter()
        ff_bins = first_fit(bppfi)
        t_ff = time.perf_counter() - t0_ff
        if t_ff < 0.001:
            t0_ff = time.perf_counter()
            for _ in range(10):
                first_fit(bppfi)
            t_ff = (time.perf_counter() - t0_ff) / 10.0

        ub_ff = len(ff_bins)
        gap_l2_ff = round(100.0 * (ub_ff - l2) / ub_ff, 2)
        gap_opt_ff = round(100.0 * (ub_ff - z_star) / z_star, 2) if is_opt_known else ""

        # Measure Best-Upper First Fit
        t0_bu = time.perf_counter()
        bu_res = best_upper(bppfi, lb)
        t_bu = time.perf_counter() - t0_bu
        if t_bu < 0.001:
            t0_bu = time.perf_counter()
            for _ in range(10):
                best_upper(bppfi, lb)
            t_bu = (time.perf_counter() - t0_bu) / 10.0

        ub_bu = bu_res.sol_n_bin
        gap_l2_bu = round(100.0 * (ub_bu - l2) / ub_bu, 2)
        gap_opt_bu = round(100.0 * (ub_bu - z_star) / z_star, 2) if is_opt_known else ""

        row = {
            "instance": filename,
            "n": n,
            "class": class_id,
            "seed": seed,
            "C": bppfi.C,
            "L1": l1,
            "L2": l2,
            "LB_initial": lb,
            "z_star": z_star if is_opt_known else "",
            "is_opt_known": is_opt_known,
            "ub_ff": ub_ff,
            "time_ff_sec": round(t_ff, 6),
            "time_ff_ms": round(t_ff * 1000.0, 3),
            "gap_l2_ff": gap_l2_ff,
            "gap_opt_ff": gap_opt_ff,
            "ub_bu": ub_bu,
            "time_bu_sec": round(t_bu, 6),
            "time_bu_ms": round(t_bu * 1000.0, 3),
            "gap_l2_bu": gap_l2_bu,
            "gap_opt_bu": gap_opt_bu
        }
        rows.append(row)

        z_disp = f"z*={z_star:2d}" if is_opt_known else "z*=? "
        gap_opt_disp = f"{gap_opt_bu:5.2f}%" if is_opt_known else "  N/A "
        print(f"[{idx:2d}/{len(instance_paths)}] {filename} (n={n}, cl={class_id}) | L2={l2:2d} | {z_disp} | FF: {ub_ff:2d} ({t_ff*1000:5.2f}ms) | BU: {ub_bu:2d} ({t_bu*1000:5.2f}ms, gap_L2={gap_l2_bu:5.2f}%, gap_z*={gap_opt_disp})")

    existing_rows = {}
    if os.path.exists(out_csv):
        try:
            with open(out_csv, "r", encoding="utf-8") as fp:
                for r in csv.DictReader(fp):
                    if r.get("instance"):
                        existing_rows[r["instance"]] = r
        except Exception:
            pass

    for r in rows:
        existing_rows[r["instance"]] = r

    all_rows = list(existing_rows.values())
    all_rows.sort(key=lambda r: (int(r.get("n", 0)), int(r.get("class", 0)), r.get("instance", "")))

    with open(out_csv, "w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=headers)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\n[OK] Heuristic benchmark completed for {len(rows)} instances ({len(all_rows)} total in database) in {time.time()-t_start:.2f}s.")
    print(f"[*] Results saved to: {out_csv}\n")
    return rows


def main():
    parser = argparse.ArgumentParser(description="Run BPPFO benchmark with Warm and No-Warm modes.")
    parser.add_argument("--heuristics-only", action="store_true",
                        help="Run only the constructive heuristics (First-Fit and Best-Upper) on instances without invoking exact solvers")
    parser.add_argument("--no-heuristics", action="store_true",
                        help="Skip constructive heuristics benchmark")
    parser.add_argument("--preset", type=int, choices=[15, 45, 135], default=45,
                        help="Instance preset: 45 (recommended: 3 per class, max 3-4 hours), 15 (fast), 135 (full)")
    parser.add_argument("--instances", nargs="*", default=None,
                        help="Explicit list or glob pattern of instance files")
    parser.add_argument("--shards", type=int, default=1,
                        help="Total number of machines/shards to divide the workload (e.g. 2 for two PCs)")
    parser.add_argument("--shard", type=int, default=1,
                        help="Current machine shard ID (1-based index: 1 or 2, up to shards)")
    parser.add_argument("--solvers", nargs="+", default=["gurobi", "cpsat", "gurobi_opt"],
                        choices=list(SOLVER.keys()), help="Solvers to benchmark")
    parser.add_argument("--modes", nargs="+", default=["warm", "no_warm"],
                        choices=["warm", "no_warm"], help="Modes to run: warm, no_warm, or both (default: both)")
    parser.add_argument("--time", type=int, default=60, help="Time limit in seconds per solver per instance (default: 60)")
    parser.add_argument("--threads", type=int, default=1,
                        help="Threads per solver (default: 1 for deterministic paper comparison; 0 = all available)")
    parser.add_argument("--no-lb", action="store_true", help="Do not pass initial lower bound to solvers")
    parser.add_argument("--no-resume", action="store_true", help="Overwrite results and do not skip already computed runs")
    parser.add_argument("--output-csv", default=None,
                        help="Path to output CSV file (default: results/benchmark_results.csv or benchmark_results_shardX.csv)")
    parser.add_argument("--output-json", default=None,
                        help="Path to output JSON file (default: results/benchmark_results.json or benchmark_results_shardX.json)")

    args = parser.parse_args()

    instances_dir = ROOT_DIR / "data" / "InstancesBPPFO"

    if args.instances:
        instance_files = []
        for pattern in args.instances:
            matches = glob.glob(pattern)
            if not matches:
                matches = glob.glob(str(instances_dir / pattern))
            instance_files.extend(matches)
    elif args.preset == 45:
        instance_files = [str(instances_dir / f) for f in PRESET_45]
    elif args.preset == 15:
        instance_files = [str(instances_dir / f) for f in PRESET_15]
    elif args.preset == 135:
        instance_files = glob.glob(str(instances_dir / "*_A.BPPFI"))
    else:
        instance_files = [str(instances_dir / f) for f in PRESET_45]

    valid_files = [f for f in instance_files if os.path.isfile(f)]
    valid_files.sort(key=get_instance_sort_key)

    if not valid_files:
        print(f"Error: No valid instance files found in {instances_dir}")
        sys.exit(1)

    # Sharding logic: interleave instances across shards to ensure uniform distribution of difficulty
    if args.shards > 1:
        if not (1 <= args.shard <= args.shards):
            print(f"Error: --shard must be between 1 and {args.shards}")
            sys.exit(1)
        valid_files = valid_files[(args.shard - 1)::args.shards]
        print(f"[*] Shard {args.shard}/{args.shards} selected: {len(valid_files)} instances assigned to this machine.")

    # Run constructive heuristics benchmark automatically (fast sub-millisecond evaluation)
    h_csv = str(ROOT_DIR / "results" / "heuristic_results.csv")
    if not args.no_heuristics:
        run_heuristics_benchmark(valid_files, h_csv)

    # Handle heuristics-only execution
    if args.heuristics_only:
        return

    # Determine output file paths
    if args.output_csv is None:
        if args.shards > 1:
            out_csv = str(ROOT_DIR / "results" / f"benchmark_results_shard{args.shard}.csv")
        else:
            out_csv = str(ROOT_DIR / "results" / "benchmark_results.csv")
    else:
        out_csv = args.output_csv

    if args.output_json is None:
        if args.shards > 1:
            out_json = str(ROOT_DIR / "results" / f"benchmark_results_shard{args.shard}.json")
        else:
            out_json = str(ROOT_DIR / "results" / "benchmark_results.json")
    else:
        out_json = args.output_json

    # Run exact solvers benchmark
    run_benchmark(
        instance_paths=valid_files,
        solvers=args.solvers,
        modes=args.modes,
        time_limit=args.time,
        threads=args.threads,
        no_lb=args.no_lb,
        out_csv=out_csv,
        out_json=out_json,
        resume=(not args.no_resume),
    )

    # Refresh heuristic metrics with any newly certified optima from exact solvers
    if not args.no_heuristics:
        run_heuristics_benchmark(valid_files, h_csv)


if __name__ == "__main__":
    main()
