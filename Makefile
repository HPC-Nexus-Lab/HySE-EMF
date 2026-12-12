# -----------------------------------------------------------------------------
# HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2)
# Author: Urooj Asgher, HPC-Nexus Lab, TU Dublin
# -----------------------------------------------------------------------------
PYTHON ?= python3

.PHONY: help install check run demo list version clean

help:
	@echo "HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework v$$(cat VERSION)"
	@echo ""
	@echo "  make install   check requirements and prepare the framework"
	@echo "  make check     show which methods (Omegawatt / LIKWID / perf) work here"
	@echo "  make demo      compile the example MXM programs into applications/"
	@echo "  make run       start the interactive menu (same as ./emf)"
	@echo "  make list      list executables in applications/"
	@echo "  make clean     remove the compiled example programs"

install:
	@bash install.sh

check:
	@$(PYTHON) emf --check

run:
	@$(PYTHON) emf

list:
	@$(PYTHON) emf --list

version:
	@cat VERSION

# Example applications (same compile flags as the original frameworks)
demo: applications/smxm applications/pmxm
	@echo "Example applications ready in applications/:"
	@echo "  smxm  - serial matrix multiplication   (argument: matrix size, e.g. 2024)"
	@echo "  pmxm  - matrix multiplication -fopenmp (argument: matrix size, e.g. 2024)"

applications/smxm: examples/smxm.c
	gcc -o $@ $<

applications/pmxm: examples/pmxm.c
	gcc -o $@ $< -fopenmp -O2

clean:
	rm -f applications/smxm applications/pmxm
