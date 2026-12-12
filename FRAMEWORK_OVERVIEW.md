# Framework Overview – HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2)

**Urooj Asgher**, HPC-Nexus Lab, Technological University Dublin

This document summarises what the framework contains, what it provides and how it
is designed. For installation and usage see [README.md](README.md).

---

## 1. What it is

A single package that measures the **total and dynamic energy** of any application
running on an HPC server. The application's code is not modified: only the
compiled executable is needed.

It brings three earlier frameworks together behind one menu:

| Option | Method | Type | Measures |
|:-:|---|---|---|
| 1 | Omegawatt | Physical power meter | Whole server (wall power) |
| 2 | LIKWID | Software (RAPL counters) | CPU packages + DRAM |
| 3 | perf | Software (RAPL counters) | CPU packages + DRAM |

The measurements are done by the **original scripts, run unchanged**. These are the
same scripts used for the results in:

> U. Asgher and T. Malik, *Evaluating Hardware and Software Power Measurement Tools:
> Assessing Accuracy in Measuring Application Energy Consumption for Data-Parallel
> Workloads*, ICR'25, Springer LNNS, pp. 460–470, 2025.
> DOI: [10.1007/978-3-031-95652-2_39](https://doi.org/10.1007/978-3-031-95652-2_39)

V-1.2 therefore produces results with exactly the published method.

---

## 2. What V-1.2 provides

| Feature | Description |
|---|---|
| One menu | All three methods behind one menu (`./emf`) or one command line |
| Any application | The original frameworks were written for MXM only; any executable, with arguments and an optional `OMP_NUM_THREADS`, can now be measured |
| Accurate execution time | Only the application run is timed, not its compilation |
| Repetitions | 5 by default, configurable |
| Rest periods | 10 min by default between repetitions, so the server returns to idle |
| Baseline per repetition | A fresh idle-power baseline is measured before every repetition |
| Statistics | Mean, sample standard deviation, CV %, min, max over repetitions |
| Organised results | One timestamped folder per experiment, with summary, CSV, JSON and all raw output |
| Safe interruption | Ctrl+C keeps every completed repetition |
| Setup checks | `make install` / `./emf --check` show which methods are ready and what is missing |
| Examples | `make demo` compiles the example MXM programs |
| Research documentation | README, citation file (GitHub "Cite this repository"), provenance, MIT license |

### Reported quantities

| Quantity | Symbol / formula | Unit | Methods |
|---|---|---|---|
| Baseline (idle) power | `P_base` | W | all |
| Execution time | `T` | s | all |
| Total power during run | `P_total` | W | all |
| Peak power, power std | – | W | Omegawatt |
| Total energy | `E_total` | J | all |
| Baseline energy | `E_base = P_base × T` | J | all |
| **Dynamic energy** | **`E_dyn = E_total − E_base`** | J | all |
| Dynamic power | `P_dyn = E_dyn / T` | W | all |
| CPU package / DRAM energy | `E_PKG`, `E_DRAM` | J | LIKWID, perf |

Every quantity is also reported as mean, std, CV %, min and max over the repetitions.

---

## 3. Design

### 3.1 Architecture

The framework has three layers: the **user interface**, the **experiment
controller**, and the **original measurement scripts** that do the measuring.

```mermaid
flowchart TD
    U[User] -->|./emf menu or command line| EMF[emf<br/>user interface]
    EMF --> EXP[emf_core/experiment.py<br/>repetitions, rest, statistics, reports]
    EXP --> BE[emf_core/backends.py<br/>prepares and runs the original script]
    BE --> O1[Option 1<br/>Omegawatt original scripts]
    BE --> O2[Option 2<br/>LIKWID original script]
    BE --> O3[Option 3<br/>perf original script]
    O1 --> L[run_smxm.sh / run_pmxm.sh<br/>launcher: runs the user's executable]
    O2 --> L
    O3 --> L
    L --> APP[User application<br/>applications/]
    O1 -.-> M1[(Omegawatt meter<br/>/dev/ttyUSB0)]
    O2 -.-> M2[(RAPL counters<br/>likwid-perfctr)]
    O3 -.-> M3[(RAPL counters<br/>perf stat)]
    EXP --> R[results/app_method_date/<br/>summary.txt, repetitions.csv,<br/>summary.json, rep_XX/]
```

| Layer | File(s) | Responsibility |
|---|---|---|
| User interface | `emf` | Menu, command-line options, `--check`, input validation |
| Experiment controller | `emf_core/experiment.py` | Repetition loop, rest countdown, statistics, report files |
| Back-ends | `emf_core/backends.py` | For each method: copy the original script, write the launcher, run the script, read its results |
| Settings | `emf_core/config.py` | Default repetitions and rest time |
| Measurement | `original-frameworks/*` | The original, tested scripts (unchanged) |

### 3.2 Key design decisions

1. **Reuse the tested code unchanged.** The original scripts are not rewritten. They
   are copied into each repetition folder and started exactly as documented in their
   READMEs. Results stay consistent with the published method.
2. **The launcher connects any application.** The original scripts call
   `run_smxm.sh` / `run_pmxm.sh`, which used to compile and run MXM. V-1.2 generates
   this launcher so that it runs the user's executable instead. This is how any
   application can be measured without changing the original scripts, and why
   compilation is no longer part of the measured time.
3. **Every repetition is isolated.** Each repetition runs in its own folder
   (`rep_XX/`), so the output files of the original scripts never overwrite each
   other and every raw result is kept.
4. **Rest and baseline before each repetition.** The server rests between repetitions
   and each original script measures a fresh baseline, so temperature and idle-power
   drift are taken into account.
5. **Save after every repetition.** Results are written after each repetition, so
   nothing is lost if an experiment is interrupted.
6. **Simple dependencies.** The framework uses only the Python standard library. Only
   the original Omegawatt scripts need `pandas`.

### 3.3 Workflow of one experiment

```mermaid
sequenceDiagram
    participant U as User
    participant E as emf
    participant S as Original script
    participant A as Application
    U->>E: choose application, method, repetitions, rest
    loop for each repetition (default 5)
        E->>E: create rep_XX/, copy original script, write launcher
        E->>S: start original script
        S->>S: measure baseline (idle) power
        S->>A: run application via launcher (measured)
        A-->>S: application finished
        S-->>E: total, baseline, dynamic energy
        E->>E: save results of this repetition
        E->>E: rest (default 10 min)
    end
    E-->>U: statistics + "Results saved in: results/..."
```

### 3.4 Baseline per method (from the original scripts)

| Method | Baseline measurement | Measurement command |
|---|---|---|
| Omegawatt | 20 × 10 s readings (≈ 4 min) | `wattmetre-readnew2 --tty=/dev/ttyUSB0 --nb=6` (plugs 1 + 5) |
| LIKWID | 60 s | `likwid-perfctr -c 0-55 -g PWR_PKG_ENERGY:PWR0,PWR_DRAM_ENERGY:PWR3` |
| perf | 60 s | `sudo perf stat -a -e power/energy-pkg/,power/energy-ram/` |

---

## 4. Output

```
results/<application>_<method>_<date>_<time>/
├── summary.txt        # report: experiment details, per-repetition table, statistics
├── repetitions.csv    # one row per repetition (Excel / plotting)
├── summary.json       # all values + metadata (scripts)
└── rep_01/ … rep_05/  # original script output, its result files, application output
```

`summary.txt` records the application and arguments, method and measured scope,
original script used, server, CPU, kernel, date and settings, so every experiment
is fully documented.

---

## 5. Hardware vs software measurement

Omegawatt measures the **whole server** at the wall. LIKWID and perf measure only the
**CPU packages and DRAM** (RAPL). Their absolute values therefore differ (about 185 W
vs about 110 W baseline on the HPC-Nexus server). Comparing hardware and software
tools is the subject of the publication above.

---

## 6. Scope and configuration

The framework is configured for the **HPC-Nexus Lab server** at TU Dublin. The meter
path, serial port, plugs, cores and counters are set inside the original scripts (see
"Server settings" in [README.md](README.md)). To use another server, change those
values.

---

## Summary

*V-1.2 combines three tested energy measurement frameworks (Omegawatt, LIKWID, perf)
into one tool: the user provides any executable and picks a method, and the framework
automatically runs repeated measurements with rest periods, measures baseline, total
and dynamic energy, and saves a full statistical report.*
