"""Analysis stages after the freeze (PROTOCOL 4.5, 5.1-5.4, 5.7, 8, 9). numpy only, deterministic, no network.

Every number comes from files under results/ and experiments/CELLS*.csv. Nothing here fits a constant: eta, eta', eta'2 are read from
results/frozen_constants.json and the Host B constants from results/hostB_constants.json (written once by `analyse.py hostB`).

Interpretations the protocol leaves open are listed in INTERPRETATIONS and written into the output file, so they are visible and
can be overruled by a dated deviation.
"""
import csv
import glob
import itertools
import json
import math
import os
import re
import sys

import numpy as np

SEED = 20261108
NBOOT = 10000
MAPE_LIMIT = 20.0
LLC_B = 528482304  # 504 MiB machine of record (PROTOCOL Deviations 2026-12-24, 2026-12-25)
MULT_B = 4
LLC_A = 8 * 2**20
MULT_A = 4
# Author decision (decision card, 2026-12-25): the skipped Host B 1.7B F16 is NOT a planned cell for the 75% rule (2 planned cells).
HOSTB_COUNT_SKIPPED = False
# A Host A cell the author could not or did not run (for example a model that could not be downloaded) is recorded in
# results/raw/A/not_run.json {cell: reason}. It is neither DNF (never attempted, so rule 2 never decided) nor failed. It is COUNTED as a planned
# eligible evaluation cell for the 75% rule (the conservative reading of 5.7: a skip can never help the positive claim). Host B's
# skipped_by_author cell is not counted (2026-12-25 deviation); the two differ on purpose and the difference is disclosed.
HOSTA_COUNT_NOT_RUN = True
DONE_A = {"complete", "DNF", "failed", "not_run"}
DONE_B = {"complete", "DNF", "failed", "ineligible_rule1", "skipped_by_author"}
# Confirmation set (Appendix H) statuses. ineligible_rule1 (HB1, HB3, HB4 on Host B) and skipped_resource_rule (HA4: free disk < 12 GB,
# recorded before the session) are not planned; DNF is not planned (2026-11-09 completeness entry); not_run (never attempted, e.g. a file
# that could not be downloaded) IS planned, as for the grid (2026-12-26 entry): a skip can never help the confirmation.
DONE_CONFIRM = {"complete", "DNF", "failed", "not_run", "ineligible_rule1", "skipped_resource_rule"}
CAL_CELL = "A_Qwen3-1.7B_Q8_0_d0"
GRID = [("Qwen3-0.6B", "Q4_K_M"), ("Qwen3-0.6B", "Q8_0"), ("Qwen3-0.6B", "F16"), ("Qwen3-1.7B", "Q4_K_M"),
        ("Qwen3-1.7B", "Q8_0"), ("Qwen3-1.7B", "F16"), ("Qwen3-4B", "Q4_K_M"), ("Qwen3-4B", "Q8_0")]
PAIRS = [("Q4_K_M", "Q8_0", "C1"), ("Q8_0", "F16", "C2")]  # (lower-bit a, higher-bit b)
# Design values fixed by PROTOCOL.md (section in the comment); emitted as macros so the paper never types them.
DESIGN = {
    "MapeThreshold": (f"{MAPE_LIMIT:g}\\,\\%", "5.2"), "BootstrapResamples": (f"{NBOOT:,}".replace(",", "\\,"), "5.1"),
    "BootstrapSeed": (str(SEED), "5.1"), "RunOrderSeed": ("20261105", "3.7"), "ConfirmOrderSeed": ("20261106", "3.7"),
    "ExploratoryOrderSeed": ("20261107", "3.7"), "RoundsPerCell": ("5", "4.6"), "RoundsMax": ("8", "4.6"), "RoundsCalibration": ("10", "4.6"),
    "GeneratedTokens": ("128", "3.7"), "PromptTokens": ("0", "3.7"), "Depth": ("0", "3.7"), "ThreadsA": ("6", "3.7"), "ThreadsB": ("4", "Deviations 2026-11-09"),
    "PrecisionTarget": ("2\\,\\%", "4.6"), "SentinelLimit": ("5\\,\\%", "4.6"), "BandFactor": ("1.5", "4.5"), "CompletenessFraction": ("75\\,\\%", "5.7"), "QtwoMinPairs": ("5", "5.3"),
    "LlcMultiple": (str(MULT_A), "3.5"), "LlcBytesB": (f"{LLC_B}", "Deviations 2026-12-24"), "LlcBytesA": (f"{LLC_A}", "3.1"),
    "KvBytesPerElement": ("2", "4.2"),
}
INTERPRETATIONS = [
    "Block choice for Host A follows 5.7 from the block files (primary unless sentinel-flagged; a re-run with deviation <= 5% replaces it, else the smaller deviation); results/raw/A/state.json 'block' is not used.",
    "Guard (PROTOCOL 8): status is read from results/raw/*/state.json (CELLS.csv has no status column); skipped_by_author and ineligible_rule1 count as decided.",
    "Host B planned cells for the 75% rule: complete + failed cells; skipped_by_author not counted (author decision 2026-12-25).",
    "MAPE with B2 uses eta_B2 = tok_s_cal * D_cal / B2_A (same calibration cell, same construction as eta); not specified by the protocol.",
    "V7 agreement: |r1 / r2 - 1| <= 0.15 with r1 = B1_A/B1_B and r2 = B2_A/B2_B; the protocol says 'within 15%' without a formula.",
    "Bootstrap RNG: numpy default_rng(20261108), freshly seeded for each test, order Q1 A, Q1 B, Q2 (primary), Q2 cluster; unspecified in the protocol.",
    "Q2 sign-flip p = share of the 2^n sign vectors whose mean of signed deltas is >= the observed mean (tolerance 1e-12).",
]


