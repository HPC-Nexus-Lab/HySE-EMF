#  LIKWRAP-V1: Energy Measurement for Data-Parallel Kernels on HPC

**Designed and developed by Urooj Asgher**
Technological University Dublin, Ireland
ORCID: 0000-0001-9218-3307

[![Python 3](https://img.shields.io/badge/python-3+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Author](https://img.shields.io/badge/Author-Urooj%20Asgher-blue)](https://orcid.org/0000-0001-9218-3307)

---

This repository contains the code and scripts used to measure the total and dynamic energy consumption of a data-parallel matrix-multiplication (MXM) kernel running on an HPC platform, using the **LIKWID** performance tool.

This energy measurement framework was designed and developed by **Urooj Asgher** on an HPC server, using the **RAPL (Running Average Power Limit)** interface on Intel CPUs and DRAM to capture real hardware-level energy readings during workload execution. The framework provides an accurate, hardware-grounded approach to energy profiling — going beyond software estimates to measure actual power draw directly from the machine. Energy is reported in **Joules [J]**.

This framework is part of a broader **Energy Measurement Framework for Data-Parallel Applications** developed at Technological University Dublin.

The framework is designed so that users can run the full experiment without manually compiling or editing any files. All compilation steps are handled automatically inside the scripts.

---

##  **Repository Structure**

```
├── pmxm.c                                  # Parallel matrix multiplication source code (OpenMP)
├── epmxm                                   # Compiled executable (auto-generated)
├── run_pmxm.sh                             # Script to compile and run pmxm.c
├── run_measure_energy_pmxm_likwid.py       # Main script to measure energy using LIKWID
├── app_output.txt                          # Application energy output (auto-generated)
├── AUTHORS                                 # Author information
├── VERSION                                 # Version information
└── README.md                               # Documentation
```

---

##  **Requirements**

Before running the scripts, ensure your system has:

| Requirement | Details |
|---|---|
| Python | Version 3+ |
| LIKWID | `likwid-perfctr` installed and accessible |
| OS | Linux (Ubuntu, Fedora, etc.) |
| Compiler | GCC with OpenMP support (`-fopenmp`) |
| Architecture | Intel (RAPL supported), AMD, ARM, IBM |

> No manual compilation is required — the shell scripts take care of it.

**LIKWID Resources:**
-  [YouTube Tutorial Playlist](https://www.youtube.com/playlist?list=PLxVedhmuwLq2CqJpAABDMbZG8Whi7pKsk)
-  [LIKWID Performance Tool](https://hpc.fau.de/research/tools/likwid/)

---

##  **How to Run the Framework**

The project provides two main measurement modes.

### **1.  Measure Baseline System Power (Idle)**
The baseline measurement runs automatically as the first step inside the main script. It records the idle power of the system before the workload begins:

```bash
python3 run_measure_energy_pmxm_likwid.py --app-type parallel
```

During baseline measurement, the script:
*  Starts `likwid-perfctr` on all monitored cores
*  Collects idle PKG and DRAM energy readings over 60 seconds
*  Computes baseline power (W) for PKG and DRAM
*  Saves results into:
```
baseline_output.txt
```

### **2.  Measure Energy Consumption of the Parallel MXM Kernel**
To measure the total and dynamic energy consumption of the parallel matrix multiplication program:

```bash
python3 run_measure_energy_pmxm_likwid.py --app-type parallel
```

This script automatically:
*  Calls `run_pmxm.sh`
*  Compiles and runs `pmxm.c` with OpenMP (`OMP_NUM_THREADS=8`)
*  Monitors energy using `likwid-perfctr` via RAPL interface
*  Calculates **Dynamic Energy** using the formula:
```
ED = ET − (PS × TE)
```
Where:
- `ET` = Total energy consumed (J)
- `PS` = Static/baseline power (W)
- `TE` = Execution time (seconds)

*  Saves results into:
```
app_output.txt
dynamic_energy_output.txt
```
No file compilation or editing is required.

---

##  **Supported Architectures**

| Architecture | RAPL Support |
|---|---|
| Intel |  Full RAPL support |
| AMD |  Supported |
| ARM |  Supported |
| IBM |  Supported |

---

##  **How a User Runs Everything**

After cloning the repository:
```bash
git clone https://github.com/urooj88/LIKWRAP-V1.git
cd LIKWRAP-V1
```
Then simply run:

| Goal | Command |
|---|---|
| Full Energy Measurement (Parallel) | `python3 run_measure_energy_pmxm_likwid.py --app-type parallel` |
| Full Energy Measurement (Serial) | `python3 run_measure_energy_smxm_likwid.py --app-type serial` |

> No manual setup, compilation, or configuration is needed.

---
## Acknowledgements

This research was developed at the **[HPC-Nexus Lab](https://www.hpcnexuslab.ie/)**, Technological University Dublin, Ireland.

**PhD Funding:** My PhD research is funded by the **Irish Research Council (IRC)**.



##  **License**

MIT License — see [LICENSE](LICENSE) for details.
