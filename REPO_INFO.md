# Repository Information

| Field | Value |
|---|---|
| **Repository name** | `HySE-EMF` |
| **Title** | HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2) |
| **Version** | 1.2 (Git tag `v1.2`) |
| **Author** | Urooj Asgher, HPC-Nexus Lab, Technological University Dublin |
| **License** | MIT |
| **Repository URL** | https://github.com/urooj88/HySE-EMF |
| **Overview & design** | [FRAMEWORK_OVERVIEW.md](FRAMEWORK_OVERVIEW.md) |

## Description

**Short description** (for the GitHub "About" box, max 350 characters):

> Energy measurement framework for HPC: measures the total and dynamic energy of any application using a physical power meter (Omegawatt) or software tools (LIKWID, perf), with repeated runs, rest periods, baseline measurement and statistical reports.

**Long description:**

HySE-EMF measures the total and dynamic energy consumption of any application
(a compiled executable) running on an HPC server, without modifying its code.
The user chooses one of three measurement methods:

1. **Omegawatt**: physical power meter, whole-server wall power
2. **LIKWID**: software tool, RAPL counters (CPU packages + DRAM)
3. **perf**: software tool, RAPL counters (CPU packages + DRAM)

The measurements are done by the original, tested scripts used in the publication
*Evaluating Hardware and Software Power Measurement Tools: Assessing Accuracy in
Measuring Application Energy Consumption for Data-Parallel Workloads* (ICR'25,
Springer LNNS, DOI: 10.1007/978-3-031-95652-2_39). Version 1.2 adds one menu
for all methods, support for any application, repeated measurements (default 5)
with rest periods (default 10 min), a baseline before every repetition, statistics
(mean, std, CV %, min, max) and organised result folders.

## Topics (GitHub tags)

`energy-measurement` `hpc` `power-measurement` `energy-efficiency` `rapl`
`likwid` `perf` `power-meter` `green-computing` `benchmarking`
