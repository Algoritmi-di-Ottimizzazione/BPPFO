# 📦 BPPFO Optimization Solver Framework

> Academic project for the course *Algoritmi di Ottimizzazione* at *Università degli Studi di Modena e Reggio Emilia (UNIMORE)*.
> Based on the scientific paper: **Clautiaux, Dell'Amico, Iori, Khanafer (2012)** - *"The Bin Packing Problem with Fragile Objects"*.

[![Python](https://img.shields.io/badge/Language-Python%203.10+-blue.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Gurobi](https://img.shields.io/badge/Solver-Gurobi-orange.svg)]()
[![OR-Tools](https://img.shields.io/badge/Solver-Google%20OR--Tools%20CP--SAT-red.svg)]()

---

## 🔍 Project Overview

This repository provides an optimization and benchmarking framework for the **Bin Packing Problem with Fragile Objects (BPPFO)**. In BPPFO, a set of items with given weights and individual fragility thresholds must be packed into identical containers (bins). The capacity of each bin is dynamically restricted by the fragility of the most fragile item assigned to it.

The primary objective is to find a feasible packing that minimizes the total number of bins used, respecting both bin capacity and fragility constraints.

---

## ⚙️ Implemented Methods and Solvers

The framework explores and benchmarks both exact mathematical programming and constraint programming formulations alongside heuristic and bounding techniques:

1. **Theoretical Lower Bounds (`src/bounds.py`):**
   - **$L_1$**: Basic continuous lower bound based on aggregate item weights and the maximum bin capacity $C$.
   - **$L_2$**: Advanced combinatorial lower bound computed via sequential greedy bin loading accounting for cumulative fragility constraints.

2. **Heuristics & Warm-Start (`src/solvers.py`):**
   - **First-Fit (`first_fit`)**: Multi-criteria greedy constructive algorithm exploring natural and sorted item permutations (non-decreasing fragility, non-increasing weight, and weight-to-fragility ratio).
   - **Best-Upper (`best_upper`)**: Advanced constructive heuristic selecting the best feasible partition across multiple ordering strategies to produce tight Upper Bounds ($UB$) in sub-millisecond runtimes.
   - **Warm-Start Mapping (`warm_values`)**: Projects heuristic bin partitions into full variable assignments for Gurobi MIP-starts (`y.Start`, `x.Start`) and CP-SAT search hints (`AddHint`).
   - **Heuristic Benchmarking (`--heuristics-only`)**: Standalone benchmark evaluating constructive heuristics, recording execution times in milliseconds, solution quality ($UB$), and percentage gaps from theoretical bound $L_2$ and proven global optima $z^*$.

3. **Exact Solvers (`src/solvers.py`):**
   - **Gurobi (`gurobi`)**: Baseline compact 0-1 ILP formulation.
   - **Gurobi Optimized (`gurobi_opt`)**: Enhanced with incompatible-pair pre-filtering, leader branching priorities (`BranchPriority`), upper bound cutoff, global surrogate capacity cuts, and aggressive presolve/cuts parameters (`MIPFocus=2`).
   - **Google OR-Tools CP-SAT (`cpsat`)**: Baseline Constraint Programming formulation with boolean variables and implications.
   - **CP-SAT Optimized (`cpsat_opt`)**: Enhanced with pre-filtered pair variables, global capacity cuts, LP linearization level 2, and active-only hint injection.

---

## 📂 Repository Structure

```text
├── data/
│   └── InstancesBPPFO/                         # 675 benchmark instances (N1=50, N2=100, N3=200, Classes 1-5)
├── docs/
│   ├── BPPFO_Presentation.pdf                  # Project presentation slides
│   ├── BPPFO_report_GScollo_RCimino.pdf        # Final project report
│   └── ClautiauxDellamicoIoriKhanafer2012.pdf  # Reference research paper
├── results/
│   ├── comparison_summary.md                   # Cross-strategy synthesis (1 thread vs 16 threads vs --no-lb)
│   ├── comparison_paper_threads-1.md           # Markdown report vs Clautiaux et al. (2012) (Threads=1, with LB)
│   ├── comparison_paper_threads-16.md          # Markdown report vs Clautiaux et al. (2012) (Threads=16, with LB)
│   ├── comparison_paper_no_lb_threads-16.md    # Markdown report vs Clautiaux et al. (2012) (Threads=16, --no-lb)
│   ├── benchmark_results*.csv                  # Raw benchmark execution metrics (ignored via .gitignore)
│   └── *_heuristics.csv                        # Raw heuristic benchmark metrics (ignored via .gitignore)
├── src/
│   ├── benchmark.py                            # Automated benchmark runner (warm/cold-start, resume, sharding, heuristics-only)
│   ├── bounds.py                               # Theoretical lower bounds (L1, L2)
│   ├── compare_results.py                      # Comparison report generator vs paper CPLEX & heuristic analysis
│   ├── main.py                                 # Single instance solver CLI and inspector
│   ├── models.py                               # Data structures (Instance, Result)
│   ├── solvers.py                              # Solvers implementation (heuristics, Gurobi, CP-SAT)
│   └── utilities.py                            # File parser, solution validator, gap calculator
├── .gitignore                                  # Excludes environments, caches, and raw benchmark datasets (*.csv, *.json)
├── LICENSE
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

Install Python 3.10+ and the required solver dependencies:

```bash
pip install gurobipy ortools
```

*(Note: A valid Gurobi license is required for Gurobi solvers; OR-Tools CP-SAT is fully open-source and ready to run).*

---

### Usage Examples

#### 1. Solve a Single Instance (`src/main.py`)
Run all solvers or a specific subset on an individual problem instance:

```bash
# Run Gurobi and CP-SAT with default warm-start
python src/main.py data/InstancesBPPFO/N1C1W1_CL1_1_3_A.BPPFI --solvers gurobi cpsat gurobi_opt

# Run without warm-start and with a 30-second time limit per solver
python src/main.py data/InstancesBPPFO/N2C1W1_CL1_1_3_A.BPPFI --no-warm --time 30
```

#### 2. Run Comprehensive Benchmarks (`src/benchmark.py`)
Executes selected instances across chosen solvers in both **Warm-Start** and **No-Warm-Start** modes, automatically evaluating constructive heuristics as well:

```bash
# Recommended: 45 balanced instances (3 per class), 360s timeout, single-thread, both modes
python src/benchmark.py --preset 45 --time 360 --threads 1 --modes warm no_warm

# Fast verification: 15 instances (1 per class), 30s timeout
python src/benchmark.py --preset 15 --time 30

# Standalone heuristic benchmark (First-Fit & Best-Upper without exact solvers)
python src/benchmark.py --heuristics-only --preset 45

# Multi-thread run with unified output naming (generates .csv, .json, and _heuristics.csv)
python src/benchmark.py --preset 45 --threads 16 --time 360 --output-files results/benchmark_results_threads-16

# Multi-PC / Sharded execution (e.g., machine 1 of 2)
python src/benchmark.py --preset 45 --shards 2 --shard 1
```

Features:
- **Unified Output Naming (`--output-files`)**: Single flag specifying the base path/name for `.csv`, `.json`, and `*_heuristics.csv` output files.
- **Automatic Heuristic Profiling**: Evaluates constructive heuristics (First-Fit and Best-Upper) upfront, populating `*_heuristics.csv` and refreshing optimality gaps when solvers certify new optima (can be skipped via `--no-heuristics`).
- **Heuristics-Only Mode**: Standalone runner (`--heuristics-only`) benchmarking constructive heuristics in milliseconds without launching exact solvers.
- **Automatic Resume**: Skips runs that have already been completed in existing result files.
- **Double-Run Noise Elimination**: Automatically repeats runs that terminate in $< 2$ seconds and records $\min(t_1, t_2)$ to avoid transient OS jitter.
- **Multi-PC Sharding**: Distributes instance evaluation across separate machines with automatic workload partitioning (`--shards` and `--shard`).
- **Graceful Interruption**: Guarantees CSV and JSON integrity even when interrupted with `Ctrl+C`.

#### 3. Compare Results Against Paper CPLEX (`src/compare_results.py`)
Aggregates benchmark outputs (supporting sharded runs `benchmark_results_shard*.csv` and `heuristic_results.csv`) and produces an in-depth comparative Markdown report against Clautiaux et al. (2012):

```bash
python src/compare_results.py --input results/benchmark_results_threads-16.csv --markdown results/comparison_paper_threads-16.md
```

The resulting report is automatically formatted and saved to the specified Markdown file (default: `results/comparison_paper.md`), featuring:
- **Instance Mapping Table**: Parameters ($W1, W2, W4$, $C$), theoretical bounds ($L_2$), certified optima ($z^*$), and Best-Upper heuristic results for all 45 benchmark instances.
- **Heuristic Performance Analysis**: Sub-millisecond runtime profiles, average Upper Bounds ($UB$), and percentage gap evaluations from both theoretical bound $L_2$ and known optima $z^*$.
- **Global Synthesis Tables**: Aggregated performance by size ($n=50, 100, 200$) and overall totals for both Warm-Start and No-Warm-Start configurations.
- **Detailed Class Comparisons**: Class-by-class evaluation across all 15 problem classes ($cl = 1 \dots 5$) comparing proven optima percentages, CPU runtimes, and residual gaps.
- **Mathematical Bound Analytics**: Detailed comparison of average lower bounds ($L$), upper bounds ($U$), and relative optimality gaps ($gap\%$).
- **Warm-Start Impact Assessment**: Quantitative evaluation of initial solution injection vs. cold start (runtime speedup factor, gap contraction, and delta in proven global optima).

---

## 👥 Authors

* **Raffaele Cimino** - *Student ID: 230564* - [GitHub](https://github.com/Rafxf04)
* **Gianluca Scollo** - *Student ID: 232385* - [GitHub](https://github.com/GianlucaScollo)

---
*Academic project developed for study purposes.*
