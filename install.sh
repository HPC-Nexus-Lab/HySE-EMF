#!/bin/bash
# -----------------------------------------------------------------------------
# HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2) - installer / checker
# Author: Urooj Asgher, HPC-Nexus Lab, TU Dublin
# -----------------------------------------------------------------------------
cd "$(dirname "$0")" || exit 1
echo "HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework v$(cat VERSION)"
echo

fail=0
if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(sys.version_info < (3, 6))'; then
    echo "[ok]   $(python3 --version)"
else
    echo "[FAIL] Python 3.6 or newer is required"; fail=1
fi
if python3 -c 'import pandas' 2>/dev/null; then
    echo "[ok]   python3 pandas (used by the Omegawatt scripts)"
else
    echo "[info] python3 pandas missing - needed for method 1 (Omegawatt)."
    echo "       Install with:  pip3 install --user -r requirements.txt"
fi
if command -v gcc >/dev/null 2>&1; then
    echo "[ok]   gcc found (needed only for 'make demo')"
else
    echo "[info] gcc not found (needed only for 'make demo')"
fi

chmod +x emf
mkdir -p results applications
echo "[ok]   emf is executable; results/ and applications/ ready"
echo

[ $fail -ne 0 ] && exit 1
python3 emf --check
echo
echo "Next steps:"
echo "  1. Copy your executable into applications/   (or run 'make demo' for the examples)"
echo "  2. Run ./emf  and follow the menu"
