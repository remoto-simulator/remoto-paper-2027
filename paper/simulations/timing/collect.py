"""Gathers the measured computing times of the comparison with other packages into timings.csv.

Reads raw/hm/tempos.csv (the H-reflex protocol: ReMoto 4.8.0 and the Fortran version, alternating)
and raw/pool/tempos.csv (a pool of 100 motoneurons: ReMoto 4.8.0 and MyoGen 0.13.0, alternating),
written by the scripts of scripts/, and writes one row per run. raw/cpu-windows.csv, when present,
holds the total processor use of the host every 10 s (the two programs ran in a Linux virtual
machine, whose load average does not see what else the host was running); its mean over each run
goes to the column windows_cpu_percent. Standard library only.

Use: python -I paper/simulations/timing/collect.py
"""
import csv
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# simulations per run and simulated time of each, in s
HM = {"remoto": (33, 0.050), "fortran": (35, 0.050)}
POOL_S = 15.0

FIELDS = ["case", "run", "program", "condition", "start", "simulations", "simulated_s", "wall_s", "cpu_user_s",
          "cpu_system_s", "peak_rss_MB", "load_before", "load_after", "exit_code", "wall_per_simulation_s",
          "wall_per_simulated_s", "loop_s", "windows_cpu_percent", "note"]


def rows(name):
    path = os.path.join(HERE, "raw", name, "tempos.csv")
    if not os.path.exists(path):
        return []
    with io.open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.reader(f)][1:]


def host_cpu():
    """The samples of the processor use of the host: (second of the day, percent)."""
    path = os.path.join(HERE, "raw", "cpu-windows.csv")
    if not os.path.exists(path):
        return []
    out = []
    with io.open(path, encoding="utf-8-sig") as f:
        for line in f.read().split("\n")[1:]:
            if "," in line:
                t, v = line.strip().split(",")[:2]
                out.append((clock(t), float(v)))
    return out


def host_mean(samples, start, wall):
    """Mean processor use of the host over a run, or '' with fewer than three samples in it."""
    a = clock(start)
    v = [x for t, x in samples if a <= t <= a + float(wall)]
    return f"{sum(v) / len(v):.0f}" if len(v) >= 3 else ""


def clock(s):
    """A duration written as mm:ss or hh:mm:ss, in s."""
    v = 0
    for part in s.split(":"):
        v = 60 * v + int(part)
    return v


def main():
    out = []
    cpu = host_cpu()
    for r in rows("hm"):
        label, _, cond, start, wall, user, system, peak, c0, c1, code = r[:11]
        if "remoto" in label:
            n, dur = HM["remoto"]
            t, p = re.search(r"threads=(\d+) parallel=(\d+)", cond).groups()
            program, condition = "ReMoto 4.8.0", f"{t} thread{'s' if t != '1' else ''}; {p} run{'s' if p != '1' else ''} at a time"
            note = ""
        else:
            n, dur = HM["fortran"]
            m = cond.split("=")[1]
            program = "ReMoto in Fortran (projectFR 695f370)"
            condition = "MKL threads: default" if m == "padrao" else f"MKL threads: {m}"
            note = "exit code 2 after the last simulation: gnuplot is not installed" if code == "2" else ""
        out.append(["hm", label, program, condition, start, n, f"{n * dur:.2f}", wall, user, system, f"{int(peak) / 1024:.0f}",
                    c0, c1, code, f"{float(wall) / n:.2f}", f"{float(wall) / (n * dur):.1f}", "", host_mean(cpu, start, wall), note])
    for r in rows("pool"):
        label, _, cond, start, wall, user, system, peak, c0, c1, code = r[:11]
        extra = ",".join(r[11:])
        loop, note = "", ""
        if "myogen" in label:
            program, condition = "MyoGen 0.13.0 (NEURON 8.2.7)", "example 03 as shipped; step 0.1 ms"
            m = re.search(r"la.o ([0-9:]+)", extra)
            loop = str(clock(m.group(1))) if m else ""
            # the summary that the example prints: raw/pool/<run>.summary
            summary = os.path.join(HERE, "raw", "pool", label + ".summary")
            if os.path.exists(summary):
                text = io.open(summary, encoding="utf-8").read()
                a = re.search(r"Active neurons: *(\d+) */ *(\d+)", text)
                b = re.findall(r"Mean firing rate: *([0-9.]+)", text)
                if a and b:
                    note = f"{a.group(1)} of {a.group(2)} motoneurons active; {b[-1]} spikes/s on average over the active ones"
        else:
            t = re.search(r"threads=(\d+)", cond).group(1)
            program, condition = "ReMoto 4.8.0", f"{t} thread{'s' if t != '1' else ''}; step 0.05 ms"
            m = re.search(r"(\d+) disparos", extra)
            note = f"{m.group(1)} motoneuron spikes ({int(m.group(1)) / POOL_S / 100:.1f} spikes/s per motoneuron of the pool)" if m else ""
        out.append(["pool", label, program, condition, start, 1, f"{POOL_S:.2f}", wall, user, system, f"{int(peak) / 1024:.0f}",
                    c0, c1, code, wall, f"{float(wall) / POOL_S:.1f}", loop, host_mean(cpu, start, wall), note])
    with io.open(os.path.join(HERE, "timings.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for r in out:
            assert not any("," in str(c) for c in r), r  # figs-ni.js splits the lines at the commas
            w.writerow(r)
    print(f"timings.csv: {len(out)} runs")


if __name__ == "__main__":
    main()
