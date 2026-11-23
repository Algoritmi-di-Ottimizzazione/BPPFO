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
   - **$L_1$**: Basic lower bound based on the aggregate weight-to-fragility ratio.
   - **$L_2$**: Advanced bound computed via sequential bin loading.

2. **Heuristics & Warm-Start (`src/solvers.py`):**
   - **First-Fit**: Multi-criteria greedy packing exploring different sort permutations (non-decreasing fragility, non-increasing weight, and fragility-to-weight ratio).
   - **Best-Upper (`best_upper`)**: Selects the best partition among all heuristic strategies.
   - **Warm-Start Mapping (`warm_values`)**: Projects heuristic bin partitions into full variable assignments for Gurobi MIP-starts and CP-SAT search hints.

3. **Exact Solvers (`src/solvers.py`):**
   - **Gurobi (`gurobi`)**: Baseline compact 0-1 ILP formulation.
   - **Gurobi Optimized (`gurobi_opt`)**: Enhanced with incompatible-pair pre-filtering, leader branching priorities (`BranchPriority`), upper bound cutoff, global surrogate capacity cuts, and aggressive presolve/cuts parameters (`MIPFocus=2`).
   - **Google OR-Tools CP-SAT (`cpsat`)**: Baseline Constraint Programming formulation with boolean variables and implications.
   - **CP-SAT Optimized (`cpsat_opt`)**: Enhanced with pre-filtered pair variables, global capacity cuts, LP linearization level 2, and active-only hint injection.

---

## 📂 Repository Structure

```text
├── data/
│   └── InstancesBPPFO/        # 675 benchmark instances (N1=50, N2=100, N3=200, Classes 1-5)
├── docs/
│   └── ClautiauxDellamicoIoriKhanafer2012.pdf  # Reference research paper
├── results/
│   ├── benchmark_results.csv  # Benchmark execution metrics (raw CSV)
│   ├── benchmark_results.json # Structured benchmark database (JSON)
│   └── comparison_paper.md    # Markdown comparison report vs CPLEX paper results
├── src/
│   ├── benchmark.py           # Automated benchmark runner (warm/no-warm, resume, sharding)
│   ├── bounds.py              # Theoretical lower bounds (L1, L2)
│   ├── compare_results.py     # Comparison generator vs paper CPLEX metrics
│   ├── main.py                # Single instance solver CLI and inspector
│   ├── models.py              # Data structures (Instance, Result)
│   ├── solvers.py             # Solvers implementation (heuristics, Gurobi, CP-SAT)
│   └── utilities.py           # File parser, solution validator, gap calculator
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
Executes selected instances across chosen solvers in both **Warm-Start** and **No-Warm-Start** modes:

```bash
# Recommended: 45 balanced instances (3 per class), 60s timeout, both modes
python src/benchmark.py --preset 45 --time 60 --modes warm no_warm

# Fast verification: 15 instances (1 per class)
python src/benchmark.py --preset 15 --time 30

# Multi-PC / Sharded execution (e.g., machine 1 of 2)
python src/benchmark.py --preset 45 --shards 2 --shard 1
```

Features:
- **Automatic Resume**: Skips runs that have already been completed in existing result files.
- **Double-Run Noise Elimination**: Automatically repeats runs that terminate in $< 2$ seconds and records $\min(t_1, t_2)$ to avoid transient OS jitter.
- **Graceful Interruption**: Guarantees CSV and JSON integrity even when interrupted with `Ctrl+C`.

#### 3. Compare Results Against Paper CPLEX (`src/compare_results.py`)
Generates structured Markdown comparison tables evaluating proven optima, runtimes, bounds ($L$, $U$, $gap\%$), and quantifying warm-start speedup against Clautiaux et al. (2012):

```bash
python src/compare_results.py
```

The output report is automatically updated in `results/comparison_paper.md`.

---

## 👥 Authors

* **Raffaele Cimino** - *Student ID: 230564* - [GitHub](https://github.com/Rafxf04)
* **Gianluca Scollo** - *Student ID: 187575* - [GitHub](https://github.com/GianlucaScollo)

---
*Academic project developed for study purposes.*
