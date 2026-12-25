"""Host B runner (Linux KVM Xeon VM): hardware check, V8, V10, F2 and the confirmatory grid.

PROTOCOL 3.1 (per-session hardware re-check), 3.3-3.7, 4.6 (interleaved rounds on Host B), 5.7, 6, and the 2026-11-09 Deviations
entries (T_B = 4, mask CPUs 0-3; DRAM-residency multiple per V5). Nothing here edits PROTOCOL.md or .lab/.

Subcommands (run with the Host B venv: ~/hostB-work/venv/bin/python experiments/grid_hostB.py <cmd> ...):
  check [--write-reference]   hardware facts, compared with results/hosts/hostB_facts_reference.json (--reference to change the
                              path); llama-bench build (V1, V2);
                              disk, memory, Hugging Face reachability; RAM forecast. --write-reference records THIS machine as
                              the Host B reference: that is a decision for the author, the script never does it by itself.
  fetch --files M:Q[,M:Q]     download (resumable, SHA-256 checked, MODELS.csv rows) without measuring anything
  v8                          V8 repeatability: development model, 5 rounds, between-round CV <= 8% (Host B, 2026-12-24 deviation)
  v10                         V10 residency: peak RSS >= 0.95 x file size with -lm none, and no paging (pswpin) in the run
  f2                          F2_B: llama-bench -p 512 -n 0 on the calibration file (pp512), F2_B = 2 * P_active(cal) * pp512
  grid --multiple 4|8         the confirmatory grid: eligibility (rule 1 from the measured LLC and the V5 multiple), RAM fit
                              (rule 2), then interleaved rounds (round r runs every active cell once, permutation seed
                              20261105 + r), one precision look after round 5 (h <= 2% of the mean, else 3 more rounds, max 8),
                              excluded rounds repeated once at the end (5.7). State is kept in results/raw/B/state.json, so a
                              stopped session resumes where it stopped. Nothing is ever overwritten.
  Add --dry-run to `grid`: simulated rounds, files and hardware in a temporary folder; nothing is written to the repository.

Every command refuses to run scored work when the hardware differs from the reference (CPU model string, family/model/stepping,
microcode, LLC size, vCPU count): PROTOCOL 3.1 then treats it as a different host whose constants are re-measured first.
It never reads tok/s to decide anything except the 5.7 flags and the precision rule (variance only).
"""
import argparse
import csv
import datetime as dt
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import cells as CE  # noqa: E402  (experiments/cells.py: recorded W_read)
import grid_hostA as GA  # noqa: E402  (HF download with resume, sha256, tensor_facts, precision rule, the grid definition)
import launch  # noqa: E402  (per-thread affinity for V11)

HOST = "B"
T_B = 4
MASK_CPUS = [0, 1, 2, 3]
MASK_HEX = "0xf"
BUILD_COMMIT = "3259ab6e5dd86fad1931962d784702cb53c7877b"
DEFAULT_BENCH = os.path.expanduser("~/hostB-work/llama.cpp/build/bin/llama-bench")
FLAGS = ["-p", "0", "-n", "128", "-d", "0", "-r", "5", "-t", str(T_B), "-C", MASK_HEX, "--cpu-strict", "1", "-ngl", "0", "-fa", "off",
         "-ctk", "f16", "-ctv", "f16", "-lm", "none", "--repack", "1", "--prio", "0", "-o", "jsonl"]
FLAGS_PP512 = ["-p", "512", "-n", "0"] + FLAGS[4:]
LOAD_LIMIT = 0.3  # PROTOCOL 4.6: Host B rounds start only when the 1-min load average is below this
STEAL_LIMIT_PCT = 5.0  # PROTOCOL 5.7
RSS_FRACTION = 0.95  # V10
V8_LIMIT_PCT = 8.0  # Host B only: PROTOCOL Deviations 2026-12-24 (was 1.5)
DEFAULT_REFERENCE = os.path.join(ROOT, "results", "hosts", "hostB_facts_reference.json")
COMPARED = ["model_name", "cpu_family", "cpu_model", "stepping", "microcode", "llc_bytes", "vcpus"]
now = GA.now


# ---------------------------------------------------------------- host state and facts (Linux)
def _read(path, default=""):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return default


def mem_available():
    for line in _read("/proc/meminfo").splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) * 1024
    return 0


def counters():
    """pswpin (V10, 5.7) and steal/total jiffies (5.7) from /proc/vmstat and /proc/stat."""
    pswpin = 0
    for line in _read("/proc/vmstat").splitlines():
        if line.startswith("pswpin "):
            pswpin = int(line.split()[1])
    f = _read("/proc/stat").splitlines()[0].split()[1:]
    return {"pswpin": pswpin, "steal": int(f[7]), "total": sum(int(x) for x in f[:8])}


def sys_state():
    mhz = [float(ln.split(":")[1]) for ln in _read("/proc/cpuinfo").splitlines() if ln.startswith("cpu MHz")]
    temps = None
    try:
        import psutil

        t = psutil.sensors_temperatures()
        temps = {k: [round(x.current, 1) for x in v] for k, v in t.items()} if t else None
    except Exception:  # not available on every VM
        pass
    return {"load1": float(_read("/proc/loadavg", "0").split()[0]), "avail_gib": round(mem_available() / 2**30, 2),
            "mhz": mhz[:T_B], "temps_c": temps, **counters()}


