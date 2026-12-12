# HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2)

**Designed and developed by Urooj Asgher**
HPC-Nexus Lab, Technological University Dublin, Ireland
ORCID: [0000-0001-9218-3307](https://orcid.org/0000-0001-9218-3307)

[![Python 3](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.2-green.svg)](VERSION)
[![Platform](https://img.shields.io/badge/Platform-Linux-lightgrey)]()

---

A single framework that measures the **total energy** and the **dynamic energy**
of any application (a compiled executable) running on an HPC server, using one
of three measurement methods:

| Option | Method | Type | What is measured |
|:-:|---|---|---|
| **1** | **Omegawatt** | Hardware: physical power meter | Whole server (wall power) |
| **2** | **LIKWID** (`likwid-perfctr`) | Software: RAPL counters | CPU packages + DRAM |
| **3** | **perf** (`perf stat`) | Software: RAPL counters | CPU packages + DRAM |

The application's code is **not modified**. You copy the executable into
`applications/`, start `./emf`, choose the method, and the framework does the rest:
it runs the measurement several times (default: 5), lets the server rest between
repetitions (default: 10 minutes), and saves a detailed report with mean,
standard deviation and CV of every quantity.

### Built on the original, tested frameworks

Version 1.2 combines three earlier frameworks into one package. The measurements
are done by **their original scripts, run unchanged**. These are the scripts used
for the results in the publication below:

| Option | Original framework | Script that does the measurement |
|:-:|---|---|
| 1 | [Eng-Measurement-Framework-DPApps](original-frameworks/Eng-Measurement-Framework-DPApps) | `run_appenergy_smxm_omegawatt_stdvar.py` (+ `run_basepower_omegawatt_var_std.py`) |
| 2 | [LIKWRAP-V1](original-frameworks/LIKWRAP-V1) | `run_measure_energy_pmxm_likwid.py` |
| 3 | [PerfE-Meter-V1](original-frameworks/PerfE-Meter-V1) | `run_perf_energymeasure_pmxm.sh` |

Version 1.2 adds the menu, any application instead of only MXM, repetitions with rest
periods, statistics over the repetitions, and organised result folders.

For a summary of what the framework provides and how it is designed (with
diagrams), see **[FRAMEWORK_OVERVIEW.md](FRAMEWORK_OVERVIEW.md)**.

> **Configured for the HPC-Nexus server.** The meter path, serial port, plugs,
> cores and counters are set inside the original scripts, as used on the
> HPC-Nexus server (see [Server settings](#server-settings)).

---

## Quick start

```bash
git clone https://github.com/urooj88/HySE-EMF.git
cd HySE-EMF
pip3 install --user -r requirements.txt   # pandas (needed for Omegawatt)
make install                     # checks requirements, shows which methods are ready

cp /path/to/my_app applications/ # your compiled executable
chmod +x applications/my_app
./emf                            # interactive menu (use: sudo ./emf for perf)
```

Results are saved in `results/<application>_<method>_<date>_<time>/`
(the exact path is printed at the end of every experiment).

Want to try it first? `make demo` compiles the example matrix-multiplication
programs into `applications/` (use argument `2024`).

---

## Requirements

| Requirement | Needed for | Notes |
|---|---|---|
| Linux, Python ≥ 3.6 | all | |
| Python `pandas` | option 1 | `pip3 install --user -r requirements.txt` |
| Omegawatt meter + `wattmetre-read` program | option 1 | serial device `/dev/ttyUSB0` |
| [LIKWID](https://github.com/RRZE-HPC/likwid) | option 2 | `likwid-perfctr` in `PATH`, with RAPL access |
| `perf` + sudo rights | option 3 | the original script runs `sudo perf` |
| GCC | `make demo` only | |

Check the machine at any time with:

```bash
./emf --check      # or: make check
```

It reports **READY / NOT READY** for each method and what is missing.

**perf and sudo:** the original PerfE-Meter script runs `sudo perf`. `./emf`
asks for the sudo password at the start. Because sudo may ask again during long
experiments (rest periods), it is easiest to start perf experiments as
`sudo ./emf`.

---

## Usage

### Interactive menu

```
$ ./emf
Step 1 - Application
Executables found in applications/:
   1) pmxm
   2) smxm
Choose application [1]: 2
Arguments for smxm (e.g. problem size; Enter for none): 2024
OMP_NUM_THREADS (Enter = do not set):

Step 2 - Measurement method
   1) Physical power meter  - Omegawatt  (whole server, wall power)
   2) Software-based tool   - LIKWID     (CPU packages + DRAM, RAPL)
   3) Software-based tool   - perf       (CPU packages + DRAM, RAPL)
Choose method (1/2/3): 1

Step 3 - Experiment settings
Number of repetitions [5]:
Rest between repetitions in minutes [10.0]:
Start the experiment? (y/n) [y]:
```

### Non-interactive (scripts, `nohup`, `screen`, `tmux`)

```bash
./emf --app applications/smxm --args "2024" --method omegawatt
./emf --app applications/pmxm --args "2024" --method likwid --threads 8
sudo ./emf --app applications/smxm --args "2024" --method perf --reps 5 --rest 600
```

| Option | Default | Meaning |
|---|---|---|
| `--app` | – | executable to measure |
| `--args` | none | application arguments (one quoted string) |
| `--method` | – | `1`/`omegawatt`, `2`/`likwid`, `3`/`perf` |
| `--reps` | 5 | number of repetitions |
| `--rest` | 600 | rest between repetitions [s] |
| `--threads` | not set | sets `OMP_NUM_THREADS` for the application |
| `--results-dir` | `results/` | where results are saved |

With the defaults, an experiment takes roughly 5 × (baseline + run time) + 4 × 10 min,
so for long runs use `screen`, `tmux` or `nohup`. **Ctrl+C** stops the experiment
and still saves every repetition completed so far.

---

## How it works

For every repetition the framework:

1. creates a folder `rep_XX/` and copies the **original script** of the chosen
   method into it, unchanged;
2. writes the small launcher that the original script calls (`run_smxm.sh` /
   `run_pmxm.sh`). In the original frameworks this launcher compiled and ran MXM;
   here it **runs your executable** (already compiled), so the measured execution
   time is the time the application is running;
3. starts the original script exactly as documented in its README. The script then
   * measures the **baseline (idle) power** of the server,
   * runs the application while measuring,
   * calculates total, baseline and dynamic energy;
4. reads the results back from the script's output and saves them;
5. **rests** (default 10 min, with countdown) so the server returns to idle. There is
   no rest after the last repetition.

| Method | Baseline (per repetition) | Command used by the original script |
|---|---|---|
| Omegawatt | 20 × 10 s readings (≈ 4 min) | `wattmetre-readnew2 --tty=/dev/ttyUSB0 --nb=6` |
| LIKWID | 60 s | `likwid-perfctr -c 0-55 -g PWR_PKG_ENERGY:PWR0,PWR_DRAM_ENERGY:PWR3` |
| perf | 60 s | `sudo perf stat -a -e power/energy-pkg/,power/energy-ram/` |

**Calculation** (same in all three original scripts):

| Quantity | Formula | Unit |
|---|---|---|
| Baseline (static) energy | `E_base = P_base × T` | J |
| **Dynamic energy** | **`E_dyn = E_total − E_base`** | J |
| Dynamic power | `P_dyn = E_dyn / T` | W |

At the end, **mean, sample standard deviation, CV %, min and max** over all
repetitions are calculated for every quantity.

---

## Where are the results?

Each experiment gets its own folder; the path is printed at the end of the run:

```
results/<application>_<method>_<date>_<time>/
├── summary.txt        # human-readable report (also printed on screen)
├── repetitions.csv    # one row per repetition (Excel / pandas)
├── summary.json       # all values + metadata, for scripts
├── rep_01/            # everything from repetition 1:
│   ├── original_script_output.txt   #   full output of the original script
│   ├── application_output.txt       #   output of your application
│   └── ...                          #   the original script's own result files
├── rep_02/
└── ...
```

`summary.txt` contains the application name and arguments, the method and what
it measures, the original script used, server name, CPU, kernel, date, settings,
a per-repetition table (baseline power, execution time, total power,
total / baseline / dynamic energy) and the statistical summary.

`repetitions.csv` columns: `rep, start_time, status, baseline_power_W,
execution_time_s, total_power_W, total_power_std_W, peak_power_W,
dynamic_power_W, total_energy_J, baseline_energy_J, dynamic_energy_J,
pkg_energy_J, dram_energy_J, error`
(power std and peak come from Omegawatt; PKG/DRAM energies from LIKWID/perf).

---

## Important: hardware vs software results are not the same quantity

Omegawatt measures the **whole server at the wall** (CPUs, memory, disks, fans,
power-supply losses …). LIKWID and perf read **RAPL**, which covers only the
**CPU packages and DRAM**. Baseline and total power from option 1 are therefore
much higher than from options 2 and 3 (e.g. ~185 W vs ~110 W on the HPC-Nexus
server). Compare dynamic energies between methods with this in mind.

RAPL is available on Intel and AMD processors.

---

## Server settings

The settings are inside the original scripts (unchanged, as used for the published results):

| Setting | Value | File |
|---|---|---|
| Omegawatt program | `/home/uasgher/wattmeter-readinstall/wattmetre-read/v3/wattmetre-readnew2` | `original-frameworks/Eng-Measurement-Framework-DPApps/*.py` |
| Omegawatt serial port / channels | `/dev/ttyUSB0`, `--nb=6` | same |
| Server plugs (summed) | `#activepow1` + `#activepow5` | same |
| LIKWID cores / events | `0-55` / `PWR_PKG_ENERGY:PWR0,PWR_DRAM_ENERGY:PWR3` | `original-frameworks/LIKWRAP-V1/run_measure_energy_pmxm_likwid.py` |
| perf events | `power/energy-pkg/,power/energy-ram/` | `original-frameworks/PerfE-Meter-V1/run_perf_energymeasure_pmxm.sh` |
| Repetitions / rest | `5` / `600 s` | [`emf_core/config.py`](emf_core/config.py) or command-line options |

To use another server, change these values in the original scripts.

---

## Repository structure

```
├── emf                      # main program (menu + command line)
├── emf_core/
│   ├── config.py            # default repetitions and rest time
│   ├── backends.py          # runs the original scripts and reads their results
│   └── experiment.py        # repetitions, rest, statistics, reports
├── original-frameworks/     # the three original frameworks (scripts used unchanged)
│   ├── Eng-Measurement-Framework-DPApps/   # option 1 Omegawatt
│   ├── LIKWRAP-V1/                         # option 2 LIKWID
│   └── PerfE-Meter-V1/                     # option 3 perf
├── applications/            # ← put your executable here
├── examples/                # smxm.c, pmxm.c example programs (make demo)
├── results/                 # experiment results (one folder per experiment)
├── install.sh, Makefile, requirements.txt, VERSION, AUTHORS, LICENSE
├── FRAMEWORK_OVERVIEW.md    # what the framework provides + design (diagrams)
├── REPO_INFO.md             # repository name, title, description, topics
├── PROVENANCE.md            # source provenance and licensing
├── CITATION.cff             # citation info (GitHub "Cite this repository")
└── README.md
```

### Makefile targets

| Command | Action |
|---|---|
| `make install` | check requirements, prepare the framework |
| `make check` | show which methods work on this machine |
| `make demo` | compile the example programs into `applications/` |
| `make run` | interactive menu (same as `./emf`) |
| `make list` | list executables in `applications/` |
| `make clean` | remove the compiled example programs |

### Example programs

* `examples/smxm.c`: serial matrix multiplication (`gcc -o smxm smxm.c`).
* `examples/pmxm.c`: the same kernel compiled with `-fopenmp -O2`.

---

## Acknowledgements and Citation

This work was supported by the Irish Research Council. The experiments used the
HPC-Nexus Lab server at Technological University Dublin. See
[PROVENANCE.md](PROVENANCE.md) for source provenance and licensing information.

This framework was used in the following publication. If you use it in your
research, please cite:

> Urooj Asgher and Tania Malik. **Evaluating Hardware and Software Power
> Measurement Tools: Assessing Accuracy in Measuring Application Energy
> Consumption for Data-Parallel Workloads.** In *Proceedings of the Fourth
> International Conference on Innovations in Computing Research (ICR'25)*,
> Lecture Notes in Networks and Systems, pp. 460–470. Springer, Cham, June 2025.
> DOI: [10.1007/978-3-031-95652-2_39](https://doi.org/10.1007/978-3-031-95652-2_39)
> · [ResearchGate](https://www.researchgate.net/publication/393058186_Evaluating_Hardware_and_Software_Power_Measurement_Tools_Assessing_Accuracy_in_Measuring_Application_Energy_Consumption_for_Data-Parallel_Workloads)

```bibtex
@inproceedings{asgher2025evaluating,
  author    = {Asgher, Urooj and Malik, Tania},
  title     = {Evaluating Hardware and Software Power Measurement Tools: Assessing
               Accuracy in Measuring Application Energy Consumption for
               Data-Parallel Workloads},
  booktitle = {Proceedings of the Fourth International Conference on Innovations
               in Computing Research (ICR'25)},
  series    = {Lecture Notes in Networks and Systems},
  pages     = {460--470},
  publisher = {Springer Nature Switzerland},
  address   = {Cham},
  year      = {2025},
  month     = jun,
  doi       = {10.1007/978-3-031-95652-2_39}
}
```

## License

MIT License: see [LICENSE](LICENSE).
