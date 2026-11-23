"""
Compare BPPFO Benchmark Results with Clautiaux et al. (2012) Paper.

Reads results from benchmark_results.csv, supporting both Warm-Start and No-Warm-Start runs.
Formats comparison tables against the paper's CPLEX results and evaluates the exact
impact of the warm-start heuristic.

Usage:
  python src/compare_results.py
  python src/compare_results.py --input results/benchmark_results.csv --markdown results/comparison_paper.md
"""

import argparse
import csv
import glob
import os
import sys
from collections import defaultdict
from pathlib import Path

PAPER_CPLEX_RESULTS = {
    (50, 1):  {"L": 13.24, "U": 13.24, "gap": 0.00, "sec": 57.89,   "opt": 45, "total": 45},
    (50, 2):  {"L": 8.93,  "U": 8.93,  "gap": 0.00, "sec": 4.45,    "opt": 45, "total": 45},
    (50, 3):  {"L": 11.60, "U": 11.62, "gap": 0.17, "sec": 125.74,  "opt": 44, "total": 45},
    (50, 4):  {"L": 11.62, "U": 11.64, "gap": 0.19, "sec": 116.73,  "opt": 44, "total": 45},
    (50, 5):  {"L": 10.33, "U": 10.36, "gap": 0.19, "sec": 91.88,   "opt": 44, "total": 45},

    (100, 1): {"L": 25.62, "U": 26.09, "gap": 1.85, "sec": 1877.25, "opt": 24, "total": 45},
    (100, 2): {"L": 17.60, "U": 18.00, "gap": 2.18, "sec": 1746.11, "opt": 27, "total": 45},
    (100, 3): {"L": 23.78, "U": 24.38, "gap": 2.43, "sec": 2599.56, "opt": 18, "total": 45},
    (100, 4): {"L": 23.07, "U": 23.82, "gap": 3.22, "sec": 2842.85, "opt": 12, "total": 45},
    (100, 5): {"L": 20.02, "U": 20.47, "gap": 2.07, "sec": 1987.25, "opt": 25, "total": 45},

    (200, 1): {"L": 49.29, "U": 51.02, "gap": 3.44, "sec": 3600.08, "opt": 0,  "total": 45},
    (200, 2): {"L": 33.18, "U": 34.56, "gap": 3.93, "sec": 3459.92, "opt": 2,  "total": 45},
    (200, 3): {"L": 44.82, "U": 46.89, "gap": 4.42, "sec": 3600.08, "opt": 0,  "total": 45},
    (200, 4): {"L": 44.44, "U": 46.44, "gap": 4.33, "sec": 3600.07, "opt": 0,  "total": 45},
    (200, 5): {"L": 39.11, "U": 40.98, "gap": 4.53, "sec": 3600.08, "opt": 0,  "total": 45},
}


def sort_solver_keys(keys):
    """Sorts keys so that for each solver, warm comes before no_warm."""
    def key_order(k):
        for mode_suffix, m_idx in [("_warm", 0), ("_no_warm", 1)]:
            if k.endswith(mode_suffix):
                s_name = k[:-len(mode_suffix)]
                return (s_name, m_idx)
        return (k, 0)
    return sorted(keys, key=key_order)


def format_col_name(k):
    return k.replace("_no_warm", " (no-warm)").replace("_warm", " (warm)")


def load_benchmark_data(csv_paths):
    if isinstance(csv_paths, (str, Path)):
        csv_paths = [csv_paths]

    existing_files = [str(p) for p in csv_paths if os.path.exists(p)]
    if not existing_files:
        print(f"Error: no benchmark result CSV files found in {csv_paths}. Run benchmark.py first!")
        sys.exit(1)

    print(f"[*] Loading results from {len(existing_files)} file(s): {', '.join(os.path.basename(f) for f in existing_files)}")

    grouped = defaultdict(lambda: defaultdict(list))
    all_keys = []
    seen_runs = set()

    for file_path in existing_files:
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                inst = row.get("instance")
                solver = row.get("solver")
                if not inst or not solver:
                    continue

                mode = row.get("mode") or "warm"
                run_id = (inst, solver, mode)
                if run_id in seen_runs:
                    continue
                seen_runs.add(run_id)

                n = int(row["n"])
                cl = int(row["class"])
                key = f"{solver}_{mode}" if mode else solver
                if key not in all_keys:
                    all_keys.append(key)

                row["sol_n_bin"] = float(row["sol_n_bin"]) if row.get("sol_n_bin") else -1.0
                row["l_bound"] = float(row["l_bound"]) if row.get("l_bound") else -1.0
                row["gap"] = float(row["gap"]) if row.get("gap") else -1.0
                row["time_sec"] = float(row["time_sec"]) if row.get("time_sec") else 0.0
                row["is_optimal"] = str(row.get("is_optimal", "")).strip().lower() in ["true", "1", "yes"]

                grouped[(n, cl)][key].append(row)

    sorted_keys = sort_solver_keys(all_keys)
    return grouped, sorted_keys


