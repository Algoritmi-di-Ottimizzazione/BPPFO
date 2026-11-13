# 📦 BPPFO Optimization Solver Framework

> University exam project for the course *[Algoritmi di Ottimizzazione]* at *[University Of Modena and Reggio Emilia (UNIMORE)]*.

[![Python/AMPL/GAMS](https://img.shields.io/badge/Language-AMPL%20%2F%20Python-blue)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Completed-success)]()

## 🔍 Project Overview
This repository contains the study, mathematical modeling, and computational implementation of the **Bin Packing Problem with Fragile Objects (BPPFO)**. The main objective is to evaluate the effectiveness of different optimization approaches by leveraging various available solvers (both commercial and open-source) to find the optimal assignment of items while minimizing the number of containers and respecting fragility constraints.

## ⚙️ Methodologies and Solvers Used
The project explores and compares several solution methods:
* **Mathematical Models:** Mixed-Integer Linear Programming (MILP) formulations.
* **Solvers:** Tests performed using solvers such as:
  * *[CP-SAT (OR-TOOLS)/ Gurobi]*
* **Heuristics / Metaheuristics:** *(First-Fit and Best-Upper-First-Fit heuristics for upper bounds).*

## 📂 Repository Structure
```text
├── data/              # Test instances and benchmark datasets
├── models/            # Modeling files (e.g., .mod, .py, .dat)
├── results/           # Solver outputs, logs, and exported results
├── docs/              # Technical report of the exam project and documentation
└── README.md
```

## 🚀 Getting Started

### Prerequisites
Make sure you have your development environment and required solvers installed:
* *[Python / AMPL / GAMS / etc.]*
* Access to configured solvers (e.g., local execution or via NEOS Server).

### Running a Model
1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/repository-name.git
   cd repository-name
   ```
2. Run the main script or execute the model using your solver:
   ```bash
   # Example command
   glpsol -m models/bppfo.mod -d data/instance1.dat
   ```

## 📊 Results and Benchmarks
Tests conducted across different instance sizes allowed for the comparison of:
* **Computation time (CPU Time)** between commercial and open-source solvers.
* **Solution quality** (Linearization gap and lower/upper bounds).

For a detailed analysis, please refer to the [Technical Report (PDF)](docs/report.pdf) included in the `docs` folder.

## 👥 Authors
* **[Raffaele Cimino]** - *Student ID: 230564* - [GitHub](https://github.com/Rafxf04)
* **[Gianluca Scollo]** - *Student ID: 187575* - [GitHub](https://github.com/GianlucaScollo)

---
*Academic project developed for study purposes.*
