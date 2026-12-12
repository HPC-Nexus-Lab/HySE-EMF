# -----------------------------------------------------------------------------
# HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2)
# Author: Urooj Asgher, HPC-Nexus Lab, TU Dublin
#
# Experiment settings.
#
# The measurements themselves are done by the ORIGINAL, tested scripts in
# original-frameworks/ (run unchanged). Their server settings stay inside
# those scripts, exactly as used for the published results:
#
#   Omegawatt : /home/uasgher/wattmeter-readinstall/wattmetre-read/v3/wattmetre-readnew2
#               --tty=/dev/ttyUSB0 --nb=6, plugs 1 + 5
#               baseline: 20 x 10 s (2 s sleep between)
#   LIKWID    : likwid-perfctr -c 0-55 -g PWR_PKG_ENERGY:PWR0,PWR_DRAM_ENERGY:PWR3
#               baseline: sleep 60
#   perf      : sudo perf stat -a -e power/energy-pkg/,power/energy-ram/
#               baseline: sleep 60
# -----------------------------------------------------------------------------

DEFAULT_REPETITIONS = 5      # number of repetitions of the application
DEFAULT_REST_SECONDS = 600   # rest between repetitions (10 minutes)

# Values used only by "./emf --check" to tell the user whether a method can run.
# They mirror the values written inside the original scripts.
OMEGAWATT_CMD = "/home/uasgher/wattmeter-readinstall/wattmetre-read/v3/wattmetre-readnew2"
OMEGAWATT_TTY = "/dev/ttyUSB0"
LIKWID_CMD = "likwid-perfctr"
PERF_CMD = "perf"