def _j(root, *p):
    with open(os.path.join(root, *p)) as f:
        return json.load(f)


# ---------------------------------------------------------------- Host B constants
def freeze_hostB(root):
    out = os.path.join(root, "results", "hostB_constants.json")
    if os.path.exists(out):
        sys.exit(f"{out} exists; Host B constants are frozen.")
    bw = _j(root, "results", "hosts", "hostB_bw_T4_504MiB.json")
    s1 = _j(root, "results", "hosts", "hostB_f1_blocks_504MiB.json")
    s2 = _j(root, "results", "hosts", "hostB_f1_blocks_504MiB_repeat1.json")
    f2 = _j(root, "results", "hosts", "hostB_f2_S20261220T033923Z.json")
    v = np.array(list(s1["process_values"]) + list(s2["process_values"]), float)
    res = {
        "machine": "504 MiB L3 machine (PROTOCOL Deviations 2026-12-24, 2026-12-25)",
        "B1_B_Bps": bw["B1_B_gbps"] * 1e9, "B2_B_Bps": bw["B2_B_gbps"] * 1e9,
        "F1_B_flops": float(np.median(v)) * 1e9, "F2_B_flops": f2["F2_B_flops"],
        "F1_B_set_medians_flops": [float(np.median(s1["process_values"])) * 1e9, float(np.median(s2["process_values"])) * 1e9],
        "F1_B_quartiles_flops": [float(np.percentile(v, 25)) * 1e9, float(np.percentile(v, 75)) * 1e9],
        "source": ["hostB_bw_T4_504MiB.json", "hostB_f1_blocks_504MiB.json", "hostB_f1_blocks_504MiB_repeat1.json", "hostB_f2_S20261220T033923Z.json"],
        "notes": "B1_B median of 15 runs (4 x LLC array); F1_B median of the 30 process values of two complete sets; frozen once.",
    }
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ("B1_B_Bps", "F1_B_flops")}, indent=1))


# ---------------------------------------------------------------- cells
def _parse(cell):
    m = re.match(r"^([AB])_(Qwen3-[\d.]+B)_(.+)_d0$", cell)
    return m.group(1), m.group(2), m.group(3)


def _cell_id(h, model, quant):
    return f"{h}_{model}_{quant}_d0"


def _csv_rows(root):
    rows = {}
    for name in ("CELLS_plan.csv", "CELLS.csv"):  # CELLS.csv (executed) wins
        p = os.path.join(root, "experiments", name)
        if os.path.exists(p):
            with open(p, newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("D_bytes") and r.get("P_active"):
                        h, model, quant = _parse(r["cell"])
                        rows[(model, quant)] = {"D": float(r["D_bytes"]), "W": float(r["W_read_bytes"]), "P": float(r["P_active"])}
    return rows


def _select_A_block(cell_dir):
    blocks = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(cell_dir, "*_block*.json")))]
    if not blocks:
        return None
    prim = [b for b in blocks if b["kind"] == "primary"]
    reruns = [b for b in blocks if b["kind"] == "sentinel_rerun"]
    p = prim[-1] if prim else blocks[0]
    if not p["sentinel_flag"] or not reruns:
        return p, "primary"
    ok = [b for b in reruns if b["sentinel_deviation_pct"] <= 5.0]
    if ok:
        return ok[-1], "rerun_replaces_flagged_primary"
    best = min([p] + reruns, key=lambda b: b["sentinel_deviation_pct"])
    return best, "smaller_sentinel_deviation"


