# 📊 BPPFO - Report Sperimentale di Confronto vs Clautiaux et al. (2012)

> **Riferimento Letteratura**: *F. Clautiaux, M. Dell'Amico, M. Iori, A. Khanafer (2012)* - *"Lower and upper bounds for the Bin Packing Problem with Fragile Objects"*, Discrete Applied Mathematics, 160(4-5). Risultati del modello compatto risolto su CPLEX 12 (Time Limit: 3600s su singolo processore).

> **Condizioni di Benchmark**: 45 istanze bilanciate (3 per ciascuna delle 15 classi, coprendo W1, W2, W4). **Time Limit dei nostri solver**: 360s per istanza. **Impostazione CPU / Processore**: singolo thread (`Threads = 1`) per garantire un confronto deterministico ed equo rispetto al singolo processore di Clautiaux et al. (2012). Solvers eseguiti sia con **Warm-Start** (soluzione euristica iniziale da Best-Upper First-Fit) sia **Senza Warm-Start** (risoluzione da zero).

### 📖 Legenda e Metodologia

- **n**: Dimensione dell'istanza / numero di oggetti (50, 100, 200).
- **cl**: Classe di correlazione peso-fragilità (Classi 1-5 di Clautiaux et al. 2012: 1 = CL1_1_3, 2 = CL1_1_5, 3 = CL2_1_5, 4 = CL2_3_3, 5 = CL2_3_4).
- **L₂**: Lower bound teorico calcolato combinando la capacità di volume e il vincolo di fragilità (Clautiaux et al. 2012).
- **z***: Valore del miglior ottimo globale certificato/noto nel benchmark (dimostrato da solver esatto con gap 0.00%).
- **UB_BU**: Upper bound (numero di bin ammissibili) ottenuto dall'euristica costruttiva Best-Upper First-Fit.
- **ottimi (x/y, %)**: Numero di istanze in cui è stata **dimostrata l'ottimalità globale** (x) rispetto al totale delle istanze del gruppo analizzato (y), affiancato dalla percentuale di successo (100 * x / y). Nelle sintesi per dimensione y = 15 per ciascuna taglia n nei nostri test (45 totale); nel paper di Clautiaux et al. (2012) y = 225 per taglia (675 totale). Nelle tabelle di dettaglio per classe, y = 3 per i nostri solver e y = 15 per il paper.
- **t medio (s)**: Tempo medio CPU di calcolo per singola istanza in secondi (media aritmetica calcolata su tutte le y istanze del gruppo, includendo i casi arrestati al Time Limit di 360s o 3600s).
- **gap medio (%)**: Gap percentuale relativo medio residuo alla terminazione tra Upper Bound e Lower Bound: `100 * (U - L) / U`.
- **L medio / U medio**: Media aritmetica del miglior Lower Bound continuo/duale (L) e del miglior Upper Bound intero ammissibile (U) garantiti alla terminazione.
- **Warm-Start (`warm`)**: Iniezione della soluzione euristica Best-Upper First-Fit come punto di partenza (`y.Start` / `x.Start` in Gurobi, `AddHint` in CP-SAT).
- **No-Warm (`no-warm`)**: Risoluzione da zero (scratch), senza passare alcuna soluzione iniziale al solver.

### 📋 Specifiche e Mappatura delle 45 Istanze Analizzate

La seguente tabella riporta per ciascuna delle 45 istanze del benchmark le dimensioni, i parametri del generatore di Clautiaux et al. (2012), la classe `cl` corrispondente, i bound teorici, l'ottimo globale noto se certificato e i risultati dell'euristica costruttiva Best-Upper First-Fit:

