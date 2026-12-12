"""HySE-EMF: Hybrid Hardware & Software Energy Measurement Framework (v1.2), Urooj Asgher, TU Dublin."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def version():
    try:
        with open(os.path.join(ROOT, "VERSION")) as f:
            return f.read().strip()
    except OSError:
        return "unknown"
