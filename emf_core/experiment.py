"""Experiment loop: N repetitions of [original measurement script -> rest].

Each repetition runs the ORIGINAL, tested script of the chosen method (see
backends.py). That script measures the baseline power, runs the application and
calculates total / baseline / dynamic energy exactly as in the original framework:
    E_base = P_base x T        E_dyn = E_total - E_base
This module repeats it, lets the server rest between repetitions, collects the
values and calculates mean, sample standard deviation, CV%, min and max.
"""
import csv
import datetime
import json
import os
import platform
import socket
import statistics
import sys
import time

from . import ROOT, version
from .backends import BackendError

FIELDS = [
    ("rep", "Repetition", ""),
    ("start_time", "Start time", ""),
    ("status", "Status", ""),
    ("baseline_power_W", "Baseline power", "W"),
    ("execution_time_s", "Execution time", "s"),
    ("total_power_W", "Total power (during run)", "W"),
    ("total_power_std_W", "Total power std (samples)", "W"),
    ("peak_power_W", "Peak power", "W"),
    ("dynamic_power_W", "Dynamic power", "W"),
    ("total_energy_J", "Total energy", "J"),
    ("baseline_energy_J", "Baseline energy", "J"),
    ("dynamic_energy_J", "Dynamic energy", "J"),
    ("pkg_energy_J", "CPU package energy (RAPL)", "J"),
    ("dram_energy_J", "DRAM energy (RAPL)", "J"),
    ("error", "Error message", ""),
]
SUMMARY_KEYS = ["baseline_power_W", "execution_time_s", "total_power_W", "peak_power_W",
                "dynamic_power_W", "total_energy_J", "baseline_energy_J", "dynamic_energy_J",
                "pkg_energy_J", "dram_energy_J"]
LABEL = {k: (l, u) for k, l, u in FIELDS}


# ----------------------------------------------------------------------------- helpers
def _cpu_model():
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def _fmt(v, nd=2):
    if v is None or v == "":
        return ""
    return "%.*f" % (nd, v) if isinstance(v, float) else str(v)


def _hms(seconds):
    return str(datetime.timedelta(seconds=int(round(seconds))))


def rest(seconds):
    """Let the server settle, with a live countdown."""
    end = time.time() + seconds
    while True:
        left = end - time.time()
        if left <= 0:
            break
        sys.stdout.write("\r   Resting to let the server settle: %s remaining   " % _hms(left))
        sys.stdout.flush()
        time.sleep(min(1.0, left))
    sys.stdout.write("\r   Rest finished." + " " * 40 + "\n")


def summarize(rows):
    ok = [r for r in rows if r.get("status") == "ok"]
    out = {}
    for k in SUMMARY_KEYS:
        vals = [r[k] for r in ok if isinstance(r.get(k), (int, float))]
        if not vals:
            continue
        mean = statistics.mean(vals)
        std = statistics.stdev(vals) if len(vals) > 1 else 0.0
        out[k] = {"n": len(vals), "mean": mean, "std": std, "min": min(vals), "max": max(vals),
                  "cv_percent": (100.0 * std / abs(mean)) if mean else 0.0}
    return out


# ----------------------------------------------------------------------------- reports
def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([k for k, _, _ in FIELDS])
        for r in rows:
            w.writerow([_fmt(r.get(k), 6) for k, _, _ in FIELDS])


def summary_text(meta, rows, summ):
    L = ["=" * 78,
         " ENERGY MEASUREMENT REPORT  -  HySE-EMF v%s"
         % meta["framework_version"],
         "=" * 78]
    for k, label in [("application", "Application"), ("arguments", "Arguments"),
                     ("omp_num_threads", "OMP_NUM_THREADS"), ("method", "Method"),
                     ("method_type", "Method type"), ("scope", "Measured scope"),
                     ("original_script", "Original script used"),
                     ("baseline", "Baseline measurement"),
                     ("hostname", "Server"), ("cpu", "CPU"), ("kernel", "Kernel"),
                     ("started", "Started"), ("finished", "Finished"),
                     ("repetitions_requested", "Repetitions requested"),
                     ("repetitions_completed", "Repetitions completed"),
                     ("rest_seconds", "Rest between repetitions [s]")]:
        if meta.get(k) not in (None, ""):
            L.append("  %-30s %s" % (label + ":", meta[k]))
    L += ["",
          "  Formulas:  E_base = P_base x T      E_dyn = E_total - E_base",
          "             P_dyn  = E_dyn / T",
          "",
          "-" * 78, " PER-REPETITION RESULTS", "-" * 78,
          "%-4s %-7s %10s %10s %10s %12s %12s %12s" % (
              "Rep", "Status", "P_base[W]", "T[s]", "P_tot[W]", "E_tot[J]", "E_base[J]", "E_dyn[J]")]
    for r in rows:
        L.append("%-4s %-7s %10s %10s %10s %12s %12s %12s" % (
            r["rep"], r["status"], _fmt(r.get("baseline_power_W")),
            _fmt(r.get("execution_time_s"), 3), _fmt(r.get("total_power_W")),
            _fmt(r.get("total_energy_J")), _fmt(r.get("baseline_energy_J")),
            _fmt(r.get("dynamic_energy_J"))))
    L += ["", "-" * 78,
          " SUMMARY OVER SUCCESSFUL REPETITIONS (std = sample standard deviation)",
          "-" * 78,
          "%-30s %4s %12s %10s %10s %12s %12s" % ("Quantity", "n", "Mean", "Std", "CV[%]", "Min", "Max")]
    for k in SUMMARY_KEYS:
        if k in summ:
            s = summ[k]
            label, unit = LABEL[k]
            L.append("%-30s %4d %12.3f %10.3f %10.2f %12.3f %12.3f" % (
                "%s [%s]" % (label, unit), s["n"], s["mean"], s["std"], s["cv_percent"],
                s["min"], s["max"]))
    L.append("=" * 78)
    return "\n".join(L) + "\n"