| # | Nome File Istanza | n | Classe (cl) | Pesi (w) | C | L₂ | Ottimo Noto (z*) | Best-Upper UB | Best-Upper t (ms) | Best-Upper gap L₂ (%) | Best-Upper gap z* (%) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: |
| 1 | `N1C1W1_CL1_1_3_A.BPPFI` | 50 | **cl = 1** | W1 [1, 100] | 100 | 13 | **13** | 13 | 0.23 ms | 0.00% | 0.00% |
| 2 | `N1C2W2_CL1_1_3_A.BPPFI` | 50 | **cl = 1** | W2 [20, 100] | 120 | 13 | **13** | 13 | 0.22 ms | 0.00% | 0.00% |
| 3 | `N1C3W4_CL1_1_3_A.BPPFI` | 50 | **cl = 1** | W4 [30, 100] | 150 | 12 | **12** | 12 | 0.22 ms | 0.00% | 0.00% |
| 4 | `N1C1W1_CL1_1_5_A.BPPFI` | 50 | **cl = 2** | W1 [1, 100] | 100 | 9 | **9** | 9 | 0.17 ms | 0.00% | 0.00% |
| 5 | `N1C2W2_CL1_1_5_A.BPPFI` | 50 | **cl = 2** | W2 [20, 100] | 120 | 9 | **9** | 9 | 0.17 ms | 0.00% | 0.00% |
| 6 | `N1C3W4_CL1_1_5_A.BPPFI` | 50 | **cl = 2** | W4 [30, 100] | 150 | 8 | **8** | 8 | 0.17 ms | 0.00% | 0.00% |
| 7 | `N1C1W1_CL2_1_5_A.BPPFI` | 50 | **cl = 3** | W1 [1, 100] | 100 | 11 | **11** | 11 | 0.19 ms | 0.00% | 0.00% |
| 8 | `N1C2W2_CL2_1_5_A.BPPFI` | 50 | **cl = 3** | W2 [20, 100] | 120 | 11 | **11** | 12 | 0.20 ms | 8.33% | 9.09% |
| 9 | `N1C3W4_CL2_1_5_A.BPPFI` | 50 | **cl = 3** | W4 [30, 100] | 150 | 11 | **11** | 11 | 0.20 ms | 0.00% | 0.00% |
| 10 | `N1C1W1_CL2_3_3_A.BPPFI` | 50 | **cl = 4** | W1 [1, 100] | 100 | 11 | **11** | 12 | 0.21 ms | 8.33% | 9.09% |
| 11 | `N1C2W2_CL2_3_3_A.BPPFI` | 50 | **cl = 4** | W2 [20, 100] | 120 | 11 | **12** | 12 | 0.20 ms | 8.33% | 0.00% |
| 12 | `N1C3W4_CL2_3_3_A.BPPFI` | 50 | **cl = 4** | W4 [30, 100] | 150 | 11 | **11** | 11 | 0.19 ms | 0.00% | 0.00% |
| 13 | `N1C1W1_CL2_3_4_A.BPPFI` | 50 | **cl = 5** | W1 [1, 100] | 100 | 10 | **10** | 10 | 0.18 ms | 0.00% | 0.00% |
| 14 | `N1C2W2_CL2_3_4_A.BPPFI` | 50 | **cl = 5** | W2 [20, 100] | 120 | 10 | **10** | 11 | 0.19 ms | 9.09% | 10.00% |
| 15 | `N1C3W4_CL2_3_4_A.BPPFI` | 50 | **cl = 5** | W4 [30, 100] | 150 | 10 | **10** | 10 | 0.19 ms | 0.00% | 0.00% |
| 16 | `N2C1W1_CL1_1_3_A.BPPFI` | 100 | **cl = 1** | W1 [1, 100] | 100 | 23 | **23** | 24 | 0.74 ms | 4.17% | 4.35% |
| 17 | `N2C2W2_CL1_1_3_A.BPPFI` | 100 | **cl = 1** | W2 [20, 100] | 120 | 26 | **26** | 27 | 0.83 ms | 3.70% | 3.85% |
| 18 | `N2C3W4_CL1_1_3_A.BPPFI` | 100 | **cl = 1** | W4 [30, 100] | 150 | 24 | **24** | 25 | 0.85 ms | 4.00% | 4.17% |
| 19 | `N2C1W1_CL1_1_5_A.BPPFI` | 100 | **cl = 2** | W1 [1, 100] | 100 | 16 | **16** | 16 | 0.58 ms | 0.00% | 0.00% |
| 20 | `N2C2W2_CL1_1_5_A.BPPFI` | 100 | **cl = 2** | W2 [20, 100] | 120 | 18 | **18** | 19 | 0.65 ms | 5.26% | 5.56% |
| 21 | `N2C3W4_CL1_1_5_A.BPPFI` | 100 | **cl = 2** | W4 [30, 100] | 150 | 16 | - | 17 | 0.62 ms | 5.88% | - |
| 22 | `N2C1W1_CL2_1_5_A.BPPFI` | 100 | **cl = 3** | W1 [1, 100] | 100 | 23 | **23** | 23 | 0.69 ms | 0.00% | 0.00% |
| 23 | `N2C2W2_CL2_1_5_A.BPPFI` | 100 | **cl = 3** | W2 [20, 100] | 120 | 24 | - | 25 | 0.75 ms | 4.00% | - |
| 24 | `N2C3W4_CL2_1_5_A.BPPFI` | 100 | **cl = 3** | W4 [30, 100] | 150 | 23 | **23** | 24 | 0.72 ms | 4.17% | 4.35% |
| 25 | `N2C1W1_CL2_3_3_A.BPPFI` | 100 | **cl = 4** | W1 [1, 100] | 100 | 22 | **22** | 23 | 0.64 ms | 4.35% | 4.55% |
| 26 | `N2C2W2_CL2_3_3_A.BPPFI` | 100 | **cl = 4** | W2 [20, 100] | 120 | 23 | **24** | 25 | 0.76 ms | 8.00% | 4.17% |
| 27 | `N2C3W4_CL2_3_3_A.BPPFI` | 100 | **cl = 4** | W4 [30, 100] | 150 | 22 | **22** | 23 | 0.71 ms | 4.35% | 4.55% |
| 28 | `N2C1W1_CL2_3_4_A.BPPFI` | 100 | **cl = 5** | W1 [1, 100] | 100 | 19 | **19** | 19 | 0.60 ms | 0.00% | 0.00% |
| 29 | `N2C2W2_CL2_3_4_A.BPPFI` | 100 | **cl = 5** | W2 [20, 100] | 120 | 20 | - | 21 | 0.66 ms | 4.76% | - |
| 30 | `N2C3W4_CL2_3_4_A.BPPFI` | 100 | **cl = 5** | W4 [30, 100] | 150 | 19 | **19** | 19 | 0.64 ms | 0.00% | 0.00% |
| 31 | `N3C1W1_CL1_1_3_A.BPPFI` | 200 | **cl = 1** | W1 [1, 100] | 100 | 50 | - | 51 | 2.60 ms | 1.96% | - |
| 32 | `N3C2W2_CL1_1_3_A.BPPFI` | 200 | **cl = 1** | W2 [20, 100] | 120 | 52 | - | 54 | 2.96 ms | 3.70% | - |
| 33 | `N3C3W4_CL1_1_3_A.BPPFI` | 200 | **cl = 1** | W4 [30, 100] | 150 | 46 | - | 48 | 2.74 ms | 4.17% | - |
| 34 | `N3C1W1_CL1_1_5_A.BPPFI` | 200 | **cl = 2** | W1 [1, 100] | 100 | 33 | - | 34 | 2.22 ms | 2.94% | - |
| 35 | `N3C2W2_CL1_1_5_A.BPPFI` | 200 | **cl = 2** | W2 [20, 100] | 120 | 35 | - | 36 | 2.54 ms | 2.78% | - |
| 36 | `N3C3W4_CL1_1_5_A.BPPFI` | 200 | **cl = 2** | W4 [30, 100] | 150 | 31 | **31** | 31 | 2.18 ms | 0.00% | 0.00% |
| 37 | `N3C1W1_CL2_1_5_A.BPPFI` | 200 | **cl = 3** | W1 [1, 100] | 100 | 47 | **47** | 48 | 3.64 ms | 2.08% | 2.13% |
| 38 | `N3C2W2_CL2_1_5_A.BPPFI` | 200 | **cl = 3** | W2 [20, 100] | 120 | 47 | - | 49 | 2.56 ms | 4.08% | - |
| 39 | `N3C3W4_CL2_1_5_A.BPPFI` | 200 | **cl = 3** | W4 [30, 100] | 150 | 44 | - | 47 | 2.62 ms | 6.38% | - |
| 40 | `N3C1W1_CL2_3_3_A.BPPFI` | 200 | **cl = 4** | W1 [1, 100] | 100 | 45 | **45** | 46 | 2.31 ms | 2.17% | 2.22% |
| 41 | `N3C2W2_CL2_3_3_A.BPPFI` | 200 | **cl = 4** | W2 [20, 100] | 120 | 47 | - | 48 | 2.55 ms | 2.08% | - |
| 42 | `N3C3W4_CL2_3_3_A.BPPFI` | 200 | **cl = 4** | W4 [30, 100] | 150 | 43 | - | 45 | 2.46 ms | 4.44% | - |
| 43 | `N3C1W1_CL2_3_4_A.BPPFI` | 200 | **cl = 5** | W1 [1, 100] | 100 | 39 | - | 40 | 2.19 ms | 2.50% | - |
| 44 | `N3C2W2_CL2_3_4_A.BPPFI` | 200 | **cl = 5** | W2 [20, 100] | 120 | 41 | - | 42 | 2.35 ms | 2.38% | - |
| 45 | `N3C3W4_CL2_3_4_A.BPPFI` | 200 | **cl = 5** | W4 [30, 100] | 150 | 38 | - | 39 | 2.31 ms | 2.56% | - |