def load_cells(root, frozen):
    rows = _csv_rows(root)
    cells = {}
    for h in "AB":
        st = _j(root, "results", "raw", h, "state.json")["cells"]
        for cid, v in st.items():
            _, model, quant = _parse(cid)
            c = {"cell": cid, "host": h, "model": model, "quant": quant, "status": v["status"], "y": None, "flags": [], "imprecise": False}
            if v["status"] == "complete":
                d = os.path.join(root, "results", "raw", h, cid)
                if h == "A":
                    b, why = _select_A_block(d)
                    c["block_rule"] = why
                    c["flags"] = (["sentinel_flag"] if b["sentinel_flag"] else [])
                else:
                    b = _j(root, "results", "raw", "B", cid, os.path.basename(sorted(glob.glob(os.path.join(d, "*_cell.json")))[-1]))
                    c["flags"] = list(b.get("rounds_flagged_after_repeat") or [])
                c["y"] = float(np.mean(b["values"]))
                c["n_rounds"] = len(b["values"])
                c["imprecise"] = bool(b["imprecise"])
                c["precision_h_over_mean"] = b["precision_h_over_mean"]
            cells[cid] = c
    nr = {}
    nrp = os.path.join(root, "results", "raw", "A", "not_run.json")
    if os.path.exists(nrp):
        nr = json.load(open(nrp))
    for cid in nr:
        if cid in cells and cells[cid]["status"] not in ("pending", "not_run"):
            sys.exit(f"{cid} is listed in not_run.json but has status {cells[cid]['status']} in state.json")
    # Host A files absent from state.json are pending (or not_run if listed); the guard reports pending ones.
    for model, quant in GRID:
        cid = _cell_id("A", model, quant)
        if cid not in cells and cid != CAL_CELL and not (model == "Qwen3-4B" and quant == "F16"):
            cells[cid] = {"cell": cid, "host": "A", "model": model, "quant": quant, "status": "not_run" if cid in nr else "pending", "y": None,
                          "flags": [], "imprecise": False, "reason": nr.get(cid)}
    # calibration cell: its own value, enters Q2 only
    inp = frozen["inputs"]
    cells[CAL_CELL] = {"cell": CAL_CELL, "host": "A", "model": "Qwen3-1.7B", "quant": "Q8_0", "status": "calibration", "y": inp["tok_s_cal"],
                       "flags": list((frozen.get("calibration_flags") or {}).keys()) if isinstance(frozen.get("calibration_flags"), dict) else [], "imprecise": False}
    rows[("Qwen3-1.7B", "Q8_0")] = {"D": inp["D_cal_bytes"], "W": inp["W_read_bytes"], "P": inp["P_active_cal"]}
    return cells, rows


def guard(cells):
    bad = []
    for cid, c in cells.items():
        if cid == CAL_CELL:
            continue
        ok = DONE_A if c["host"] == "A" else DONE_B
        if c["status"] not in ok:
            bad.append((cid, c["status"]))
    return bad


# ---------------------------------------------------------------- statistics
def ape(pred, y):
    return abs(pred - y) / y


