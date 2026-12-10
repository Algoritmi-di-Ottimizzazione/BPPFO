# 📊 Sintesi Comparativa delle Tre Strategie di Test (BPPFO)

Confronto ad alto livello tra le tre configurazioni sperimentali testate sulle 45 istanze bilanciate del benchmark (Time Limit: **360s** per istanza), rispetto al riferimento di letteratura *Clautiaux et al. (2012)* (**330/675 ottimi — 48.9%**, tempo medio **1954.0s**, gap medio **2.20%** su CPLEX 12 a 1 thread con TL 3600s).

Report dettagliati di riferimento:

- [comparison_paper_threads-1.md](comparison_paper_threads-1.md) — `Threads = 1`, con Lower Bound iniziale ($L_2$)
- [comparison_paper_threads-16.md](comparison_paper_threads-16.md) — `Threads = 16`, con Lower Bound iniziale ($L_2$)
- [comparison_paper_no_lb_threads-16.md](comparison_paper_no_lb_threads-16.md) — `Threads = 16`, senza Lower Bound iniziale (`--no-lb`)

---

## 1. Tabella Riassuntiva: Confronto per Strategia e Modalità

### 1.1 Modalità Standard (con Warm-Start Best-Upper First-Fit)

| Strategia di Test | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Opt ottimi (x/y, %) | Gurobi Opt t medio (s) | Gurobi Opt gap medio (%) |
| :--- | :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: | ---: |
| **1 Thread + LB ($L_2$)** | 22/45 (48.9%) | 189.40s | 1.80% | 20/45 (44.4%) | 214.55s | 2.16% | **27/45 (60.0%)** | 156.74s | 1.36% |
| **16 Thread + LB ($L_2$)** | 28/45 (62.2%) | 158.93s | 1.18% | **26/45 (57.8%)** | **159.01s** | **1.48%** | **29/45 (64.4%)** | 145.51s | 1.12% |
| **16 Thread senza LB (`--no-lb`)** | **29/45 (64.4%)** | **136.26s** | **1.03%** | **26/45 (57.8%)** | 166.11s | 1.49% | **29/45 (64.4%)** | **136.67s** | **1.03%** |

### 1.2 Modalità da Zero (Senza Warm-Start / From Scratch)

| Strategia di Test | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Opt ottimi (x/y, %) | Gurobi Opt t medio (s) | Gurobi Opt gap medio (%) |
| :--- | :---: | ---: | ---: | :---: | ---: | ---: | :---: | ---: | ---: |
| **1 Thread + LB ($L_2$)** | 21/45 (46.7%) | 212.92s | 2.19% | 17/45 (37.8%) | 233.87s | 3.18% | 19/45 (42.2%) | 217.25s | 2.40% |
| **16 Thread + LB ($L_2$)** | 22/45 (48.9%) | 200.15s | 1.98% | **24/45 (53.3%)** | 192.36s | **1.93%** | 23/45 (51.1%) | 198.69s | 1.67% |
| **16 Thread senza LB (`--no-lb`)** | **28/45 (62.2%)** | **156.21s** | **1.16%** | 23/45 (51.1%) | **191.19s** | 2.05% | **26/45 (57.8%)** | **162.70s** | **1.30%** |

---

## 2. Cosa Ne È Uscito Fuori (Evidenze Principali)

1. **Impatto del Multi-Threading (1 Thread vs 16 Thread)**:
   Passare da `1` a `16` thread aumenta sensibilmente il numero di ottimi certificati e abbatte tempi medi e gap su tutti i solver:

   - **CP-SAT** beneficia fortemente del parallelismo soprattutto *senza warm-start*, passando da **17/45 (37.8%)** a **24/45 (53.3%)** ottimi (+7 istanze) e riducendo il gap medio dal **3.18%** all'**1.93%**. Con warm-start sale da **20/45** a **26/45**, con un taglio del tempo medio da **214.55s** a **159.01s**.
   - **Gurobi (Standard)** con warm-start passa da **22/45 (48.9%)** a **28/45 (62.2%)** ottimi (-30.47s sul tempo medio).
   - **Gurobi Optimized** con warm-start passa da **27/45 (60.0%)** a **29/45 (64.4%)**, ma il suo vantaggio relativo rispetto a Gurobi Standard si riduce in parallelo rispetto al caso single-thread.

2. **Impatto del Lower Bound Esplicito (`LB` vs `--no-lb` a 16 Thread)**:
   **Sorprendentemente, su Gurobi rimuovere il vincolo esplicito di Lower Bound (`--no-lb`) migliora nettamente le prestazioni**:

   - In modalità **senza warm-start**, **Gurobi Standard** passa da **22/45 (48.9%)** a **28/45 (62.2%)** ottimi (+6 istanze, tempo medio da 200.15s a **156.21s**, gap dall'1.98% all'**1.16%**); **Gurobi Optimized** sale da **23/45** a **26/45** ottimi (-35.99s).
   - Con **warm-start**, sia Gurobi Standard sia Gurobi Optimized raggiungono **29/45 (64.4%)** ottimi con i tempi medi migliori dell'intero benchmark (**136.26s** e **136.67s**, gap **1.03%**).
   - *Motivo tecnico*: il vincolo artificiale $\sum y_j \ge L_2$ (o il cutoff sul numero di bin) può interferire con il *presolve*, la generazione di tagli di Gomory/MIR e le euristiche interne di Gurobi, rallentando l'esplorazione quando il solver lavora in parallelo con 16 thread.
   - Su **CP-SAT**, invece, l'effetto di `--no-lb` è pressoché neutro con warm-start (**26/45** in entrambi i casi) e leggermente peggiorativo senza warm-start (**23/45** vs **24/45**), segno che il vincolo di lower bound aiuta leggermente la propagazione CP quando non c'è una soluzione iniziale.

3. **Impatto del Warm-Start (Best-Upper First-Fit)**:
   Il warm-start resta **sistematicamente vantaggioso in tutte e tre le strategie**, aumentando sia gli ottimi certificati sia la velocità di convergenza:

   - A **1 thread**, è decisivo soprattutto per **Gurobi Optimized** (**+8 ottimi**, 27/45 vs 19/45, speedup **1.39x**).
   - A **16 thread + LB**, porta **+6 ottimi** sia a Gurobi Standard (28 vs 22) sia a Gurobi Optimized (29 vs 23).
   - A **16 thread senza LB**, anche senza warm-start Gurobi Standard è già molto competitivo (28/45), e il warm-start lo porta al risultato di punta (**29/45**, **136.26s**, gap **1.03%**).