## 1. Analisi Sperimentale dell'Algoritmo Euristico (Best-Upper First-Fit)

Questa sezione documenta le prestazioni empiriche dell'algoritmo costruttivo euristico sviluppato per il BPPFO: **Best-Upper First-Fit**.

- **Best-Upper First-Fit**: Variante costruttiva potenziata che seleziona la combinazione migliore tra ordinamenti multipli (decrescente per fragilità, decrescente per peso e rapporto peso/fragilità), restituendo il miglior Upper Bound ammissibile impiegato poi come soluzione iniziale (*warm-start*) per i solver esatti.
- **Metriche di Valutazione**:
  - **Tempo di calcolo (ms)**: Misurato in millisecondi CPU.
  - **Risultato (UB)**: Numero totale di bin utilizzati nella soluzione ammissibile generata.
  - **Gap percentuale da Lower Bound L₂**: `100 * (UB - L₂) / UB`.
  - **Gap percentuale dall'ottimo noto** (z*): `100 * (UB - z*) / z*` (calcolato esclusivamente sulle 30 istanze in cui l'ottimo globale z* è stato certificato dai solver esatti con gap 0.00%).

### 1.1 Sintesi Prestazioni Euristiche per Dimensione (n) e Totale Globale

Confronto aggregato dei tempi di esecuzione, della qualità delle soluzioni e dei gap percentuali rispetto a L₂ e z*:

| Dimensione (n) | Istanze Totali | Ottimi Noti (z*) | Best-Upper UB medio | Best-Upper t medio (ms) | Best-Upper gap L₂ (%) | Best-Upper gap z* (%) |
| :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **n = 50** | 15 | 15/15 | 10.93 | 0.196 ms | **2.27%** | **1.88%** |
| **n = 100** | 15 | 12/15 | 22.00 | 0.696 ms | **3.51%** | **2.96%** |
| **n = 200** | 15 | 3/15 | 43.87 | 2.549 ms | **2.95%** | **1.45%** |
| **TOTALE GLOBALE** | **45** | **30/45** | **25.60** | **1.147 ms** | **2.91%** | **2.27%** |


### 1.2 Dettaglio Prestazioni Euristiche per Classe (n, cl)

Valori medi su ciascuna delle 15 classi di correlazione del benchmark (3 istanze per classe):

| n | cl | L₂ medio | Ottimo Noto (z* medio) | Best-Upper UB | Best-Upper t (ms) | Best-Upper gap L₂ (%) | Best-Upper gap z* (%) |
| :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 12.67 | 12.67 (3/3) | 12.67 | 0.224 ms | **0.00%** | **0.00%** |
| 50 | 2 | 8.67 | 8.67 (3/3) | 8.67 | 0.172 ms | **0.00%** | **0.00%** |
| 50 | 3 | 11.00 | 11.00 (3/3) | 11.33 | 0.197 ms | **2.78%** | **3.03%** |
| 50 | 4 | 11.00 | 11.33 (3/3) | 11.67 | 0.202 ms | **5.55%** | **3.03%** |
| 50 | 5 | 10.00 | 10.00 (3/3) | 10.33 | 0.186 ms | **3.03%** | **3.33%** |
| 100 | 1 | 24.33 | 24.33 (3/3) | 25.33 | 0.807 ms | **3.96%** | **4.12%** |
| 100 | 2 | 16.67 | 17.00 (2/3) | 17.33 | 0.614 ms | **3.71%** | **2.78%** |
| 100 | 3 | 23.33 | 23.00 (2/3) | 24.00 | 0.721 ms | **2.72%** | **2.17%** |
| 100 | 4 | 22.33 | 22.67 (3/3) | 23.67 | 0.700 ms | **5.57%** | **4.42%** |
| 100 | 5 | 19.33 | 19.00 (2/3) | 19.67 | 0.636 ms | **1.59%** | **0.00%** |
| 200 | 1 | 49.33 | - | 51.00 | 2.769 ms | **3.28%** | **-** |
| 200 | 2 | 33.00 | 31.00 (1/3) | 33.67 | 2.313 ms | **1.91%** | **0.00%** |
| 200 | 3 | 46.00 | 47.00 (1/3) | 48.00 | 2.940 ms | **4.18%** | **2.13%** |
| 200 | 4 | 45.00 | 45.00 (1/3) | 46.33 | 2.442 ms | **2.90%** | **2.22%** |
| 200 | 5 | 39.33 | - | 40.33 | 2.281 ms | **2.48%** | **-** |


### 💡 Evidenze Sperimentali Chiave sull'Algoritmo Euristico