def boot_ci(vals, seed=SEED):
    v = np.asarray(vals, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(v), size=(NBOOT, len(v)))
    m = v[idx].mean(axis=1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def signflip_p(d):
    d = np.asarray(d, float)
    obs = d.mean()
    s = np.array(list(itertools.product([1, -1], repeat=len(d))))
    return float(np.mean((s * d).mean(axis=1) >= obs - 1e-12))


def ratio_test(delta, clusters=None, seed=SEED):
    d = np.asarray(delta, float)
    n = len(d)
    out = {"n": n, "delta": [float(x) for x in d], "mean": float(d.mean()) if n else None}
    if n == 0:
        out["decision"] = "no_units"
        return out
    rng = np.random.default_rng(seed)
    if clusters is None:
        idx = rng.integers(0, n, size=(NBOOT, n))
        means = d[idx].mean(axis=1)
    else:
        keys = sorted(set(clusters))
        groups = [d[[i for i, c in enumerate(clusters) if c == k]] for k in keys]
        means = np.empty(NBOOT)
        for b in range(NBOOT):
            pick = rng.integers(0, len(groups), size=len(groups))
            means[b] = np.concatenate([groups[i] for i in pick]).mean()
    out["boot_ci95_two_sided"] = [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]
    out["boot_lower_5pct"] = float(np.percentile(means, 5))
    out["boot_ci90_two_sided"] = [float(np.percentile(means, 5)), float(np.percentile(means, 95))]
    out["signflip_p"] = signflip_p(d)
    if out["mean"] <= 0:
        out["decision"] = "refuted_flops_not_worse"
    elif n >= 5 and out["signflip_p"] <= 0.05 and out["boot_lower_5pct"] > 0:
        out["decision"] = "bytes_wins"
    else:
        out["decision"] = "inconclusive"
        out["why"] = "n < 5: no exact test can pass" if n < 5 else "sign-flip p or bootstrap bound not met"
    return out


# ---------------------------------------------------------------- run
def run_all(root):
    fz = _j(root, "results", "frozen_constants.json")
    hb_path = os.path.join(root, "results", "hostB_constants.json")
    if not os.path.exists(hb_path):
        sys.exit("results/hostB_constants.json missing: run `analyse.py hostB` once first.")
    hb = _j(root, "results", "hostB_constants.json")
    cells, rows = load_cells(root, fz)
    bad = guard(cells)
    if bad:
        sys.exit("GUARD (PROTOCOL 8): refusing to compute; undecided cells: " + ", ".join(f"{c}={s}" for c, s in bad))
    inp = fz["inputs"]
    eta, etaf, etaf2 = fz["eta"], fz["eta_prime"], fz["eta_prime2"]
    eta_b2 = inp["tok_s_cal"] * inp["D_cal_bytes"] / inp["B2_A_Bps"]
    const = {"A": {"B1": inp["B1_A_Bps"], "B2": inp["B2_A_Bps"], "F1": inp["F1_A_flops"], "F2": inp["F2_A_flops"]},
             "B": {"B1": hb["B1_B_Bps"], "B2": hb["B2_B_Bps"], "F1": hb["F1_B_flops"], "F2": hb["F2_B_flops"]}}
    res = {"interpretations": INTERPRETATIONS, "constants": const, "eta": {"eta": eta, "eta_prime": etaf, "eta_prime2": etaf2, "eta_B2": eta_b2}}

    def need(model, quant):
        r = rows.get((model, quant))
        if r is None:
            sys.exit(f"no D/P_active row for {model} {quant} in experiments/CELLS*.csv")
        return r

    # ---- Q1
    q1 = {}
    for h in "AB":
        ev = [c for c in cells.values() if c["host"] == h and c["status"] == "complete"]
        planned = len(ev) + sum(1 for c in cells.values() if c["host"] == h and c["status"] == "failed")
        if h == "A" and HOSTA_COUNT_NOT_RUN:
            planned += sum(1 for c in cells.values() if c["host"] == "A" and c["status"] == "not_run")
        if h == "B" and HOSTB_COUNT_SKIPPED:
            planned += sum(1 for c in cells.values() if c["host"] == "B" and c["status"] == "skipped_by_author")
        neededn = math.ceil(0.75 * planned) if planned else 0
        out = {"planned_eligible": planned, "completed": len(ev), "needed": neededn,
               "dnf": [c["cell"] for c in cells.values() if c["host"] == h and c["status"] == "DNF"],
               "failed": [c["cell"] for c in cells.values() if c["host"] == h and c["status"] == "failed"],
               "skipped": [c["cell"] for c in cells.values() if c["host"] == h and c["status"] in ("skipped_by_author", "not_run")],
               "evaluable": bool(ev) and len(ev) >= neededn, "cells": {}}
        per = []
        for c in ev:
            r = need(c["model"], c["quant"])
            k = const[h]
            pb = eta * k["B1"] / r["D"]
            pf = etaf * k["F1"] / (2 * r["P"])
            pf2 = etaf2 * k["F2"] / (2 * r["P"])
            pb2 = eta_b2 * k["B2"] / r["D"]
            e = {"y": c["y"], "pred_bytes": pb, "pred_flops_F1": pf, "ape_bytes": ape(pb, c["y"]), "ape_flops_F1": ape(pf, c["y"]), "ape_flops_F2": ape(pf2, c["y"]),
                 "ape_bytes_B2": ape(pb2, c["y"]), "logerr_bytes": abs(math.log(pb / c["y"])), "flags": c["flags"], "imprecise": c["imprecise"],
                 "precision_h_over_mean": c["precision_h_over_mean"]}
            out["cells"][c["cell"]] = e
            per.append(e)
        if per:
            m = lambda key: 100 * float(np.mean([e[key] for e in per]))
            out["mape_bytes_pct"] = m("ape_bytes")
            out["mape_flops_F1_pct"], out["mape_flops_F2_pct"], out["mape_bytes_B2_pct"] = m("ape_flops_F1"), m("ape_flops_F2"), m("ape_bytes_B2")
            out["mean_abs_log_ratio_bytes"] = float(np.mean([e["logerr_bytes"] for e in per]))
            ci = [100 * x for x in boot_ci([e["ape_bytes"] for e in per])]
            out["mape_bytes_ci95_pct"] = ci
            out["ci_degenerate_n_lt_3"] = len(per) < 3
            if out["evaluable"]:
                out["point_pass"] = out["mape_bytes_pct"] <= MAPE_LIMIT
                out["decision"] = "pass" if out["point_pass"] else "fail_MAPE_above_20"
                if out["point_pass"] and ci[1] > MAPE_LIMIT:
                    out["template_note"] = "T-imprecise: CI crosses 20%"
            else:
                out["decision"] = "not_evaluable"
        else:
            out["decision"] = "not_evaluable"
        if h == "A":
            out["session_sensitivity_mape_bytes_pct"] = {k: 100 * float(np.mean([ape(e["pred_bytes"] * v["eta"] / eta, e["y"]) for e in per]))
                                                          for k, v in fz["session_sensitivity"].items()} if per else {}
        else:
            q = hb["F1_B_quartiles_flops"] + hb["F1_B_set_medians_flops"]
            names = ["F1_q25", "F1_q75", "F1_set1_median", "F1_set2_median"]
            out["flops_F1_mape_pct_by_F1_variant"] = {n: 100 * float(np.mean([ape(etaf * f / (2 * need(cells[k]["model"], cells[k]["quant"])["P"]), e["y"])
                                                                          for k, e in out["cells"].items()])) for n, f in zip(names, q)} if per else {}
        q1[h] = out
    res["Q1"] = q1

    # ---- Q2
    units = []
    for h in "AB":
        for model in ("Qwen3-0.6B", "Qwen3-1.7B", "Qwen3-4B"):
            for a, b, tag in PAIRS:
                ca, cb = cells.get(_cell_id(h, model, a)), cells.get(_cell_id(h, model, b))
                if not ca or not cb or ca["y"] is None or cb["y"] is None:
                    continue
                if ca["status"] not in ("complete", "calibration") or cb["status"] not in ("complete", "calibration"):
                    continue
                ra, rb = need(model, a), need(model, b)
                R, RB = ca["y"] / cb["y"], rb["D"] / ra["D"]
                eB, eF = abs(math.log(R / RB)), abs(math.log(R))
                units.append({"host": h, "model": model, "pair": tag, "R": R, "R_B": RB, "e_B": eB, "e_F": eF, "delta": eF - eB})
    d = [u["delta"] for u in units]
    q2 = {"units": units, "primary": ratio_test(d)}
    q2["cluster_bootstrap"] = ratio_test(d, clusters=[(u["host"], u["model"]) for u in units]) if units else None
    kept = [u["delta"] for u in units if u["R_B"] >= 1.5]
    q2["without_R_B_lt_1_5"] = ratio_test(kept) if kept else None
    res["Q2"] = q2

    # ---- Q3 (dropped: descriptive only) and V7, rho
    both_max = 0
    for model, quant in GRID:
        if model == "Qwen3-4B" and quant == "F16":
            continue
        r = rows.get((model, quant))
        a_ok = True if r is None else r["W"] >= MULT_A * LLC_A
        b_ok = True if r is None else r["W"] >= MULT_B * LLC_B
        both_max += int(a_ok and b_ok)
    ka, kb = const["A"], const["B"]
    rho, rho2 = (ka["F1"] / kb["F1"]) / (ka["B1"] / kb["B1"]), (ka["F2"] / kb["F2"]) / (ka["B1"] / kb["B1"])
    r1, r2 = ka["B1"] / kb["B1"], ka["B2"] / kb["B2"]
    files = []
    for model, quant in GRID:
        ca, cb = cells.get(_cell_id("A", model, quant)), cells.get(_cell_id("B", model, quant))
        if ca and cb and ca["y"] is not None and cb["y"] is not None and cb["status"] == "complete":
            files.append({"file": f"{model}-{quant}", "R": cb["y"] / ca["y"], "R_B": kb["B1"] / ka["B1"], "R_F": kb["F1"] / ka["F1"]})
    res["Q3"] = {"dropped": both_max < 5, "files_eligible_on_both_hosts_upper_bound": both_max,
                 "reason": "fewer than 5 files eligible on both hosts (PROTOCOL 4.5 second drop condition)" if both_max < 5 else "not dropped: a decision rule is NOT implemented here",
                 "descriptive_files": files, "rho": rho, "rho2": rho2,
                 "rho_rule_would_keep": abs(math.log(rho)) >= math.log(1.5), "rho2_rule_would_keep": abs(math.log(rho2)) >= math.log(1.5),
                 "V7": {"B1_ratio_A_over_B": r1, "B2_ratio_A_over_B": r2, "relative_difference": abs(r1 / r2 - 1), "pass": abs(r1 / r2 - 1) <= 0.15}}
    if both_max >= 5:
        sys.exit("Q3 drop condition no longer holds; a Q3 decision rule must be implemented and approved first.")

    # ---- Q4 exploratory: per-format efficiency eta_q = y * D / B1 on the grid cells (no tests)
    eq = {}
    for h in "AB":
        for c in cells.values():
            if c["host"] == h and c["y"] is not None and c["status"] in ("complete", "calibration"):
                eq.setdefault(h, {})[c["cell"]] = c["y"] * need(c["model"], c["quant"])["D"] / const[h]["B1"]
    res["Q4_exploratory"] = {"eta_q": eq, "note": "the thread sweep, depth-1024 and cache-regime runs listed in the protocol were not run, so only the per-format efficiency was computed"}

    # ---- claim summary (no template text chosen here)
    res["summary"] = {"Q1_A": q1["A"]["decision"], "Q1_B": q1["B"]["decision"], "Q2": q2["primary"]["decision"], "Q2_n": q2["primary"]["n"],
                      "Q3": "dropped_descriptive", "confirmation_set": "not run (left unrun by author decision, 2026-12-27)"}
    outdir = os.path.join(root, "analysis", "tables")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "analysis_results.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    cp = os.path.join(root, "analysis", "tables", "confirmation_results.json")
    res["confirmation"] = json.load(open(cp)) if os.path.exists(cp) else None
    write_numbers(root, res, cells)
    print(json.dumps(res["summary"], indent=1))


def _pc(x):
    return "n/a" if x is None else f"{x:.1f}\\,\\%"


def write_numbers(root, res, cells):
    L = ["% GENERATED by analysis/analyse.py. Do not edit by hand."]
    def mac(name, val):
        L.append(f"\\newcommand{{\\{name}}}{{{val}}}")
    for h, H in (("A", "A"), ("B", "B")):
        q = res["Q1"][h]
        k = res["constants"][h]
        mac(f"Bone{H}", f"{k['B1']/1e9:.2f}\\,GB/s"); mac(f"Btwo{H}", f"{k['B2']/1e9:.2f}\\,GB/s")
        mac(f"Fone{H}", f"{k['F1']/1e9:.1f}\\,GFLOP/s"); mac(f"Ftwo{H}", f"{k['F2']/1e9:.1f}\\,GFLOP/s")
        mac(f"Mape{H}", _pc(q.get("mape_bytes_pct")))
        mac(f"MapeFlopsOne{H}", _pc(q.get("mape_flops_F1_pct"))); mac(f"MapeFlopsTwo{H}", _pc(q.get("mape_flops_F2_pct")))
        ci = q.get("mape_bytes_ci95_pct")
        mac(f"MapeCi{H}", "n/a" if not ci else f"[{ci[0]:.1f}, {ci[1]:.1f}]\\,\\%")
        mac(f"MapeBtwo{H}", _pc(q.get("mape_bytes_B2_pct")))
        ss = q.get("session_sensitivity_mape_bytes_pct")
        mac(f"MapeSessionRange{H}", "n/a" if not ss else f"{min(ss.values()):.1f} to {max(ss.values()):.1f}\\,\\%")
        mac(f"Planned{H}", q["planned_eligible"]); mac(f"Completed{H}", q["completed"]); mac(f"Dnf{H}", len(q["dnf"]))
        mac(f"Failed{H}", len(q["failed"])); mac(f"Skipped{H}", len(q["skipped"]))
    e = res["eta"]
    mac("EtaBytes", f"{e['eta']:.4f}"); mac("EtaFlopsOne", f"{e['eta_prime']:.4f}"); mac("EtaFlopsTwo", f"{e['eta_prime2']:.4f}")
    q2 = res["Q2"]["primary"]
    mac("QtwoN", q2["n"]); mac("QtwoDelta", "n/a" if q2["mean"] is None else f"{q2['mean']:.3f}")
    mac("QtwoP", "n/a" if "signflip_p" not in q2 else f"{q2['signflip_p']:.4f}")
    mac("QtwoLower", "n/a" if "boot_lower_5pct" not in q2 else f"{q2['boot_lower_5pct']:.3f}")
    mac("QtwoDecision", q2["decision"].replace("_", " "))
    q3 = res["Q3"]
    mac("Rho", f"{q3['rho']:.3f}"); mac("RhoTwo", f"{q3['rho2']:.3f}")
    mac("QthreeDropped", "yes" if q3["dropped"] else "no")
    mac("VsevenPass", "yes" if q3["V7"]["pass"] else "no")
    mac("LlamaCommit", "3259ab6e5dd86fad1931962d784702cb53c7877b")
    for k, (v, src) in DESIGN.items():
        L.append(f"% PROTOCOL {src}")
        mac(k, v)
    gp = os.path.join(root, ".lab", "gates.json")
    if os.path.exists(gp):
        g = json.load(open(gp))
        for gate, name in (("G0", "GzeroCommit"), ("G1", "GoneCommit")):
            if g.get(gate, {}).get("commit"):
                mac(name, g[gate]["commit"])
    for k, v in text_macros(res, cells).items():
        mac(k, v)
    with open(os.path.join(root, "paper", "numbers.tex"), "w") as f:
        f.write("\n".join(L) + "\n")


# ---------------------------------------------------------------- confirmation set (Appendix H); runs only after G2
def confirm(root):
    """Score the held-out confirmation cells (Appendix H). Not part of `all`. Refuses unless .lab/gates.json shows G2 approved.

    Inputs (written by the confirmation runner, same formats as the grid): results/raw/heldout/<A|B>/state.json {"cells": {id: {"status"}}},
    cell files under results/raw/heldout/<host>/<id>/ (Host A block files, Host B *_cell.json), and heldout/CELLS.csv with columns
    cell,D_bytes,P_active (same definition as experiments/CELLS.csv). eta, eta' and the host constants are the frozen ones; nothing is refit.
    Decision per host: point MAPE of the bytes predictor <= 20.0% over completed eligible cells, 5.7 completeness rule, and a host with
    fewer than 2 completed eligible cells is "confirmation not evaluable".
    """
    g = _j(root, ".lab", "gates.json")
    if g.get("G2", {}).get("status") != "approved":
        sys.exit("G2 is not approved in .lab/gates.json: the confirmation set stays closed.")
    fz = _j(root, "results", "frozen_constants.json")
    hb = _j(root, "results", "hostB_constants.json")
    eta = fz["eta"]
    b1 = {"A": fz["inputs"]["B1_A_Bps"], "B": hb["B1_B_Bps"]}
    dp = {}
    with open(os.path.join(root, "heldout", "CELLS.csv"), newline="") as f:
        for r in csv.DictReader(f):
            if r.get("D_bytes"):
                dp[r["cell"]] = float(r["D_bytes"])
    out = {}
    for h in "AB":
        st = _j(root, "results", "raw", "heldout", h, "state.json")["cells"]
        bad = [(c, v["status"]) for c, v in st.items() if v["status"] not in DONE_CONFIRM]
        if bad:
            sys.exit("GUARD: undecided confirmation cells: " + ", ".join(f"{c}={s}" for c, s in bad))
        apes, cells = [], {}
        for cid, v in st.items():
            if v["status"] != "complete":
                continue
            d = os.path.join(root, "results", "raw", "heldout", h, cid)
            if h == "A":
                b, _ = _select_A_block(d)
            else:
                b = _j(root, "results", "raw", "heldout", h, cid, os.path.basename(sorted(glob.glob(os.path.join(d, "*_cell.json")))[-1]))
            if cid not in dp:
                sys.exit(f"no D_bytes row for {cid} in heldout/CELLS.csv")
            y = float(np.mean(b["values"]))
            a = ape(eta * b1[h] / dp[cid], y)
            apes.append(a)
            cells[cid] = {"y": y, "pred_bytes": eta * b1[h] / dp[cid], "ape_bytes": a, "imprecise": bool(b["imprecise"])}
        failed = sum(1 for v in st.values() if v["status"] == "failed")
        not_run = sum(1 for v in st.values() if v["status"] == "not_run")
        planned = len(apes) + failed + not_run
        need = math.ceil(0.75 * planned) if planned else 0
        r = {"planned": planned, "completed": len(apes), "needed": need, "cells": cells,
             "dnf": sorted(c for c, v in st.items() if v["status"] == "DNF"), "failed": sorted(c for c, v in st.items() if v["status"] == "failed"),
             "not_run": sorted(c for c, v in st.items() if v["status"] == "not_run"),
             "not_planned": sorted(c for c, v in st.items() if v["status"] in ("ineligible_rule1", "skipped_resource_rule"))}
        if len(apes) < 2 or len(apes) < need:
            r["decision"] = "confirmation_not_evaluable"
        else:
            r["mape_bytes_pct"] = 100 * float(np.mean(apes))
            r["decision"] = "pass" if r["mape_bytes_pct"] <= MAPE_LIMIT else "fail_MAPE_above_20"
        out[h] = r
    outdir = os.path.join(root, "analysis", "tables")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "confirmation_results.json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps({h: out[h]["decision"] for h in out}, indent=1))


# ---------------------------------------------------------------- paper text macros (PROTOCOL 9 claim templates)
PC = "\\,\\%"
Q3_NO_CLAUSE = ("Fewer than five files were eligible on both hosts, so the cross-machine comparison could not reach significance "
                "and no claim is made about it.")  # PROTOCOL Deviations 2026-11-10, replacing the T-pos-noQ3 reason clause


def _tex(x):
    return str(x).replace("_", "\\_")


def _q1_sentence(h, q):
    if q["decision"] == "not_evaluable":
        return (f"Host {h}: not evaluable ({q['completed']} of {q['planned_eligible']} planned eligible cells completed, "
                f"{q['needed']} needed); no Q1 claim is made for this host.")
    ci = q["mape_bytes_ci95_pct"]
    cis = (f"95\\% bootstrap interval over cells {ci[0]:.1f} to {ci[1]:.1f}{PC}" if not q["ci_degenerate_n_lt_3"]
           else f"no interval is reported with {q['completed']} cells")
    verdict = "passes" if q["decision"] == "pass" else "exceeds"
    return (f"Host {h}: MAPE {q['mape_bytes_pct']:.1f}{PC} over {q['completed']} cells ({cis}); the point estimate {verdict} "
            f"the {MAPE_LIMIT:g}{PC} threshold.")


def _q2_sentence(q2):
    p = q2["primary"]
    if p["n"] == 0:
        return "No eligible completed quantisation pairs: Q2 was not tested."
    verdict = {"bytes_wins": "bytes win", "refuted_flops_not_worse": "FLOPs not worse (refuted)", "inconclusive": "inconclusive"}[p["decision"]]
    ci = p["boot_ci95_two_sided"]
    spread = (f"range of the {p['n']} unit differences {ci[0]:.3f} to {ci[1]:.3f}" if p["n"] <= 3
              else f"95\\% bootstrap interval {ci[0]:.3f} to {ci[1]:.3f}")
    s = (f"Across {p['n']} quantisation pairs the mean difference of log-ratio errors was {p['mean']:.3f} "
         f"({spread}; exact one-sided sign-flip p = {p['signflip_p']:.4f}; one-sided bootstrap lower bound {p['boot_lower_5pct']:.3f}): {verdict}.")
    if p["n"] < 5:
        s += " With fewer than five pairs no exact one-sided 5\\,\\% test can pass."
    return s


def claim_sentence(res):
    # Wording of the negative branch changed on 2026-12-27, after the results were seen (G3 red-team R1): the pre-registered numbers and the
    # T-neg-MAPE opening are unchanged; the closing "law is refuted" clause of T-neg-ratio is replaced by what the rule actually shows.
    q1, q2 = res["Q1"], res["Q2"]["primary"]
    out = []
    fails = [h for h in "AB" if q1[h]["decision"] == "fail_MAPE_above_20"]
    for h in fails:
        out.append(f"A single frozen efficiency constant did not transfer: MAPE on host {h} was {q1[h]['mape_bytes_pct']:.1f}{PC} (threshold {MAPE_LIMIT:g}{PC}), "
                   f"a point estimate over {q1[h]['completed']} scored cells.")
    for h in "AB":
        if q1[h]["decision"] == "not_evaluable" and (fails or q2["decision"] == "refuted_flops_not_worse"):
            out.append(f"Host {h} could not be judged ({q1[h]['completed']} of {q1[h]['planned_eligible']} planned cells completed, {q1[h]['needed']} needed).")
    if q2["decision"] == "refuted_flops_not_worse":
        ci = q2["boot_ci95_two_sided"]
        spread = f"range of the {q2['n']} unit differences {ci[0]:.3f} to {ci[1]:.3f}" if q2["n"] <= 3 else f"95\\% CI {ci[0]:.3f} to {ci[1]:.3f}"
        out.append(f"On the quantisation-ratio test the FLOPs predictor was not worse than the bytes predictor by the pre-registered rule (mean difference {q2['mean']:.3f}, "
                   f"{spread}); with {q2['n']} pairs this is weak evidence and does not show that the bytes-per-token idea is false.")
    if out:
        out.append("The pre-registered positive claim therefore fails on these data.")
        return " ".join(out)
    if all(q1[h]["decision"] == "pass" for h in "AB") and q2["decision"] == "bytes_wins":
        pos = (f"On two CPU hosts, a bandwidth predictor with one constant frozen on one laptop cell predicted CPU-only llama.cpp decode speed within "
               f"{q1['A']['mape_bytes_pct']:.1f}{PC} and {q1['B']['mape_bytes_pct']:.1f}{PC} MAPE (threshold {MAPE_LIMIT:g}{PC}) and explained "
               f"quantisation speed ratios better than an equally constrained FLOPs predictor. {Q3_NO_CLAUSE}")
        for h in "AB":
            if q1[h].get("template_note"):
                pos += (f" On host {h} the MAPE was within the pre-registered threshold on the point estimate; the interval includes values above it.")
        return pos
    parts = []
    for h in "AB":
        if q1[h]["decision"] == "not_evaluable":
            parts.append(f"Q1 was not evaluable on host {h} ({q1[h]['completed']} of {q1[h]['planned_eligible']} planned cells completed, {q1[h]['needed']} needed).")
    if q2["decision"] == "inconclusive":
        parts.append("The test of the quantisation-ratio comparison was inconclusive (point estimate favours bytes, but the interval includes zero or the exact sign-flip p exceeds 0.05)"
                     + (f"; with {q2['n']} pairs no exact one-sided 5\\,\\% test can pass." if q2["n"] < 5 else "."))
    parts.append("The data do not decide the joint claim, and no positive claim is made. " + Q3_NO_CLAUSE)
    return " ".join(parts)


def text_macros(res, cells):
    q1, q2 = res["Q1"], res["Q2"]
    m = {"ClaimSentence": claim_sentence(res), "QOneOutcomeA": _q1_sentence("A", q1["A"]), "QOneOutcomeB": _q1_sentence("B", q1["B"]),
         "QTwoOutcome": _q2_sentence(q2), "PairCount": str(q2["primary"]["n"]),
         "QThreeStatus": Q3_NO_CLAUSE if res["Q3"]["dropped"] else "Q3 kept: see analysis_results.json"}
    for h in "AB":
        q = q1[h]
        m[f"CellCounts{h}"] = (f"planned {q['planned_eligible']}, completed {q['completed']}, failed {len(q['failed'])}, "
                               f"DNF {len(q['dnf'])}, not run or skipped {len(q['skipped'])}")
    eq = res["Q4_exploratory"]["eta_q"]
    bits = []
    for h in "AB":
        d = eq.get(h, {})
        for model in ("Qwen3-0.6B", "Qwen3-1.7B", "Qwen3-4B"):
            a, b = d.get(f"{h}_{model}_Q4_K_M_d0"), d.get(f"{h}_{model}_Q8_0_d0")
            if a and b:
                bits.append(f"host {h} {model}: efficiency of Q4\\_K\\_M was {a/b:.2f} times that of Q8\\_0")
    m["QFourSummary"] = ("Exploratory, no test and no effect on Q1 to Q3: " + ("; ".join(bits) + "." if bits else "no Q4\\_K\\_M and Q8\\_0 pair was available on one host.")
                         + " The protocol also listed thread-scaling, depth-1024 and cache-regime runs; none was made, so this paper reports no result for them.")
    cf = res.get("confirmation")
    m["HeldoutOutcome"] = "" if not cf else " ".join(
        f"Confirmation host {h}: " + (f"MAPE {cf[h]['mape_bytes_pct']:.1f}{PC}" if "mape_bytes_pct" in cf[h] else "not evaluable") + "." for h in "AB")
    ct = ["Cell & Host & Status & Precision \\\\"]
    rows = []
    for c in sorted(cells.values(), key=lambda c: (c["host"], c["model"], c["quant"])):
        prec = "" if c.get("precision_h_over_mean") is None else f"{100*c['precision_h_over_mean']:.1f}{PC}" + (" (imprecise)" if c["imprecise"] else "")
        rows.append(f"{_tex(c['model'])} {_tex(c['quant'])} & {c['host']} & {_tex(c['status'].replace('_', ' '))} & {prec} \\\\")
    m["CellsBody"] = " ".join(rows)
    k = res["constants"]; e = res["eta"]; q3 = res["Q3"]
    hc = [f"B1 (GB/s) & {k['A']['B1']/1e9:.2f} & {k['B']['B1']/1e9:.2f} \\\\", f"B2 (GB/s) & {k['A']['B2']/1e9:.2f} & {k['B']['B2']/1e9:.2f} \\\\",
          f"F1 (GFLOP/s) & {k['A']['F1']/1e9:.1f} & {k['B']['F1']/1e9:.1f} \\\\", f"F2 (GFLOP/s) & {k['A']['F2']/1e9:.1f} & {k['B']['F2']/1e9:.1f} \\\\",
          f"$\\eta$ (frozen on Host A) & \\multicolumn{{2}}{{c}}{{{e['eta']:.4f}}} \\\\", f"$\\rho$, $\\rho_2$ & \\multicolumn{{2}}{{c}}{{{q3['rho']:.3f}, {q3['rho2']:.3f}}} \\\\",
          f"cross-machine test & \\multicolumn{{2}}{{c}}{{{'dropped' if q3['dropped'] else 'kept'}}} \\\\"]
    m["HostConstBody"] = " ".join(hc)
    return m