def wait_idle(limit_s=300):
    """PROTOCOL 4.6: start only when the 1-min load average < 0.3 (max wait 300 s, then start and flag)."""
    t0 = time.time()
    while True:
        s = sys_state()
        if s["load1"] < LOAD_LIMIT:
            return s, False
        if time.time() - t0 > limit_s:
            return s, True
        time.sleep(5)


def llc_bytes():
    best = 0
    base = "/sys/devices/system/cpu/cpu0/cache"
    for d in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        if _read(f"{base}/{d}/level").strip() == "3":
            s = _read(f"{base}/{d}/size").strip().upper()
            best = int(s[:-1]) * 1024 if s.endswith("K") else int(s[:-1]) * 2**20 if s.endswith("M") else int(s or 0)
    return best


def host_facts():
    info = {}
    for line in _read("/proc/cpuinfo").splitlines():
        if ":" in line:
            k, v = [x.strip() for x in line.split(":", 1)]
            info.setdefault(k, v)
    osr = dict(ln.split("=", 1) for ln in _read("/etc/os-release").splitlines() if "=" in ln)
    flags = info.get("flags", "").split()
    return {"time_utc": now(), "model_name": info.get("model name"), "cpu_family": info.get("cpu family"),
            "cpu_model": info.get("model"), "stepping": info.get("stepping"), "microcode": info.get("microcode"),
            "vcpus": len(os.sched_getaffinity(0)), "llc_bytes": llc_bytes(),
            "mem_total_bytes": int(_read("/proc/meminfo").split()[1]) * 1024 if _read("/proc/meminfo") else None,
            "hypervisor": "hypervisor" in flags,
            "isa": sorted(f for f in flags if f.startswith(("avx512", "amx", "avx2", "avx_vnni"))),
            "kernel": platform.release(), "os": osr.get("PRETTY_NAME", "").strip('"'),
            "thp": _read("/sys/kernel/mm/transparent_hugepage/enabled").strip(), "python": sys.version.split()[0]}


def differences(facts, ref):
    return [f"{k}: reference {ref.get(k)!r}, now {facts.get(k)!r}" for k in COMPARED if facts.get(k) != ref.get(k)]


def build_problems(bench):
    out = []
    if not os.path.exists(bench):
        return [f"llama-bench not found at {bench}"]
    root = os.path.abspath(os.path.join(os.path.dirname(bench), "..", "..", ".."))
    if os.path.isdir(os.path.join(root, ".git")):
        head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        if head != BUILD_COMMIT:
            out.append(f"V1: llama.cpp HEAD is {head}, expected {BUILD_COMMIT}")
    p = subprocess.run([bench, "--list-devices"], capture_output=True, text=True)
    devs = [ln.strip() for ln in (p.stdout + p.stderr).splitlines() if ln.strip() and not ln.startswith(("Available", "build"))]
    if any(("cuda" in d.lower() or "vulkan" in d.lower() or "metal" in d.lower() or "sycl" in d.lower()) for d in devs):
        out.append(f"V2: a GPU backend is listed: {devs}")
    return out


# ---------------------------------------------------------------- one llama-bench round
class Sampler(threading.Thread):
    """Every 0.5 s while a llama-bench process runs: MemAvailable, VmRSS, per-thread allowed CPUs (V11)."""

    def __init__(self, pid):
        super().__init__(daemon=True)
        self.pid, self.stop_ev = pid, threading.Event()
        self.avail, self.rss, self.affinity = [], [], set()

    def run(self):
        try:
            import psutil

            proc = psutil.Process(self.pid)
        except Exception:
            proc = None
        while not self.stop_ev.is_set():
            self.avail.append(mem_available())
            try:
                if proc is not None:
                    self.rss.append(proc.memory_info().rss)
                for cpus in launch.linux_thread_affinities(self.pid) or []:
                    self.affinity.add(tuple(cpus))
            except Exception:
                pass
            self.stop_ev.wait(0.5)

    def finish(self):
        self.stop_ev.set()
        self.join(timeout=5)
        seen = set().union(*map(set, self.affinity)) if self.affinity else set()
        return {"min_avail_gib": round(min(self.avail) / 2**30, 2) if self.avail else None,
                "peak_rss_bytes": max(self.rss) if self.rss else None,
                "affinity_ok": bool(self.affinity) and all(set(a) <= set(MASK_CPUS) for a in self.affinity) and seen == set(MASK_CPUS)}


def real_round(bench, model_path, flags=FLAGS, key="avg_ts"):
    """One fresh llama-bench process, pinned to mask_B. Flags: pswpin increased, steal > 5% of the round's CPU time (PROTOCOL 5.7)."""
    pre, not_quiet = wait_idle()
    c0 = counters()
    cmd = [bench, "-m", model_path] + flags
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            preexec_fn=lambda: os.sched_setaffinity(0, set(MASK_CPUS)))
    smp = Sampler(proc.pid)
    smp.start()
    try:
        out, err = proc.communicate(timeout=GA.ROUND_TIMEOUT_S)
        rc, timed_out = proc.returncode, False
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        rc, timed_out = None, True
    mon = smp.finish()
    c1 = counters()
    post = sys_state()
    lines = [ln for ln in (out or "").splitlines() if ln.startswith("{")]
    if timed_out or rc != 0 or not lines:
        return {"failed": True, "timed_out": timed_out, "returncode": rc, "stderr_tail": (err or "")[-2000:], "pre": pre,
                "post": post, "monitor": mon}
    r = json.loads(lines[-1])
    steal_pct = 100.0 * (c1["steal"] - c0["steal"]) / max(1, c1["total"] - c0["total"])
    flags_out = []
    if c1["pswpin"] > c0["pswpin"]:
        flags_out.append("paging")
    if steal_pct > STEAL_LIMIT_PCT:
        flags_out.append("steal_gt_5pct")
    return {"failed": False, "value_toks": r[key], "samples": r.get("samples_ts"), "pre": pre, "post": post, "monitor": mon,
            "start_flagged_not_quiet": not_quiet, "round_flags": flags_out, "pswpin_delta": c1["pswpin"] - c0["pswpin"],
            "steal_pct": round(steal_pct, 3), "returncode": rc, "backends": r.get("backends"), "build_commit": r.get("build_commit"),
            "cpu_mask": r.get("cpu_mask"), "cpu_strict": r.get("cpu_strict"), "n_threads": r.get("n_threads"),
            "duration_s": round(time.time() - t0, 1), "time_utc": now()}