def compute_group_stats(rows):
    if not rows:
        return {
            "L": 0.0, "U": 0.0, "gap": 0.0, "sec": 0.0,
            "opt": 0, "count": 0, "valid_gap_count": 0, "gap_sum": 0.0
        }

    count = len(rows)
    valid_l = [r["l_bound"] for r in rows if r["l_bound"] >= 0]
    valid_u = [r["sol_n_bin"] for r in rows if r["sol_n_bin"] > 0]
    valid_gaps = [r["gap"] for r in rows if r["gap"] >= 0]

    avg_l = sum(valid_l) / len(valid_l) if valid_l else 0.0
    avg_u = sum(valid_u) / len(valid_u) if valid_u else 0.0
    avg_gap = sum(valid_gaps) / len(valid_gaps) if valid_gaps else -1.0
    avg_sec = sum(r["time_sec"] for r in rows) / count
    opt_count = sum(1 for r in rows if r["is_optimal"])

    return {
        "L": avg_l,
        "U": avg_u,
        "gap": avg_gap,
        "sec": avg_sec,
        "opt": opt_count,
        "count": count,
        "valid_gap_count": len(valid_gaps),
        "gap_sum": sum(valid_gaps)
    }


def generate_comparison(grouped, keys, markdown_out=None):
    lines = []

    lines.append("# 📊 BPPFO Experimental Benchmark Comparison vs Clautiaux et al. (2012)\n")
    lines.append("> **Reference Paper**: *Clautiaux, Dell'Amico, Iori, Khanafer (2012)* - Compact Formulation on CPLEX (TL: 3600s).\n")

    # 1. Overview Table: Proven Optima and Execution Times
    lines.append("## 1. Proven Optima and Execution Times\n")

    header_cols = ["$n$", "$cl$", "Paper CPLEX (opt)", "Paper sec"]
    for k in keys:
        display_name = format_col_name(k)
        header_cols.extend([f"{display_name} opt (%)", f"{display_name} sec"])

    lines.append("| " + " | ".join(header_cols) + " |")
    lines.append("| " + " | ".join([":---:" if i < 2 else "---:" for i in range(len(header_cols))]) + " |")

    groups = sorted(PAPER_CPLEX_RESULTS.keys())
    n_groups = [50, 100, 200]

    agg_by_n = {
        n_val: {
            "paper": {"opt": 0, "total": 0, "sec_sum": 0.0, "gap_sum": 0.0},
            "solvers": {k: {"opt": 0, "total": 0, "time_sum": 0.0, "gap_sum": 0.0, "gap_count": 0} for k in keys}
        }
        for n_val in n_groups
    }

    total_paper = {"opt": 0, "total": 0, "sec_sum": 0.0, "gap_sum": 0.0}
    total_solvers = {k: {"opt": 0, "total": 0, "time_sum": 0.0, "gap_sum": 0.0, "gap_count": 0} for k in keys}

    for n, cl in groups:
        paper = PAPER_CPLEX_RESULTS[(n, cl)]
        total_paper["opt"] += paper["opt"]
        total_paper["total"] += paper["total"]
        total_paper["sec_sum"] += paper["sec"]
        total_paper["gap_sum"] += paper["gap"]

        agg_by_n[n]["paper"]["opt"] += paper["opt"]
        agg_by_n[n]["paper"]["total"] += paper["total"]
        agg_by_n[n]["paper"]["sec_sum"] += paper["sec"]
        agg_by_n[n]["paper"]["gap_sum"] += paper["gap"]

        paper_pct = (paper["opt"] / paper["total"]) * 100
        row_cols = [str(n), str(cl), f"{paper['opt']}/{paper['total']} ({paper_pct:.0f}%)", f"{paper['sec']:.1f}s"]

        for k in keys:
            rows = grouped.get((n, cl), {}).get(k, [])
            st = compute_group_stats(rows)
            if st["count"] > 0:
                s_pct = (st["opt"] / st["count"]) * 100
                row_cols.append(f"**{st['opt']}/{st['count']} ({s_pct:.0f}%)**")
                row_cols.append(f"{st['sec']:.2f}s")

                for target in [agg_by_n[n]["solvers"][k], total_solvers[k]]:
                    target["opt"] += st["opt"]
                    target["total"] += st["count"]
                    target["time_sum"] += st["sec"] * st["count"]
                    target["gap_sum"] += st["gap_sum"]
                    target["gap_count"] += st["valid_gap_count"]
            else:
                row_cols.extend(["-", "-"])

        lines.append("| " + " | ".join(row_cols) + " |")

    # Subtotals Table
    lines.append("\n### Subtotals by Problem Size $n$\n")
    sub_headers = ["Size ($n$)", "Paper CPLEX opt", "Paper avg sec", "Paper avg gap%"]
    for k in keys:
        display_name = format_col_name(k)
        sub_headers.extend([f"{display_name} opt (%)", f"{display_name} avg sec", f"{display_name} avg gap%"])

    lines.append("| " + " | ".join(sub_headers) + " |")
    lines.append("| " + " | ".join([":---:" if i == 0 else "---:" for i in range(len(sub_headers))]) + " |")

    for n_val in n_groups:
        p_agg = agg_by_n[n_val]["paper"]
        p_pct = (p_agg["opt"] / p_agg["total"]) * 100
        p_gap = p_agg["gap_sum"] / 5.0
        row = [f"**n = {n_val}**", f"{p_agg['opt']}/{p_agg['total']} ({p_pct:.1f}%)", f"{p_agg['sec_sum']/5:.1f}s", f"{p_gap:.2f}%"]

        for k in keys:
            s_agg = agg_by_n[n_val]["solvers"][k]
            if s_agg["total"] > 0:
                spct = (s_agg["opt"] / s_agg["total"]) * 100
                avg_time = s_agg["time_sum"] / s_agg["total"]
                avg_gap = (s_agg["gap_sum"] / s_agg["gap_count"]) if s_agg["gap_count"] > 0 else 0.0
                row.extend([f"**{s_agg['opt']}/{s_agg['total']} ({spct:.1f}%)**", f"{avg_time:.2f}s", f"{avg_gap:.2f}%"])
            else:
                row.extend(["-", "-", "-"])
        lines.append("| " + " | ".join(row) + " |")

    # Total Overall Row
    tot_p_pct = (total_paper["opt"] / total_paper["total"]) * 100
    tot_p_gap = total_paper["gap_sum"] / 15.0
    tot_row = [
        "**OVERALL TOTAL**",
        f"**{total_paper['opt']}/{total_paper['total']} ({tot_p_pct:.1f}%)**",
        f"**{total_paper['sec_sum']/15:.1f}s**",
        f"**{tot_p_gap:.2f}%**"
    ]
    for k in keys:
        stot = total_solvers[k]
        if stot["total"] > 0:
            spct = (stot["opt"] / stot["total"]) * 100
            avg_time = stot["time_sum"] / stot["total"]
            avg_gap = (stot["gap_sum"] / stot["gap_count"]) if stot["gap_count"] > 0 else 0.0
            tot_row.extend([f"**{stot['opt']}/{stot['total']} ({spct:.1f}%)**", f"**{avg_time:.2f}s**", f"**{avg_gap:.2f}%**"])
        else:
            tot_row.extend(["-", "-", "-"])
    lines.append("| " + " | ".join(tot_row) + " |\n")

    # 2. Detailed Bounds Comparison Table: L, U, Gap%
    lines.append("## 2. Average Bounds and Gaps by Class (Paper CPLEX vs Solvers)\n")
    bounds_headers = ["$n$", "$cl$", "Paper L", "Paper U", "Paper gap%"]
    for k in keys:
        display_name = format_col_name(k)
        bounds_headers.extend([f"{display_name} L", f"{display_name} U", f"{display_name} gap%"])

    lines.append("| " + " | ".join(bounds_headers) + " |")
    lines.append("| " + " | ".join([":---:" if i < 2 else "---:" for i in range(len(bounds_headers))]) + " |")

    for n, cl in groups:
        paper = PAPER_CPLEX_RESULTS[(n, cl)]
        b_cols = [str(n), str(cl), f"{paper['L']:.2f}", f"{paper['U']:.2f}", f"{paper['gap']:.2f}%"]
        for k in keys:
            rows = grouped.get((n, cl), {}).get(k, [])
            st = compute_group_stats(rows)
            if st["count"] > 0:
                gap_display = f"{st['gap']:.2f}%" if st["gap"] >= 0 else "N/A"
                b_cols.extend([f"{st['L']:.2f}", f"{st['U']:.2f}", gap_display])
            else:
                b_cols.extend(["-", "-", "-"])
        lines.append("| " + " | ".join(b_cols) + " |")

    # 3. Warm-Start vs Cold-Start Impact Analysis (if applicable)
    solvers_with_both_modes = []
    base_solvers = set()
    for k in keys:
        if k.endswith("_warm") and not k.endswith("_no_warm"):
            base_solvers.add(k[:-5])
    for s in sorted(base_solvers):
        if f"{s}_warm" in keys and f"{s}_no_warm" in keys:
            solvers_with_both_modes.append(s)

    if solvers_with_both_modes:
        lines.append("\n## 3. Warm-Start vs Cold-Start Impact Analysis\n")
        lines.append("| Solver | Warm Opt | No-Warm Opt | Extra Optima Proven | Warm Avg Sec | No-Warm Avg Sec | Time Speedup | Warm Avg Gap% | No-Warm Avg Gap% | Gap Reduction |\n")
        lines.append("| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |\n")

        for s in solvers_with_both_modes:
            w_tot = total_solvers[f"{s}_warm"]
            nw_tot = total_solvers[f"{s}_no_warm"]

            w_opt_str = f"{w_tot['opt']}/{w_tot['total']}"
            nw_opt_str = f"{nw_tot['opt']}/{nw_tot['total']}"
            extra_opt = w_tot["opt"] - nw_tot["opt"]
            extra_opt_str = f"+{extra_opt}" if extra_opt > 0 else f"{extra_opt}"

            w_time = (w_tot["time_sum"] / w_tot["total"]) if w_tot["total"] > 0 else 0.0
            nw_time = (nw_tot["time_sum"] / nw_tot["total"]) if nw_tot["total"] > 0 else 0.0
            speedup = (nw_time / w_time) if w_time > 0 else 1.0

            w_gap = (w_tot["gap_sum"] / w_tot["gap_count"]) if w_tot["gap_count"] > 0 else 0.0
            nw_gap = (nw_tot["gap_sum"] / nw_tot["gap_count"]) if nw_tot["gap_count"] > 0 else 0.0
            gap_diff = nw_gap - w_gap

            lines.append(
                f"| **{s}** | {w_opt_str} | {nw_opt_str} | **{extra_opt_str}** | "
                f"{w_time:.2f}s | {nw_time:.2f}s | **{speedup:.2f}x** | "
                f"{w_gap:.2f}% | {nw_gap:.2f}% | **-{gap_diff:.2f}%** |"
            )

    content = "\n".join(lines)
    print("\n" + content + "\n")

    if markdown_out:
        os.makedirs(os.path.dirname(markdown_out), exist_ok=True)
        with open(markdown_out, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[*] Markdown report successfully exported to: {markdown_out}")


def main():
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Compare BPPFO benchmark with paper results.")
    parser.add_argument("--input", nargs="*", default=None,
                        help="Path to input CSV benchmark results (accepts multiple files or shards)")
    parser.add_argument("--markdown", default=str(root / "results" / "comparison_paper.md"),
                        help="Path to output markdown report file")

    args = parser.parse_args()

    results_dir = root / "results"
    input_files = []

    if args.input:
        for item in args.input:
            matches = glob.glob(item)
            if matches:
                input_files.extend(matches)
            else:
                input_files.append(item)
    else:
        # Auto-detect: if benchmark_results.csv exists, use it; otherwise search for shard files
        default_csv = results_dir / "benchmark_results.csv"
        shard_files = sorted(glob.glob(str(results_dir / "benchmark_results_shard*.csv")))
        if default_csv.exists() and not shard_files:
            input_files = [str(default_csv)]
        elif shard_files:
            input_files = shard_files
        else:
            input_files = [str(default_csv)]

    grouped, keys = load_benchmark_data(input_files)
    generate_comparison(grouped, keys, args.markdown)


if __name__ == "__main__":
    main()
