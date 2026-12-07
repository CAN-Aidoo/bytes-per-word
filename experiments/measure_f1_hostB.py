"""F1 on Host B (PROTOCOL 3.4): 5 process runs of experiments/f1_gemm.py under experiments/launch.py.

T_B = 4, mask_B = CPUs 0-3 (2026-11-09 Deviations entry). F1_B = median of the 5 process values (GFLOP/s); V9 for F1: CV <= 3%.
Run with the Host B venv (pinned NumPy): ~/hostB-work/venv/bin/python experiments/measure_f1_hostB.py --out <json>.
Writes JSON to --out only. Reports; never edits PROTOCOL.
"""
import argparse
import json
import os
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T_B = 4
MASK_B = [0, 1, 2, 3]


def steal():
    f = open("/proc/stat").readline().split()[1:]
    return int(f[7]), sum(int(x) for x in f[:8])


def one_run():
    env = dict(os.environ, OPENBLAS_NUM_THREADS=str(T_B), OMP_NUM_THREADS=str(T_B))
    p = subprocess.run([sys.executable, os.path.join(HERE, "launch.py"), "--threads", str(T_B), "--cpus", ",".join(map(str, MASK_B)),
                        "--", sys.executable, os.path.join(HERE, "f1_gemm.py")], capture_output=True, text=True, env=env)
    out = json.loads(p.stdout.strip().splitlines()[-1])
    meta = json.loads([ln for ln in p.stderr.splitlines() if ln.startswith("{")][-1])
    out["affinity_ok"] = meta["affinity_matches_mask"]
    out["returncode"] = meta["returncode"]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--runs", type=int, default=5)
    a = ap.parse_args()
    s0 = steal()
    runs = [one_run() for _ in range(a.runs)]
    s1 = steal()
    vals = [r["gflops_median"] for r in runs]
    cv = 100.0 * statistics.pstdev(vals) / statistics.mean(vals)
    res = {
        "frozen": False, "threads": T_B, "mask_cpus": MASK_B, "runs_n": a.runs,
        "F1_B_gflops": statistics.median(vals), "process_values": vals, "cv_pct": cv, "V9_F1_pass": cv <= 3.0,
        "numpy": runs[0]["numpy"],
        "V12_openblas_named": all(r["openblas_in_config"] for r in runs),
        "V11_pass": all(r["affinity_ok"] for r in runs),
        "all_returncode_0": all(r["returncode"] == 0 for r in runs),
        "steal_pct_of_cpu_time": 100.0 * (s1[0] - s0[0]) / max(1, s1[1] - s0[1]),
        "show_config": runs[0]["show_config"],
        "runs": [{k: v for k, v in r.items() if k != "show_config"} for r in runs],
        "definition": "F1_B = median of 5 process values (GFLOP/s); each process = 1 warm-up + 5 timed 4096^3 float32 NumPy "
                      "matmuls (FLOPs = 2 n^3); T_B = 4, mask_B = CPUs 0-3 via experiments/launch.py",
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ("F1_B_gflops", "process_values", "cv_pct", "V9_F1_pass", "numpy", "V12_openblas_named",
                                          "V11_pass", "all_returncode_0", "steal_pct_of_cpu_time")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