def run_with_retry(round_fn, model_path, log, flags=None):
    """PROTOCOL 5.7: a crash or a timeout is logged and the round retried once; two failures return (None, last failure)."""
    last = None
    for attempt in (1, 2):
        r = round_fn(model_path) if flags is None else round_fn(model_path, flags)
        r["attempt"] = attempt
        if not r["failed"]:
            return r, None
        log(f"round failure (attempt {attempt}) on {os.path.basename(model_path)}: rc={r.get('returncode')} timeout={r.get('timed_out')}")
        last = r
    return None, last


# ---------------------------------------------------------------- run context: state, logs, files
class Run:
    def __init__(self, a, round_fn, hf, facts, mem_fn=mem_available, facts_fn=None, quantize_fn=None):
        self.a, self.round_fn, self.hf, self.facts = a, round_fn, hf, facts
        self.mem_fn, self.facts_fn, self.quantize_fn = mem_fn, facts_fn or GA.tensor_facts, quantize_fn
        self.raw = os.path.join(a.results_dir, "raw", HOST)
        os.makedirs(os.path.join(self.raw, "sessions"), exist_ok=True)
        self.state_path = os.path.join(self.raw, "state.json")
        self.state = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {"cells": {}, "sessions": [], "files": {}}
        if hf is not None:
            hf.state = self.state
            hf.pins = self.state.setdefault("revisions", getattr(hf, "pins", {}))
        self.sid = dt.datetime.now(dt.timezone.utc).strftime("S%Y%m%dT%H%M%SZ")
        self.t0 = time.time()
        self.events = []
        self.skip = {x for x in (getattr(a, "skip", "") or "").split(",") if x}

    def log(self, msg):
        line = f"{now()} {self.sid} [B] {msg}"
        print(line, flush=True)
        self.events.append(line)
        os.makedirs(self.a.results_dir, exist_ok=True)
        with open(os.path.join(self.a.results_dir, "RUNLOG.md"), "a", encoding="utf-8") as f:
            f.write(f"- {line}\n")

    def save_state(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.state, f, indent=1)
        os.replace(tmp, self.state_path)

    def write_json(self, rel, obj):
        path = os.path.join(self.raw, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path):
            raise RuntimeError(f"refusing to overwrite {path}")
        with open(path, "w") as f:
            json.dump(obj, f, indent=1)
        return path

    def hours_left(self):
        return float("inf") if not self.a.max_hours else self.a.max_hours - (time.time() - self.t0) / 3600.0

    # -- models
    def known_row(self, filename):
        """An existing MODELS.csv row for this file (e.g. recorded on Host A), for the cross-host hash check (V3)."""
        if os.path.exists(self.a.models_csv):
            with open(self.a.models_csv, newline="") as f:
                for row in csv.DictReader(f):
                    if row["filename"] == filename or row["filename"].lower() == filename.lower():
                        return row
        return None

    def record_model(self, row):
        path = self.a.models_csv
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["model", "quant", "repo", "revision_commit", "filename", "bytes", "sha256", "licence",
                                              "downloaded_utc", "host"])
            if new:
                w.writeheader()
            w.writerow(row)

    def record_cell_row(self, cid, file, w_read, kv, d, p_active, thr, elig, v4_pct, v4_pass):
        path = self.a.cells_csv
        new = not os.path.exists(path)
        cols = ["cell", "host", "file", "W_read_bytes", "KV_bytes", "D_bytes", "P_active", "llc_bytes", "rule1_threshold_bytes",
                "rule1_eligible", "V4_outside_pct", "V4_pass", "computed_utc"]
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            if new:
                w.writeheader()
            w.writerow({"cell": cid, "host": HOST, "file": file, "W_read_bytes": w_read, "KV_bytes": kv, "D_bytes": d,
                        "P_active": p_active, "llc_bytes": self.llc, "rule1_threshold_bytes": thr, "rule1_eligible": elig,
                        "V4_outside_pct": "" if v4_pct is None else round(v4_pct, 4), "V4_pass": "" if v4_pass is None else v4_pass,
                        "computed_utc": now()})

    def check_disk(self, need):
        free = shutil.disk_usage(self.a.models_dir).free
        if free < need + 2**30:
            raise RuntimeError(f"not enough free disk: {free} bytes free, {need + 2**30} needed")

    def obtain(self, model, quant):
        """Path of the file, downloaded at the pinned revision (resumable) or made with llama-quantize; SHA-256 recorded in
        MODELS.csv once, and compared with any earlier row for the same file (V3)."""
        dest = os.path.join(self.a.models_dir, f"{model}-{quant}.gguf")
        known = self.state["files"].get(dest)
        if known and os.path.exists(dest) and GA.sha256(dest) == known["sha256"]:
            return dest, known
        if (model, quant) in GA.QUANTIZE_LOCAL:
            src, src_row = self.obtain(model, "F16")
            self.log(f"llama-quantize {os.path.basename(src)} -> {os.path.basename(dest)} ({quant}, no imatrix)")
            tmp = dest + ".part"
            p = (self.quantize_fn or self._quantize)(src, tmp, quant)
            if p.returncode != 0:
                raise RuntimeError(f"llama-quantize failed: {p.stderr[-1000:]}")
            os.replace(tmp, dest)
            row = {"model": model, "quant": quant, "repo": f"local: llama-quantize {quant} (no imatrix) of {src_row['filename']}",
                   "revision_commit": f"llama.cpp 3259ab6e; source sha256 {src_row['sha256']}", "filename": os.path.basename(dest),
                   "bytes": os.path.getsize(dest), "sha256": GA.sha256(dest), "licence": "Apache-2.0", "downloaded_utc": now(),
                   "host": HOST}
        else:
            repo = GA.REPO[model]
            rev, fname, lfs_sha, size = self.hf.find(repo, quant)
            self.check_disk(size or 0)
            self.log(f"download {repo}@{rev[:12]}/{fname} ({size} bytes)")
            digest = self.hf.download(repo, rev, fname, dest, expected_sha=lfs_sha, size=size)
            row = {"model": model, "quant": quant, "repo": repo, "revision_commit": rev, "filename": fname,
                   "bytes": os.path.getsize(dest), "sha256": digest, "licence": "Apache-2.0", "downloaded_utc": now(), "host": HOST}
        other = self.known_row(os.path.basename(dest)) or self.known_row(row["filename"])
        if other and other["host"] != HOST and other["sha256"] != row["sha256"]:
            self.log(f"V3 FAILED: {row['filename']} has SHA-256 {row['sha256']} here and {other['sha256']} on host {other['host']}")
            row["v3_mismatch_with_host_" + other["host"]] = other["sha256"]
        self.state["files"][dest] = row
        self.record_model({k: row[k] for k in ("model", "quant", "repo", "revision_commit", "filename", "bytes", "sha256", "licence",
                                               "downloaded_utc", "host")})
        self.save_state()
        return dest, row

    def _quantize(self, src, out, quant):
        q = os.path.join(os.path.dirname(self.a.bench), "llama-quantize")
        return subprocess.run([q, src, out, quant], capture_output=True, text=True)

    def ensure_dev_model(self):
        dest = os.path.join(self.a.models_dir, GA.DEV_FILE)
        if os.path.exists(dest):
            return dest
        row = self.known_row(GA.DEV_FILE)
        if not row:
            raise RuntimeError(f"{GA.DEV_FILE} is not in {self.a.models_dir} and has no row in MODELS.csv")
        self.log(f"download development model {row['filename']} at {row['revision_commit'][:12]}")
        self.hf.download(row["repo"], row["revision_commit"], row["filename"], dest, expected_sha=row["sha256"], size=int(row["bytes"]))
        return dest

    # -- the grid
    def plan(self, multiple):
        """Rule 1 from the measured LLC and the V5 multiple. W_read already recorded on Host A decides without downloading."""
        self.llc = self.facts["llc_bytes"]
        thr = multiple * self.llc
        recorded = CE.load_recorded(self.a.cells_csv, self.a.frozen)
        cells = []
        for model, quant in GA.GRID:
            cid = f"B_{model}_{quant}_d0"
            st = self.state["cells"].get(cid, {})
            if st.get("status") in ("complete", "failed", "ineligible_rule1", "DNF_final", "skipped_by_author"):
                continue
            if f"{model}:{quant}" in self.skip:
                self.state["cells"][cid] = {"status": "skipped_by_author", "note": self.a.skip_note}
                self.log(f"{cid}: planned cell NOT run, skipped at the author's request ({self.a.skip_note})")
                continue
            if st.get("status") == "running":  # resumed: the file may have been deleted, the ledger row exists
                path, row = self.obtain(model, quant)
                cells.append({"cid": cid, "model": model, "quant": quant, "path": path})
                continue
            rec = recorded.get((model, quant))
            if rec is not None and rec["W_read_bytes"] < thr:
                self.record_cell_row(cid, f"{model}-{quant}.gguf", rec["W_read_bytes"], rec["KV_bytes"], rec["D_bytes"],
                                     rec["P_active"], thr, False, None, None)
                self.state["cells"][cid] = {"status": "ineligible_rule1", "W_read_bytes": rec["W_read_bytes"], "source": rec["source"]}
                self.log(f"{cid}: ineligible under rule 1 (W_read {rec['W_read_bytes']} < {thr}, {rec['source']}); not downloaded")
                continue
            path, row = self.obtain(model, quant)
            facts = self.facts_fn(path)
            elig = facts["W_read_bytes"] >= thr
            self.record_cell_row(cid, os.path.basename(path), facts["W_read_bytes"], facts["KV_bytes"], facts["D_bytes"],
                                 facts["P_active"], thr, elig, facts["V4_outside_pct"], facts["V4_pass"])
            if not facts["V4_pass"]:
                self.log(f"{cid}: V4 failed ({facts['V4_outside_pct']:.3f}% outside the tensor table): cell still run, flagged")
            if not elig:
                self.state["cells"][cid] = {"status": "ineligible_rule1", "W_read_bytes": facts["W_read_bytes"], "source": "computed"}
                self.log(f"{cid}: ineligible under rule 1 (W_read {facts['W_read_bytes']} < {thr})")
                continue
            need = facts["file_bytes"] + facts["KV_bytes"] + GA.MARGIN_BYTES
            avail = self.mem_fn()
            if avail < need:
                self.write_json(f"{cid}/{self.sid}_DNF.json", {"cell": cid, "session": self.sid, "status": "DNF",
                                                               "available_bytes": avail, "needed_bytes": need,
                                                               "note": "PROTOCOL 3.5 rule 2 failed at the start; DNF is final only "
                                                                       "after a fresh restart with no other programs"})
                self.state["cells"][cid] = {"status": "DNF", "session": self.sid}
                self.log(f"{cid}: RAM fit failed ({avail} < {need} bytes): recorded DNF for this session")
                continue
            self.state["cells"][cid] = {"status": "running", "rounds": [], "target": GA.ROUNDS, "looked": False,
                                        "sha256": row["sha256"], "tensor_facts": facts, "repeats": {}}
            cells.append({"cid": cid, "model": model, "quant": quant, "path": path})
        self.save_state()
        return cells

    def run_rounds(self, cells, rng_factory):
        st = self.state["cells"]

        def active():
            return [c for c in cells if st[c["cid"]]["status"] == "running" and len(st[c["cid"]]["rounds"]) < st[c["cid"]]["target"]]

        stopped = False
        while True:
            act = active()
            if not act:
                break
            if self.hours_left() <= 0:
                self.log("time budget reached: stopping; the next session resumes with the rounds still missing")
                stopped = True
                break
            r = min(len(st[c["cid"]]["rounds"]) for c in act) + 1
            part = [c for c in act if len(st[c["cid"]]["rounds"]) == r - 1]
            for i in rng_factory(GA.SEED_ORDER + r).permutation(len(part)):
                c = part[int(i)]
                cs = st[c["cid"]]
                rr, fail = run_with_retry(self.round_fn, c["path"], self.log)
                if rr is None:
                    cs["status"] = "failed"
                    cs["failure"] = fail
                    self.log(f"{c['cid']}: failed after two round failures (PROTOCOL 5.7)")
                else:
                    rr["round_index"] = len(cs["rounds"])
                    self.write_json(f"{c['cid']}/{self.sid}_round{rr['round_index']:02d}.json", {"cell": c["cid"], "round": rr})
                    cs["rounds"].append({"index": rr["round_index"], "value_toks": rr["value_toks"], "flags": rr["round_flags"],
                                         "affinity_ok": rr["monitor"]["affinity_ok"], "session": self.sid})
                self.save_state()
            for c in part:  # one precision look, after the 5th round (PROTOCOL 4.6)
                cs = st[c["cid"]]
                if cs["status"] == "running" and not cs["looked"] and len(cs["rounds"]) == GA.ROUNDS:
                    cs["looked"] = True
                    ok, rel = GA.precision_ok([x["value_toks"] for x in cs["rounds"]])
                    if not ok:
                        cs["target"] = GA.ROUNDS + GA.EXTRA_ROUNDS
                        self.log(f"{c['cid']}: precision h/mean = {rel} > 2%: 3 more rounds (one look, max 8)")
            self.save_state()
        return stopped

    def repeats(self, cells):
        """PROTOCOL 5.7: each excluded round is repeated once, at the end; the repeat replaces it. Flagged again: kept, flagged."""
        st = self.state["cells"]
        for c in cells:
            cs = st[c["cid"]]
            if cs["status"] != "running":
                continue
            for x in cs["rounds"]:
                if x["flags"] and str(x["index"]) not in cs["repeats"]:
                    if not os.path.exists(c["path"]):
                        c["path"], _ = self.obtain(c["model"], c["quant"])
                    rr, fail = run_with_retry(self.round_fn, c["path"], self.log)
                    cs["repeats"][str(x["index"])] = {"value_toks": None if rr is None else rr["value_toks"],
                                                      "flags": [] if rr is None else rr["round_flags"], "failed": rr is None}
                    if rr is not None:
                        self.write_json(f"{c['cid']}/{self.sid}_repeat_of_round{x['index']:02d}.json", {"cell": c["cid"], "round": rr})
                    self.log(f"{c['cid']}: round {x['index']} repeated (flagged again: {bool(rr and rr['round_flags'])})")
                    self.save_state()

    def finalize(self, cells):
        st = self.state["cells"]
        for c in cells:
            cs = st[c["cid"]]
            if cs["status"] != "running" or len(cs["rounds"]) < cs["target"]:
                continue
            values, flagged = [], []
            for x in cs["rounds"]:
                rep = cs["repeats"].get(str(x["index"]))
                if x["flags"] and rep and not rep["failed"]:
                    values.append(rep["value_toks"])
                    if rep["flags"]:
                        flagged.append(x["index"])
                else:
                    values.append(x["value_toks"])
                    if x["flags"]:
                        flagged.append(x["index"])
            ok, rel = GA.precision_ok(values)
            rec = {"cell": c["cid"], "host": HOST, "session": self.sid, "file": os.path.basename(c["path"]),
                   "tensor_facts": cs["tensor_facts"], "values": values, "mean_toks": statistics.mean(values),
                   "precision_h_over_mean": rel, "precision_met": ok, "imprecise": (len(values) >= GA.ROUNDS and not ok),
                   "rounds_flagged_after_repeat": flagged, "excluded_round_indices": [x["index"] for x in cs["rounds"] if x["flags"]],
                   "n_rounds": len(values), "V11_pass": all(x.get("affinity_ok", True) for x in cs["rounds"]), "status": "complete"}
            path = self.write_json(f"{c['cid']}/{self.sid}_cell.json", rec)
            cs["status"], cs["cell_file"] = "complete", path
            self.log(f"{c['cid']}: complete, {len(values)} rounds, mean {rec['mean_toks']:.4f}, h/mean {rel}, "
                     f"flagged after repeat {flagged}")
        self.save_state()

    def grid(self, multiple, rng_factory):
        self.state["sessions"].append({"id": self.sid, "start_utc": now(), "facts": self.facts, "multiple": multiple})
        self.save_state()
        self.log(f"session start; LLC {self.facts['llc_bytes']} bytes, multiple {multiple}, T_B {T_B}, budget {self.a.max_hours or 'none'} h")
        cells = self.plan(multiple)
        if not cells:
            self.log("nothing to run: every planned cell is complete, failed, ineligible or DNF")
        else:
            self.log(f"cells to run (canonical order): {[c['cid'] for c in cells]}")
            stopped = self.run_rounds(cells, rng_factory)
            if not stopped:
                self.repeats(cells)
                self.finalize(cells)
        self.state["sessions"][-1]["end_utc"] = now()
        self.save_state()
        left = {cid: s["status"] for cid, s in self.state["cells"].items() if s["status"] in ("running",)}
        self.write_json(f"sessions/{self.sid}.json", {"id": self.sid, "facts": self.facts, "events": self.events, "multiple": multiple,
                                                      "cell_status": {k: v["status"] for k, v in self.state["cells"].items()}})
        self.log(f"session end; cells still running (unfinished): {sorted(left)}")
        return 0