- **Efficienza Computazionale Sub-Millisecondo**: L'algoritmo costruttivo Best-Upper First-Fit opera in tempi computazionalmente trascurabili: completa l'esecuzione in media in appena **1.147 ms** sull'intero dataset (variando da 0.19 ms per n = 50 a 2.55 ms per n = 200).
- **Qualità delle Soluzioni Rispetto al Lower Bound (L₂)**: L'euristica Best-Upper First-Fit garantisce una notevole precisione, con un gap percentuale medio dal bound teorico L₂ di appena il **2.91%** complessivo (2.27% per n = 50, 3.51% per n = 100 e 2.95% per n = 200).
- **Accuratezza rispetto all'ottimo globale noto** (z*): Sulle 30 istanze in cui l'ottimo globale z* è certificato, Best-Upper First-Fit si attesta a un gap medio di appena il **2.27%** dall'ottimo teorico (1.88% per n = 50, 2.96% per n = 100, e 1.45% per n = 200), chiudendo all'ottimo esatto (gap = 0.00%) diverse istanze delle classi facili cl = 1, 2 già all'istante iniziale.
- **Valore Architetturale del Warm-Start**: Con un costo di generazione di soli ~1.15 millisecondi, iniettare la soluzione Best-Upper First-Fit nel Branch & Bound dei solver esatti fornisce un Upper Bound di provata qualità che elimina alla radice ampie porzioni dell'albero di ricerca senza alcun overhead percepibile.


## 2. Sintesi Globale Solvers Esatti: Risultati Aggregati per Dimensione (n) e Totale

### 2.1 Sintesi con Warm-Start (Soluzione Iniziale Best-Upper First-Fit)

Confronto complessivo per taglia quando i solver ricevono la soluzione iniziale Best-Upper First-Fit.

> **Guida alla Lettura delle Colonne**:
> - **ottimi (x/y, %)**: Istanze chiuse all'ottimo globale certificato (x) sul totale delle istanze della dimensione (y, con y = 15 per i nostri solver, y = 225 per Clautiaux et al. 2012), con relativa percentuale di successo.
> - **t medio (s)**: Tempo medio CPU di risoluzione in secondi per singola istanza (media aritmetica calcolata su tutte le y istanze, inclusi i timeout a 360s per noi e 3600s per il paper).
> - **gap medio (%)**: Gap percentuale relativo medio residuo alla terminazione: 100 * (U - L) / U.

| Dimensione (n) | Clautiaux et al. (2012) ottimi (x/y, %) | Clautiaux et al. (2012) t medio (s) | Clautiaux et al. (2012) gap medio (%) | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Optimized ottimi (x/y, %) | Gurobi Optimized t medio (s) | Gurobi Optimized gap medio (%) |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **n = 50** | 222/225 (98.7%) | 79.3s | 0.11% | **14/15 (93.3%)** | 26.61s | 0.56% | **14/15 (93.3%)** | 42.96s | 0.56% | **15/15 (100.0%)** | 17.64s | 0.00% |
| **n = 100** | 106/225 (47.1%) | 2210.6s | 2.35% | **7/15 (46.7%)** | 205.37s | 2.43% | **5/15 (33.3%)** | 264.11s | 2.98% | **9/15 (60.0%)** | 159.61s | 1.79% |
| **n = 200** | 2/225 (0.9%) | 3572.0s | 4.13% | **1/15 (6.7%)** | 336.23s | 2.42% | **1/15 (6.7%)** | 336.59s | 2.95% | **3/15 (20.0%)** | 292.97s | 2.28% |
| **TOTALE COMPLESSIVO** | **330/675 (48.9%)** | **1954.0s** | **2.20%** | **22/45 (48.9%)** | **189.40s** | **1.80%** | **20/45 (44.4%)** | **214.55s** | **2.16%** | **27/45 (60.0%)** | **156.74s** | **1.36%** |


### 2.2 Sintesi Senza Warm-Start (Risoluzione da Zero / From Scratch)

Confronto complessivo per taglia quando i solver partono senza alcuna soluzione iniziale.

> **Guida alla Lettura delle Colonne**:
> - **ottimi (x/y, %)**: Istanze chiuse all'ottimo globale certificato (x) sul totale delle istanze della dimensione (y, con y = 15 per i nostri solver, y = 225 per Clautiaux et al. 2012), con relativa percentuale di successo.
> - **t medio (s)**: Tempo medio CPU di risoluzione in secondi per singola istanza (media aritmetica calcolata su tutte le y istanze, inclusi i timeout a 360s per noi e 3600s per il paper).
> - **gap medio (%)**: Gap percentuale relativo medio residuo alla terminazione: 100 * (U - L) / U.

| Dimensione (n) | Clautiaux et al. (2012) ottimi (x/y, %) | Clautiaux et al. (2012) t medio (s) | Clautiaux et al. (2012) gap medio (%) | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Optimized ottimi (x/y, %) | Gurobi Optimized t medio (s) | Gurobi Optimized gap medio (%) |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **n = 50** | 222/225 (98.7%) | 79.3s | 0.11% | **14/15 (93.3%)** | 36.64s | 0.56% | **13/15 (86.7%)** | 51.35s | 1.11% | **14/15 (93.3%)** | 30.06s | 0.56% |
| **n = 100** | 106/225 (47.1%) | 2210.6s | 2.35% | **7/15 (46.7%)** | 241.93s | 2.52% | **4/15 (26.7%)** | 289.99s | 3.30% | **5/15 (33.3%)** | 261.49s | 3.03% |
| **n = 200** | 2/225 (0.9%) | 3572.0s | 4.13% | **0/15 (0.0%)** | 360.20s | 3.49% | **0/15 (0.0%)** | 360.28s | 5.12% | **0/15 (0.0%)** | 360.20s | 3.62% |
| **TOTALE COMPLESSIVO** | **330/675 (48.9%)** | **1954.0s** | **2.20%** | **21/45 (46.7%)** | **212.92s** | **2.19%** | **17/45 (37.8%)** | **233.87s** | **3.18%** | **19/45 (42.2%)** | **217.25s** | **2.40%** |


## 3. Dettaglio per Classe: Confronto con Clautiaux et al. (2012)

### 3.1 Modalità Standard (con Warm-Start Best-Upper First-Fit)

Confronto dettagliato per ciascuna delle 15 classi rispetto ai risultati pubblicati da Clautiaux et al. (2012). I nostri solver operano con passaggio della soluzione iniziale Best-Upper First-Fit.