def save_all(outdir, meta, rows):
    summ = summarize(rows)
    write_csv(os.path.join(outdir, "repetitions.csv"), rows)
    text = summary_text(meta, rows, summ)
    with open(os.path.join(outdir, "summary.txt"), "w") as f:
        f.write(text)
    with open(os.path.join(outdir, "summary.json"), "w") as f:
        json.dump({"metadata": meta, "repetitions": rows, "summary": summ}, f, indent=2)
    return text


# ----------------------------------------------------------------------------- main loop
def run_experiment(method, app_path, app_args, reps, rest_s, threads=None, results_root=None):
    app_path = os.path.abspath(app_path)
    app_name = os.path.basename(app_path)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    outdir = os.path.join(results_root or os.path.join(ROOT, "results"),
                          "%s_%s_%s" % (app_name, method.key, stamp))
    os.makedirs(outdir)

    meta = {
        "framework_version": version(), "application": app_name, "application_path": app_path,
        "arguments": " ".join(app_args), "omp_num_threads": threads or "",
        "method": method.name, "method_type": method.kind, "scope": method.scope,
        "original_script": "original-frameworks/%s/%s" % (method.folder, method.files[0]),
        "baseline": method.baseline_info,
        "hostname": socket.gethostname(), "cpu": _cpu_model(), "kernel": platform.release(),
        "started": datetime.datetime.now().isoformat(timespec="seconds"), "finished": "",
        "repetitions_requested": reps, "repetitions_completed": 0,
        "rest_seconds": rest_s, "results_dir": outdir,
    }
    rows = []
    print("\nResults directory: %s\n" % outdir)
    method.prepare()

    try:
        for i in range(1, reps + 1):
            rep_dir = os.path.join(outdir, "rep_%02d" % i)
            os.makedirs(rep_dir)
            print("=" * 70)
            print(" Repetition %d / %d   [%s]   %s" % (
                i, reps, method.name, datetime.datetime.now().strftime("%H:%M:%S")))
            print(" Running original script: %s" % meta["original_script"])
            print("=" * 70)
            row = {"rep": i, "start_time": datetime.datetime.now().isoformat(timespec="seconds")}
            try:
                row.update(method.run(rep_dir, app_path, app_args, threads))
                row["status"] = "ok"
            except (BackendError, OSError) as e:
                row["status"] = "error"
                row["error"] = str(e)
            rows.append(row)
            meta["repetitions_completed"] = sum(r["status"] == "ok" for r in rows)
            save_all(outdir, meta, rows)          # save after every repetition

            if row["status"] != "ok":
                print("\n   ERROR in repetition %d: %s" % (i, row["error"]))
                print("   See %s/original_script_output.txt and application_output.txt" % rep_dir)
                print("Experiment stopped.")
                break

            print("\n   Repetition %d results:" % i)
            print("   Baseline power : %10.2f W" % row["baseline_power_W"])
            print("   Execution time : %10.3f s" % row["execution_time_s"])
            print("   Total energy   : %10.2f J" % row["total_energy_J"])
            print("   Baseline energy: %10.2f J" % row["baseline_energy_J"])
            print("   Dynamic energy : %10.2f J" % row["dynamic_energy_J"])

            if i < reps and rest_s > 0:
                rest(rest_s)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user (Ctrl+C). Saving the repetitions completed so far ...")

    meta["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    text = save_all(outdir, meta, rows)
    print("\n" + text)
    print("Results saved in: %s" % outdir)
    print("   summary.txt      human-readable report (above)")
    print("   repetitions.csv  one row per repetition (open in Excel / pandas)")
    print("   summary.json     all values + metadata (for scripts)")
    print("   rep_XX/          everything from each repetition: original script output,")
    print("                    its own result files, and the application output")
    return outdir