# ---------------------------------------------------------------- validation and constants
def cmd_v8(a, run):
    dev = run.ensure_dev_model()
    rounds = []
    for _ in range(5):
        r, fail = run_with_retry(run.round_fn, dev, run.log)
        if r is None:
            run.log("V8: a round failed twice; stopping")
            return 3
        rounds.append(r)
    v = [r["value_toks"] for r in rounds]
    cv = 100.0 * statistics.pstdev(v) / statistics.mean(v)
    res = {"model": GA.DEV_FILE, "host": HOST, "session": run.sid, "rounds": rounds, "values": v, "mean_toks": statistics.mean(v),
           "between_round_cv_pct": cv, "V8_limit_pct": V8_LIMIT_PCT, "V8_pass": cv <= V8_LIMIT_PCT,
           "V11_pass": all(r["monitor"]["affinity_ok"] for r in rounds), "n_flagged": sum(1 for r in rounds if r["round_flags"]),
           "facts": run.facts, "definition": "V8: 5 rounds, each a fresh llama-bench (warm-up + 5 reps of tg128), development model, "
                                              "T_B = 4, CPUs 0-3; between-round CV limit 8% (PROTOCOL Deviations 2026-12-24)"}
    out = os.path.join(a.results_dir, "hosts", f"hostB_v8_{run.sid}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("values", "between_round_cv_pct", "V8_pass", "V11_pass", "n_flagged")}, indent=1))
    return 0


def cmd_v10(a, run):
    dev = run.ensure_dev_model()
    size = os.path.getsize(dev)
    r, fail = run_with_retry(run.round_fn, dev, run.log)
    if r is None:
        run.log("V10: the round failed twice")
        return 3
    peak = r["monitor"]["peak_rss_bytes"]
    res = {"model": GA.DEV_FILE, "host": HOST, "session": run.sid, "file_bytes": size, "peak_rss_bytes": peak,
           "peak_over_file": None if not peak else peak / size,
           "V10_residency_pass": bool(peak and peak >= RSS_FRACTION * size), "pswpin_delta": r["pswpin_delta"],
           "V10_paging_pass": r["pswpin_delta"] == 0, "round": r, "facts": run.facts,
           "definition": "V10 on Host B: peak RSS of llama-bench >= 0.95 x file size with -lm none; pswpin does not increase in the run"}
    out = os.path.join(a.results_dir, "hosts", f"hostB_v10_{run.sid}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("file_bytes", "peak_rss_bytes", "peak_over_file", "V10_residency_pass", "V10_paging_pass")},
                     indent=1))
    return 0