> **Guida alla Lettura delle Colonne**:
> - **ottimi (x/y, %)**: Istanze chiuse all'ottimo certificato (x) sulle istanze totali della specifica classe (y, con y = 3 per i nostri solver, y = 15 per Clautiaux et al. 2012).
> - **t medio (s)**: Tempo medio CPU di calcolo in secondi sulle istanze della classe.
> - **gap medio (%)**: Gap percentuale relativo medio residuo: 100 * (U - L) / U.

| n | cl | Clautiaux et al. (2012) ottimi (x/y, %) | Clautiaux et al. (2012) t medio (s) | Clautiaux et al. (2012) gap medio (%) | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Optimized ottimi (x/y, %) | Gurobi Optimized t medio (s) | Gurobi Optimized gap medio (%) |
| :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 45/45 (100%) | 57.9s | 0.00% | **3/3 (100%)** | 0.04s | 0.00% | **3/3 (100%)** | 0.11s | 0.00% | **3/3 (100%)** | 0.06s | 0.00% |
| 50 | 2 | 45/45 (100%) | 4.5s | 0.00% | **3/3 (100%)** | 0.04s | 0.00% | **3/3 (100%)** | 0.10s | 0.00% | **3/3 (100%)** | 0.06s | 0.00% |
| 50 | 3 | 44/45 (98%) | 125.7s | 0.17% | **3/3 (100%)** | 4.78s | 0.00% | **3/3 (100%)** | 32.55s | 0.00% | **3/3 (100%)** | 0.25s | 0.00% |
| 50 | 4 | 44/45 (98%) | 116.7s | 0.19% | **2/3 (67%)** | 128.03s | 2.78% | **2/3 (67%)** | 178.97s | 2.78% | **3/3 (100%)** | 85.93s | 0.00% |
| 50 | 5 | 44/45 (98%) | 91.9s | 0.19% | **3/3 (100%)** | 0.17s | 0.00% | **3/3 (100%)** | 3.08s | 0.00% | **3/3 (100%)** | 1.91s | 0.00% |
| 100 | 1 | 24/45 (53%) | 1877.2s | 1.85% | **1/3 (33%)** | 255.73s | 2.62% | **0/3 (0%)** | 360.07s | 3.96% | **1/3 (33%)** | 240.96s | 2.62% |
| 100 | 2 | 27/45 (60%) | 1746.1s | 2.18% | **1/3 (33%)** | 240.07s | 3.72% | **1/3 (33%)** | 240.15s | 3.72% | **2/3 (67%)** | 172.64s | 1.96% |
| 100 | 3 | 18/45 (40%) | 2599.6s | 2.43% | **2/3 (67%)** | 120.56s | 1.33% | **2/3 (67%)** | 239.95s | 1.33% | **2/3 (67%)** | 121.31s | 1.33% |
| 100 | 4 | 12/45 (27%) | 2842.8s | 3.22% | **1/3 (33%)** | 290.40s | 2.90% | **0/3 (0%)** | 360.06s | 4.29% | **2/3 (67%)** | 142.94s | 1.45% |
| 100 | 5 | 25/45 (56%) | 1987.2s | 2.07% | **2/3 (67%)** | 120.09s | 1.59% | **2/3 (67%)** | 120.32s | 1.59% | **2/3 (67%)** | 120.20s | 1.59% |
| 200 | 1 | 0/45 (0%) | 3600.1s | 3.44% | **0/3 (0%)** | 360.21s | 1.99% | **0/3 (0%)** | 360.27s | 3.28% | **0/3 (0%)** | 360.20s | 1.99% |
| 200 | 2 | 2/45 (4%) | 3459.9s | 3.93% | **1/3 (33%)** | 240.28s | 1.91% | **1/3 (33%)** | 241.30s | 1.91% | **1/3 (33%)** | 240.67s | 1.91% |
| 200 | 3 | 0/45 (0%) | 3600.1s | 4.42% | **0/3 (0%)** | 360.21s | 2.84% | **0/3 (0%)** | 360.82s | 4.18% | **1/3 (33%)** | 258.32s | 2.82% |
| 200 | 4 | 0/45 (0%) | 3600.1s | 4.33% | **0/3 (0%)** | 360.27s | 2.90% | **0/3 (0%)** | 360.29s | 2.90% | **1/3 (33%)** | 245.46s | 2.18% |
| 200 | 5 | 0/45 (0%) | 3600.1s | 4.53% | **0/3 (0%)** | 360.21s | 2.48% | **0/3 (0%)** | 360.26s | 2.48% | **0/3 (0%)** | 360.22s | 2.48% |


### 3.2 Modalità da Zero (Senza Warm-Start / From Scratch)

Risoluzione delle stesse classi partendo completamente da zero, senza passare la soluzione euristica iniziale.

> **Guida alla Lettura delle Colonne**:
> - **ottimi (x/y, %)**: Istanze chiuse all'ottimo certificato (x) sulle istanze totali della specifica classe (y, con y = 3 per i nostri solver, y = 15 per Clautiaux et al. 2012).
> - **t medio (s)**: Tempo medio CPU di calcolo in secondi sulle istanze della classe.
> - **gap medio (%)**: Gap percentuale relativo medio residuo: 100 * (U - L) / U.

