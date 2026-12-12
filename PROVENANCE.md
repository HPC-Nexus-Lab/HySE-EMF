# Provenance and Licensing

## Author

All code in this repository was designed and written by **Urooj Asgher**
(HPC-Nexus Lab, Technological University Dublin, ORCID 0000-0001-9218-3307),
unless stated otherwise below.

## Sources combined in Version 1.2

Version 1.2 combines three frameworks by the same author that were previously
published as separate repositories. They are included unchanged in
[`original-frameworks/`](original-frameworks/):

| Folder | Original framework | Method | Original license file |
|---|---|---|---|
| `original-frameworks/Eng-Measurement-Framework-DPApps` | Eng-Measurement-Framework-DPApps | Omegawatt physical power meter | MIT (included) |
| `original-frameworks/LIKWRAP-V1` | LIKWRAP-V1 (https://github.com/urooj88/LIKWRAP-V1) | LIKWID (RAPL) | none included |
| `original-frameworks/PerfE-Meter-V1` | PerfE-Meter-V1 | perf (RAPL) | none included |

**The measurements in Version 1.2 are done by these original scripts, run
unchanged** (they are copied into each repetition folder and started as
documented in their READMEs):

| Method | Original script used |
|---|---|
| Omegawatt | `Eng-Measurement-Framework-DPApps/run_appenergy_smxm_omegawatt_stdvar.py` (calls `run_basepower_omegawatt_var_std.py`) |
| LIKWID | `LIKWRAP-V1/run_measure_energy_pmxm_likwid.py` |
| perf | `PerfE-Meter-V1/run_perf_energymeasure_pmxm.sh` |

The code written for Version 1.2 (`emf`, `emf_core/`, `install.sh`, `Makefile`)
adds the menu, repetitions with rest periods, statistics and result folders. The
only generated file is the launcher the original scripts call (`run_smxm.sh` /
`run_pmxm.sh`): it runs the user's executable instead of compiling and running MXM.

| Other files | Source |
|---|---|
| `examples/smxm.c` | `Eng-Measurement-Framework-DPApps/smxm.c` (unchanged) |
| `examples/pmxm.c` | `LIKWRAP-V1/pmxm.c` (unchanged) |

## License

The whole repository, including the original frameworks in
`original-frameworks/`, is released by the author under the
[MIT License](LICENSE).

## External tools (not included)

The framework calls the following tools. They are **not** distributed with this
repository and are covered by their own licenses:

| Tool | Used for | Source / license |
|---|---|---|
| `wattmetre-read` | reading the Omegawatt power meter (option 1) | installed separately on the HPC-Nexus server; see its own distribution for license terms |
| LIKWID (`likwid-perfctr`) | RAPL energy counters (option 2) | https://github.com/RRZE-HPC/likwid (GPL-3.0) |
| Linux `perf` | RAPL energy counters (option 3) | part of the Linux kernel (GPL-2.0) |