def cmd_f2(a, run):
    path, row = run.obtain(*GA.CAL)
    frozen = json.load(open(a.frozen))
    p_active = int(frozen["inputs"]["P_active_cal"])
    r, fail = run_with_retry(run.round_fn, path, run.log, FLAGS_PP512)
    if r is None:
        run.log("F2: the round failed twice")
        return 3
    pp512 = r["value_toks"]
    res = {"host": HOST, "session": run.sid, "model": os.path.basename(path), "model_sha256": row["sha256"], "pp512_B_toks": pp512,
           "samples_toks": r.get("samples"), "P_active_cal": p_active, "F2_B_flops": 2.0 * p_active * pp512,
           "n_threads": r.get("n_threads"), "affinity_ok": r["monitor"]["affinity_ok"], "round_flags": r["round_flags"],
           "build_commit": r.get("build_commit"), "backends": r.get("backends"), "facts": run.facts, "frozen": False,
           "definition": "pp512_B = llama-bench -p 512 -n 0 -t 4 -r 5 on the calibration file; F2_B = 2 * P_active(cal) * pp512_B"}
    out = os.path.join(a.results_dir, "hosts", f"hostB_f2_{run.sid}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("pp512_B_toks", "F2_B_flops", "affinity_ok", "round_flags")}, indent=1))
    return 0


# ---------------------------------------------------------------- entry points
def sizes_forecast(avail):
    sizes = {"Qwen3-0.6B": {"Q4_K_M": 0.48e9, "Q8_0": 0.81e9, "F16": 1.51e9},
             "Qwen3-1.7B": {"Q4_K_M": 1.28e9, "Q8_0": 2.17e9, "F16": 4.07e9},
             "Qwen3-4B": {"Q4_K_M": 2.5e9, "Q8_0": 4.28e9}}
    return [(f"B_{m}_{q}_d0", round((sizes[m][q] + 0.05e9 + GA.MARGIN_BYTES) / 2**30, 2), avail >= sizes[m][q] + 0.05e9 + GA.MARGIN_BYTES)
            for m, q in GA.GRID]


def hf_reachable():
    import urllib.request

    try:
        urllib.request.urlopen(urllib.request.Request("https://huggingface.co/", method="HEAD"), timeout=15)
        return True
    except Exception as e:
        return f"no: {type(e).__name__}"


def reference_problems(facts, reference):
    if not os.path.exists(reference):
        return ["no hardware reference: run `check --write-reference` on the machine the author accepts as Host B (PROTOCOL 3.1)"]
    diff = differences(facts, json.load(open(reference)))
    return [f"hardware differs from the Host B reference (PROTOCOL 3.1: a different host, never pooled; re-measure B1, B2, F1, F2 "
            f"first and log a dated deviation): {d}" for d in diff]


def cmd_check(a, facts):
    problems = build_problems(a.bench)
    if len(os.sched_getaffinity(0)) < T_B or not set(MASK_CPUS) <= os.sched_getaffinity(0):
        problems.append(f"CPUs {MASK_CPUS} are not all available to this process")
    free = shutil.disk_usage(a.models_dir if os.path.isdir(a.models_dir) else os.path.expanduser("~")).free
    if free < 12 * 2**30:
        problems.append(f"only {free / 2**30:.1f} GiB free on the model drive (the Host B files total about 11 GB)")
    if a.write_reference:
        if os.path.exists(a.reference) and not a.force:
            print(f"{a.reference} exists; use --force to replace it (a decision for the author)")
            return 2
        os.makedirs(os.path.dirname(a.reference), exist_ok=True)
        json.dump(facts, open(a.reference, "w"), indent=1)
        print(f"recorded this machine as the Host B reference: {a.reference}")
    else:
        problems += reference_problems(facts, a.reference)
    print(json.dumps({k: facts[k] for k in ("model_name", "cpu_family", "cpu_model", "stepping", "microcode", "vcpus", "llc_bytes",
                                            "mem_total_bytes", "isa", "kernel", "thp")}, indent=1))
    print(f"load1 {sys_state()['load1']}  MemAvailable {mem_available() / 2**30:.2f} GiB  free disk {free / 2**30:.1f} GiB")
    print(f"Hugging Face reachable: {hf_reachable()}")
    print("RAM-fit forecast (needed GiB, fits now?):")
    for c, need, fits in sizes_forecast(mem_available()):
        print(f"  {c:28s} {need:5.2f}  {'yes' if fits else 'NO'}")
    if problems:
        print("\nNOT READY:\n  - " + "\n  - ".join(problems))
        return 2
    print("\nCheck passed.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "fetch", "v8", "v10", "f2", "grid"])
    ap.add_argument("--bench", default=DEFAULT_BENCH)
    ap.add_argument("--models-dir", default=os.path.expanduser("~/hostB-models"))
    ap.add_argument("--results-dir", default=os.path.join(ROOT, "results"))
    ap.add_argument("--models-csv", default=os.path.join(HERE, "MODELS.csv"))
    ap.add_argument("--cells-csv", default=os.path.join(HERE, "CELLS.csv"))
    ap.add_argument("--frozen", default=os.path.join(ROOT, "results", "frozen_constants.json"))
    ap.add_argument("--multiple", type=int, choices=[4, 8], help="DRAM-residency multiple for this host (V5); required for grid")
    ap.add_argument("--max-hours", type=float, default=0.0, help="stop starting rounds after this many hours (0 = no limit)")
    ap.add_argument("--reference", default=DEFAULT_REFERENCE, help="hardware reference file (PROTOCOL 3.1 per-session re-check)")
    ap.add_argument("--skip", default="", help="grid: comma list of Model:Quant planned cells NOT to run (recorded as skipped_by_author)")
    ap.add_argument("--skip-note", default="author's decision", help="reason recorded for --skip")
    ap.add_argument("--files", help="fetch only: comma list of Model:Quant, e.g. Qwen3-4B:Q4_K_M,Qwen3-1.7B:F16")
    ap.add_argument("--write-reference", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="grid only: simulated rounds, files and hardware in a temporary folder")
    a = ap.parse_args(argv)
    if a.dry_run:
        if a.cmd != "grid":
            ap.error("--dry-run applies to grid only")
        return dry_run(a)
    facts = host_facts()
    if a.cmd == "check":
        return cmd_check(a, facts)
    if a.cmd == "fetch":  # download at the pinned revision, SHA-256 against the Hugging Face LFS hash, rows in MODELS.csv
        os.makedirs(a.models_dir, exist_ok=True)
        run = Run(a, None, GA.HF({}, a.models_csv), facts)
        for spec in (a.files or "").split(","):
            model, quant = spec.split(":")
            path, row = run.obtain(model, quant)
            run.log(f"fetched {path} ({row['bytes']} bytes, sha256 {row['sha256']})")
        return 0
    problems = build_problems(a.bench) + reference_problems(facts, a.reference)
    if a.cmd == "grid" and not a.multiple:
        problems.append("--multiple 4 or 8 is required (the V5 outcome for this host)")
    if problems:
        print("NOT STARTING:\n  - " + "\n  - ".join(problems))
        return 2
    os.makedirs(a.models_dir, exist_ok=True)
    run = Run(a, lambda p, flags=FLAGS: real_round(a.bench, p, flags), GA.HF({}, a.models_csv), facts)
    if a.cmd == "v8":
        return cmd_v8(a, run)
    if a.cmd == "v10":
        return cmd_v10(a, run)
    if a.cmd == "f2":
        return cmd_f2(a, run)
    import numpy as np

    return run.grid(a.multiple, np.random.default_rng)


# ---------------------------------------------------------------- dry run
def dry_run(a):
    import random
    import tempfile

    import numpy as np

    tmp = tempfile.mkdtemp(prefix="grid_hostB_dry_")
    a.results_dir, a.models_dir = os.path.join(tmp, "results"), os.path.join(tmp, "models")
    a.models_csv, a.cells_csv = os.path.join(tmp, "MODELS.csv"), os.path.join(tmp, "CELLS.csv")
    a.frozen = os.path.join(ROOT, "results", "frozen_constants.json")
    os.makedirs(a.models_dir)
    # real recorded W_read of the six files already measured on Host A, as CELLS.csv rows in the temp folder
    src = os.path.join(HERE, "CELLS.csv")
    if os.path.exists(src):
        shutil.copy(src, a.cells_csv)
    rnd = random.Random(7)
    log_rounds = []

    def fake_round(path, flags=None):
        if rnd.random() < 0.03:
            return {"failed": True, "returncode": 1, "timed_out": False}
        base = 4.0 if "4B-Q8" in path else 7.0 if "4B-Q4" in path else 5.0
        fl = ["paging"] if rnd.random() < 0.06 else (["steal_gt_5pct"] if rnd.random() < 0.04 else [])
        v = base * (1 + rnd.gauss(0, 0.012))
        log_rounds.append(os.path.basename(path))
        return {"failed": False, "value_toks": v, "samples": [], "round_flags": fl, "pswpin_delta": 1 if fl else 0, "steal_pct": 0.1,
                "monitor": {"affinity_ok": True, "peak_rss_bytes": 10**9, "min_avail_gib": 5.0}, "pre": {}, "post": {},
                "start_flagged_not_quiet": False}

    class FakeHF:
        def __init__(self):
            self.state, self.pins = {}, {}

        def find(self, repo, quant):
            return "0" * 40, f"{repo.split('/')[1][:-5]}-{quant}.gguf", None, 1000

        def download(self, repo, rev, fname, dest, expected_sha=None, size=None):
            open(dest, "wb").write(os.urandom(1000))
            return GA.sha256(dest)

    # the two files not yet measured on Host A, and the file sizes of the two 4B files (rule 2 needs the file size)
    w_read = {"Qwen3-1.7B-Q4_K_M": 1.1e9, "Qwen3-1.7B-F16": 3.44e9, "Qwen3-4B-Q4_K_M": 2491323904, "Qwen3-4B-Q8_0": 4274448384}  # the 4B values equal the recorded ones

    def fake_facts(path):
        key = os.path.basename(path)[:-5]
        return {"file": os.path.basename(path), "W_read_bytes": int(w_read.get(key, 10**9)), "KV_bytes": 7340032,
                "D_bytes": 10**9, "P_active": 10**9, "file_bytes": int(w_read.get(key, 10**9)), "V4_outside_pct": 0.3, "V4_pass": True}

    facts = {"time_utc": now(), "llc_bytes": 260 * 2**20, "vcpus": 4, "dry_run": True}
    results = []
    for k in (1, 2):  # pass 2 resumes: finished cells are skipped, the DNF cell is retried with enough memory
        mem = (lambda: int(4.4 * 2**30)) if k == 1 else (lambda: 20 * 2**30)  # pass 1: not enough memory for the 4B Q8_0 file
        run = Run(a, fake_round, FakeHF(), facts, mem_fn=mem, facts_fn=fake_facts)
        results.append(run.grid(a.multiple or 8, np.random.default_rng))
        time.sleep(1.1)  # a new session id
    st = json.load(open(os.path.join(a.results_dir, "raw", HOST, "state.json")))
    print("\nstatus per cell:", {k.replace("B_", "").replace("_d0", ""): v["status"] for k, v in st["cells"].items()})
    print(f"rounds run: {len(log_rounds)}")
    print(f"\nDRY RUN finished (rc {results}); outputs in {tmp} (nothing written to the repository)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