| n | cl | Clautiaux et al. (2012) ottimi (x/y, %) | Clautiaux et al. (2012) t medio (s) | Clautiaux et al. (2012) gap medio (%) | Gurobi ottimi (x/y, %) | Gurobi t medio (s) | Gurobi gap medio (%) | CP-SAT ottimi (x/y, %) | CP-SAT t medio (s) | CP-SAT gap medio (%) | Gurobi Optimized ottimi (x/y, %) | Gurobi Optimized t medio (s) | Gurobi Optimized gap medio (%) |
| :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 45/45 (100%) | 57.9s | 0.00% | **3/3 (100%)** | 0.38s | 0.00% | **3/3 (100%)** | 1.06s | 0.00% | **3/3 (100%)** | 0.18s | 0.00% |
| 50 | 2 | 45/45 (100%) | 4.5s | 0.00% | **3/3 (100%)** | 0.20s | 0.00% | **3/3 (100%)** | 0.74s | 0.00% | **3/3 (100%)** | 0.27s | 0.00% |
| 50 | 3 | 44/45 (98%) | 125.7s | 0.17% | **3/3 (100%)** | 1.93s | 0.00% | **3/3 (100%)** | 12.60s | 0.00% | **3/3 (100%)** | 5.31s | 0.00% |
| 50 | 4 | 44/45 (98%) | 116.7s | 0.19% | **2/3 (67%)** | 179.77s | 2.78% | **1/3 (33%)** | 240.11s | 5.56% | **2/3 (67%)** | 140.23s | 2.78% |
| 50 | 5 | 44/45 (98%) | 91.9s | 0.19% | **3/3 (100%)** | 0.91s | 0.00% | **3/3 (100%)** | 2.23s | 0.00% | **3/3 (100%)** | 4.29s | 0.00% |
| 100 | 1 | 24/45 (53%) | 1877.2s | 1.85% | **2/3 (67%)** | 238.75s | 1.39% | **0/3 (0%)** | 360.08s | 3.96% | **1/3 (33%)** | 248.50s | 2.57% |
| 100 | 2 | 27/45 (60%) | 1746.1s | 2.18% | **1/3 (33%)** | 244.83s | 3.72% | **1/3 (33%)** | 244.72s | 3.72% | **1/3 (33%)** | 244.75s | 3.72% |
| 100 | 3 | 18/45 (40%) | 2599.6s | 2.43% | **2/3 (67%)** | 200.93s | 1.33% | **1/3 (33%)** | 289.68s | 2.72% | **1/3 (33%)** | 247.47s | 2.72% |
| 100 | 4 | 12/45 (27%) | 2842.8s | 3.22% | **1/3 (33%)** | 281.73s | 2.90% | **1/3 (33%)** | 289.02s | 2.84% | **1/3 (33%)** | 270.08s | 2.90% |
| 100 | 5 | 25/45 (56%) | 1987.2s | 2.07% | **1/3 (33%)** | 243.38s | 3.25% | **1/3 (33%)** | 266.44s | 3.25% | **1/3 (33%)** | 296.65s | 3.25% |
| 200 | 1 | 0/45 (0%) | 3600.1s | 3.44% | **0/3 (0%)** | 360.19s | 3.28% | **0/3 (0%)** | 360.22s | 3.93% | **0/3 (0%)** | 360.18s | 2.67% |
| 200 | 2 | 2/45 (4%) | 3459.9s | 3.93% | **0/3 (0%)** | 360.19s | 2.95% | **0/3 (0%)** | 360.29s | 5.73% | **0/3 (0%)** | 360.19s | 2.95% |
| 200 | 3 | 0/45 (0%) | 3600.1s | 4.42% | **0/3 (0%)** | 360.19s | 3.50% | **0/3 (0%)** | 360.26s | 5.50% | **0/3 (0%)** | 360.18s | 4.17% |
| 200 | 4 | 0/45 (0%) | 3600.1s | 4.33% | **0/3 (0%)** | 360.23s | 2.90% | **0/3 (0%)** | 360.34s | 5.62% | **0/3 (0%)** | 360.24s | 4.26% |
| 200 | 5 | 0/45 (0%) | 3600.1s | 4.53% | **0/3 (0%)** | 360.20s | 4.84% | **0/3 (0%)** | 360.29s | 4.84% | **0/3 (0%)** | 360.20s | 4.03% |


### 💡 Evidenze Sperimentali Chiave (Confronto con Clautiaux et al. 2012)

- **Efficacia Globale vs Clautiaux et al. (2012)**: Con Time Limit di soli 360s (rispetto ai 3600s di CPLEX in Clautiaux et al.), **Gurobi Optimized** certifica l'ottimo su **27/45 istanze (60.0%)** contro **330/675 istanze (48.9%)** di Clautiaux et al. (2012), con un tempo medio di **156.74s** (oltre 12.5x più veloce dei 1954.0s di riferimento) e un gap medio residuo di appena **1.36%** (contro il 2.20% di Clautiaux et al.).

- **Scalabilità all'aumentare della taglia (n)**:
  - **n = 50**: Risoluzione rapida ed efficace per tutti i modelli. Gurobi Optimized (`gurobi_opt`) chiude **15/15 istanze (100.0%)** contro **222/225 istanze (98.7%)** di Clautiaux et al. (2012), con gap medio azzerato (0.00%) e tempo medio di appena 17.64s (risolvendo le classi 1, 2, 3 e 5 in frazioni di secondo).
  - **n = 100**: Emerge la netta superiorità della formulazione ottimizzata. Gurobi Optimized (`gurobi_opt`) certifica **9/15 ottimi (60.0%)** contro **106/225 ottimi (47.1%)** di Clautiaux et al. (2012), abbattendo il tempo medio da 2210.6s a 159.61s.
  - **n = 200**: Rappresenta il limite intrinseco per le formulazioni compatte nel BPPFO. Mentre in Clautiaux et al. (2012) CPLEX provava l'ottimo su appena **2/225 istanze (0.9%)**, saturando quasi sempre l'ora di time limit, Gurobi Optimized (`gurobi_opt`), grazie a bound iniziali e rottura delle simmetrie, certifica **3/15 ottimi (20.0%)** e contiene il gap medio al 2.28% (contro il 4.13% di Clautiaux et al.).

- **Comportamento per Classe di Correlazione (cl)**:
  - **Classi facili (cl = 1, 2)**: Istanze non correlate; l'assenza di forte correlazione tra peso e fragilità consente di esplorare alberi di ridotta ampiezza, chiudendo all'ottimo in frazioni di secondo per n = 50 e con gap minimi per n = 100.
  - **Classi a difficoltà intermedia (cl = 3, 5)**: Istanze debolmente correlate con finestre superiori più ampie (k₂ ≥ 4); presentano complessità moderata, con il 67% degli ottimi certificati su n = 100 e gap medi contenuti (~1.3-1.6%).
  - **Classe critica (cl = 4)**: Istanze debolmente correlate a finestra stretta (k₁ = k₂ = 3); si conferma la classe più difficile del benchmark a causa dei vincoli stringenti che allargano notevolmente l'albero di Branch & Bound, richiedendo tempi elevati già su n = 50.

- **Confronto tra Paradigmi: MIP Standard (Gurobi), Constraint Programming (CP-SAT) e MIP Ottimizzato (Gurobi Optimized)**:
  - **CP-SAT vs Gurobi (MIP Standard)**: Sulle istanze piccole (n = 50) entrambi certificano 14/15 ottimi (93.3%), ma all'aumentare della taglia (n = 100) il Branch & Cut di Gurobi basato sul rilassamento continuo LP contrae il gap in modo più incisivo (gap medio 2.43% con 7 ottimi vs gap 2.98% con 5 ottimi di CP-SAT).
  - **Il Salto di Qualità con Gurobi Optimized (`gurobi_opt`)**: L'iniezione del Lower Bound iniziale esplicito, la rottura delle simmetrie e l'ordinamento rigoroso degli oggetti consentono a Gurobi Optimized di superare nettamente sia il MIP standard sia CP-SAT: raggiunge il 100.0% di ottimi su n = 50 (15/15), il 60.0% su n = 100 (9/15 con gap ridotto all'1.79%) e il 20.0% su n = 200 (3/15 con gap 2.28%), abbattendo il tempo medio a soli 156.74s.



## 4. Confronto Dettagliato Bound: Medie di Lower Bound (L), Upper Bound (U) e Gap per Classe

Confronto dei valori medi del miglior Lower Bound (L) e Upper Bound intero (U, numero di bin) calcolati dai solver rispetto ai valori pubblicati da Clautiaux et al. (2012) su ciascuna delle 15 classi.

### 4.1 Bound Medi in Modalità Standard (con Warm-Start Best-Upper First-Fit)

Confronto dei bound medi (L, U, gap%) per ciascuna delle 15 classi rispetto a Clautiaux et al. (2012). Solver eseguiti con passaggio della soluzione iniziale Best-Upper First-Fit.

> **Guida alla Lettura delle Colonne**:
> - **L medio**: Media aritmetica del miglior Lower Bound continuo/duale ottenuto.
> - **U medio**: Media aritmetica del miglior Upper Bound intero ammissibile ottenuto (numero di bin).
> - **gap medio (%)**: Gap percentuale relativo medio: 100 * (U - L) / U.

| n | cl | Clautiaux et al. (2012) L medio | Clautiaux et al. (2012) U medio | Clautiaux et al. (2012) gap medio (%) | Gurobi L medio | Gurobi U medio | Gurobi gap medio (%) | CP-SAT L medio | CP-SAT U medio | CP-SAT gap medio (%) | Gurobi Optimized L medio | Gurobi Optimized U medio | Gurobi Optimized gap medio (%) |
| :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 13.24 | 13.24 | 0.00% | 12.67 | 12.67 | 0.00% | 12.67 | 12.67 | 0.00% | 12.67 | 12.67 | 0.00% |
| 50 | 2 | 8.93 | 8.93 | 0.00% | 8.67 | 8.67 | 0.00% | 8.67 | 8.67 | 0.00% | 8.67 | 8.67 | 0.00% |
| 50 | 3 | 11.60 | 11.62 | 0.17% | 11.00 | 11.00 | 0.00% | 11.00 | 11.00 | 0.00% | 11.00 | 11.00 | 0.00% |
| 50 | 4 | 11.62 | 11.64 | 0.19% | 11.00 | 11.33 | 2.78% | 11.00 | 11.33 | 2.78% | 11.33 | 11.33 | 0.00% |
| 50 | 5 | 10.33 | 10.36 | 0.19% | 10.00 | 10.00 | 0.00% | 10.00 | 10.00 | 0.00% | 10.00 | 10.00 | 0.00% |
| 100 | 1 | 25.62 | 26.09 | 1.85% | 24.33 | 25.00 | 2.62% | 24.33 | 25.33 | 3.96% | 24.33 | 25.00 | 2.62% |
| 100 | 2 | 17.60 | 18.00 | 2.18% | 16.67 | 17.33 | 3.72% | 16.67 | 17.33 | 3.72% | 16.67 | 17.00 | 1.96% |
| 100 | 3 | 23.78 | 24.38 | 2.43% | 23.33 | 23.67 | 1.33% | 23.33 | 23.67 | 1.33% | 23.33 | 23.67 | 1.33% |
| 100 | 4 | 23.07 | 23.82 | 3.22% | 22.67 | 23.33 | 2.90% | 22.33 | 23.33 | 4.29% | 22.67 | 23.00 | 1.45% |
| 100 | 5 | 20.02 | 20.47 | 2.07% | 19.33 | 19.67 | 1.59% | 19.33 | 19.67 | 1.59% | 19.33 | 19.67 | 1.59% |
| 200 | 1 | 49.29 | 51.02 | 3.44% | 49.33 | 50.33 | 1.99% | 49.33 | 51.00 | 3.28% | 49.33 | 50.33 | 1.99% |
| 200 | 2 | 33.18 | 34.56 | 3.93% | 33.00 | 33.67 | 1.91% | 33.00 | 33.67 | 1.91% | 33.00 | 33.67 | 1.91% |
| 200 | 3 | 44.82 | 46.89 | 4.42% | 46.00 | 47.33 | 2.84% | 46.00 | 48.00 | 4.18% | 46.00 | 47.33 | 2.82% |
| 200 | 4 | 44.44 | 46.44 | 4.33% | 45.00 | 46.33 | 2.90% | 45.00 | 46.33 | 2.90% | 45.00 | 46.00 | 2.18% |
| 200 | 5 | 39.11 | 40.98 | 4.53% | 39.33 | 40.33 | 2.48% | 39.33 | 40.33 | 2.48% | 39.33 | 40.33 | 2.48% |


### 4.2 Bound Medi in Modalità da Zero (Senza Warm-Start / From Scratch)

Confronto dei bound medi (L, U, gap%) per ciascuna delle 15 classi quando i solver partono da zero senza soluzione euristica iniziale.

> **Guida alla Lettura delle Colonne**:
> - **L medio**: Media aritmetica del miglior Lower Bound continuo/duale ottenuto.
> - **U medio**: Media aritmetica del miglior Upper Bound intero ammissibile ottenuto (numero di bin).
> - **gap medio (%)**: Gap percentuale relativo medio: 100 * (U - L) / U.

| n | cl | Clautiaux et al. (2012) L medio | Clautiaux et al. (2012) U medio | Clautiaux et al. (2012) gap medio (%) | Gurobi L medio | Gurobi U medio | Gurobi gap medio (%) | CP-SAT L medio | CP-SAT U medio | CP-SAT gap medio (%) | Gurobi Optimized L medio | Gurobi Optimized U medio | Gurobi Optimized gap medio (%) |
| :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 1 | 13.24 | 13.24 | 0.00% | 12.67 | 12.67 | 0.00% | 12.67 | 12.67 | 0.00% | 12.67 | 12.67 | 0.00% |
| 50 | 2 | 8.93 | 8.93 | 0.00% | 8.67 | 8.67 | 0.00% | 8.67 | 8.67 | 0.00% | 8.67 | 8.67 | 0.00% |
| 50 | 3 | 11.60 | 11.62 | 0.17% | 11.00 | 11.00 | 0.00% | 11.00 | 11.00 | 0.00% | 11.00 | 11.00 | 0.00% |
| 50 | 4 | 11.62 | 11.64 | 0.19% | 11.00 | 11.33 | 2.78% | 11.00 | 11.67 | 5.56% | 11.00 | 11.33 | 2.78% |
| 50 | 5 | 10.33 | 10.36 | 0.19% | 10.00 | 10.00 | 0.00% | 10.00 | 10.00 | 0.00% | 10.00 | 10.00 | 0.00% |
| 100 | 1 | 25.62 | 26.09 | 1.85% | 24.33 | 24.67 | 1.39% | 24.33 | 25.33 | 3.96% | 24.33 | 25.00 | 2.57% |
| 100 | 2 | 17.60 | 18.00 | 2.18% | 16.67 | 17.33 | 3.72% | 16.67 | 17.33 | 3.72% | 16.67 | 17.33 | 3.72% |
| 100 | 3 | 23.78 | 24.38 | 2.43% | 23.33 | 23.67 | 1.33% | 23.33 | 24.00 | 2.72% | 23.33 | 24.00 | 2.72% |
| 100 | 4 | 23.07 | 23.82 | 3.22% | 22.67 | 23.33 | 2.90% | 22.33 | 23.00 | 2.84% | 22.67 | 23.33 | 2.90% |
| 100 | 5 | 20.02 | 20.47 | 2.07% | 19.33 | 20.00 | 3.25% | 19.33 | 20.00 | 3.25% | 19.33 | 20.00 | 3.25% |
| 200 | 1 | 49.29 | 51.02 | 3.44% | 49.33 | 51.00 | 3.28% | 49.33 | 51.33 | 3.93% | 49.33 | 50.67 | 2.67% |
| 200 | 2 | 33.18 | 34.56 | 3.93% | 33.00 | 34.00 | 2.95% | 33.00 | 35.00 | 5.73% | 33.00 | 34.00 | 2.95% |
| 200 | 3 | 44.82 | 46.89 | 4.42% | 46.00 | 47.67 | 3.50% | 46.00 | 48.67 | 5.50% | 46.00 | 48.00 | 4.17% |
| 200 | 4 | 44.44 | 46.44 | 4.33% | 45.00 | 46.33 | 2.90% | 45.00 | 47.67 | 5.62% | 45.00 | 47.00 | 4.26% |
| 200 | 5 | 39.11 | 40.98 | 4.53% | 39.33 | 41.33 | 4.84% | 39.33 | 41.33 | 4.84% | 39.33 | 41.00 | 4.03% |


## 5. Valutazione dell'Impatto del Warm-Start: Iniezione Soluzione Iniziale (Best-Upper First-Fit) vs Partenza da Zero

> ⚠️ **Chiarimento Metodologico**: Questa sezione valuta l'impatto **algoritmico matematico** del passaggio della soluzione iniziale al modello di ottimizzazione, da non confondere con il *warm-up informatico* del processo (caricamento DLL in RAM) che viene eseguito preliminarmente a vuoto.

- **Warm-Start (`warm`)**: Il solver riceve la soluzione ammissibile calcolata dall'euristica Best-Upper First-Fit (`y.Start` / `x.Start` in Gurobi, `AddHint` in CP-SAT). Il Branch & Bound parte con un Upper Bound già noto fin dal secondo zero, potando subito i rami non promettenti.
- **No-Warm (`no-warm`)**: Il solver parte completamente da zero (`warm = None`), dovendo scoprire sia le prime soluzioni ammissibili sia i bound intermedi unicamente tramite la propria esplorazione dell'albero.

| Solver | ottimi provati (warm vs no-warm) | Δ ottimi | tempo medio (s) (warm vs no-warm) | speedup | gap medio (%) (warm vs no-warm) | riduzione gap (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gurobi** | 22/45 vs 21/45 | **+1** | 189.40s vs 212.92s | **1.12x** | 1.80% vs 2.19% | **-0.39%** |
| **CP-SAT** | 20/45 vs 17/45 | **+3** | 214.55s vs 233.87s | **1.09x** | 2.16% vs 3.18% | **-1.02%** |
| **Gurobi Optimized** | 27/45 vs 19/45 | **+8** | 156.74s vs 217.25s | **1.39x** | 1.36% vs 2.40% | **-1.05%** |

### 💡 Evidenze Sperimentali Chiave

- **Gurobi**: L'iniezione della soluzione iniziale ha permesso di certificare **1 ottimo in più** (22/45 vs 21/45), con uno speedup temporale di **1.12x** e una riduzione del gap medio di **0.39%**.

- **CP-SAT**: L'iniezione della soluzione iniziale ha permesso di certificare **3 ottimi in più** (20/45 vs 17/45), con uno speedup temporale di **1.09x** e una riduzione del gap medio di **1.02%**.

- **Gurobi Optimized**: L'iniezione della soluzione iniziale ha permesso di certificare **8 ottimi in più** (27/45 vs 19/45), con uno speedup temporale di **1.39x** e una riduzione del gap medio di **1.05%**.
