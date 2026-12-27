"""Synthetic test of `analyse.py confirm` (PROTOCOL Appendix H scoring). MADE-UP DATA ONLY.

Nothing here touches heldout/, results/ or .lab/ of the repository: every scenario builds a throw-away tree in a temporary folder with
invented constants and invented tok/s, points BPW_ROOT at it and runs the real CLI. The invented G2 "approval" exists only in that
temporary tree. The repository's own refusal (G2 open) is checked separately and read-only.

  python3 analysis/test_confirm_synthetic.py
"""
import csv
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ANALYSE = os.path.join(HERE, "analyse.py")

ETA, B1_A, B1_B = 0.5, 10e9, 40e9  # invented


def w(root, rel, obj):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f)


def build(root, g2, cells_a, cells_b, d_bytes):
    """cells_x: {cell_id: (status, tok_s or None, imprecise)}; d_bytes: {cell_id: D}."""
    w(root, ".lab/gates.json", {"G2": {"status": g2}})
    w(root, "results/frozen_constants.json", {"eta": ETA, "inputs": {"B1_A_Bps": B1_A}})
    w(root, "results/hostB_constants.json", {"B1_B_Bps": B1_B})
    os.makedirs(os.path.join(root, "heldout"), exist_ok=True)
    with open(os.path.join(root, "heldout", "CELLS.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["cell", "D_bytes", "P_active"])
        for c, d in d_bytes.items():
            wr.writerow([c, d, 1])
    for h, cells in (("A", cells_a), ("B", cells_b)):
        st = {}
        for cid, (status, y, imp) in cells.items():
            st[cid] = {"status": status}
            if status == "complete":
                vals = [y * (1 + e) for e in (-0.01, 0.0, 0.01, 0.0, 0.0)]
                if h == "A":
                    blk = {"kind": "primary", "sentinel_flag": False, "values": vals, "imprecise": imp}
                    w(root, f"results/raw/heldout/A/{cid}/S0_block00_primary.json", blk)
                else:
                    w(root, f"results/raw/heldout/B/{cid}/S0_cell.json", {"values": vals, "imprecise": imp})
        w(root, f"results/raw/heldout/{h}/state.json", {"cells": st})


def run(root):
    env = dict(os.environ, BPW_ROOT=root)
    p = subprocess.run([sys.executable, "-I", ANALYSE, "confirm"], env=env, capture_output=True, text=True)
    out = os.path.join(root, "analysis", "tables", "confirmation_results.json")
    res = json.load(open(out)) if os.path.exists(out) else None
    return p.returncode, p.stdout + p.stderr, res


def good(pred_scale):
    """tok/s that gives an APE of |1 - 1/pred_scale| against the prediction ETA * B1 / D."""
    return pred_scale


def scenario(name, g2, cells_a, cells_b, check, d_a=1e9, d_b=4e9):
    with tempfile.TemporaryDirectory() as root:
        d = {c: (d_a if c.startswith("HA") else d_b) for c in list(cells_a) + list(cells_b)}
        build(root, g2, cells_a, cells_b, d)
        rc, text, res = run(root)
    ok, why = check(rc, text, res)
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  <- {why}"))
    return ok


# prediction for Host A with D = 1e9: 0.5 * 10e9 / 1e9 = 5.0 tok/s; Host B with D = 4e9: 0.5 * 40e9 / 4e9 = 5.0 tok/s
PRED = 5.0


def main():
    results = []
    # 1. both hosts evaluable and within 20%
    results.append(scenario(
        "two cells per host within 20% -> pass on both", "approved",
        {"HA1": ("complete", PRED * 1.10, False), "HA2": ("complete", PRED * 0.95, False)},
        {"HB1": ("complete", PRED * 1.05, False), "HB2": ("complete", PRED * 1.00, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "pass" and r["B"]["decision"] == "pass", t)))
    # 2. MAPE above 20% on one host
    results.append(scenario(
        "Host B MAPE above 20% -> fail on B only", "approved",
        {"HA1": ("complete", PRED, False), "HA2": ("complete", PRED, False)},
        {"HB1": ("complete", PRED * 2.0, False), "HB2": ("complete", PRED * 2.0, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "pass" and r["B"]["decision"] == "fail_MAPE_above_20", t)))
    # 3. one completed cell is "not evaluable" whatever its error
    results.append(scenario(
        "one completed eligible cell -> confirmation not evaluable", "approved",
        {"HA1": ("complete", PRED, False), "HA2": ("complete", PRED, False)},
        {"HB1": ("ineligible_rule1", None, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["B"]["decision"] == "confirmation_not_evaluable" and "mape_bytes_pct" not in r["B"], t)))
    # 4. G2 not approved: refuses, writes nothing
    results.append(scenario(
        "G2 open -> refuses and writes nothing", "open",
        {"HA1": ("complete", PRED, False), "HA2": ("complete", PRED, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc != 0 and r is None and "G2 is not approved" in t, t)))
    # 5. undecided cell blocks the run (guard)
    results.append(scenario(
        "pending cell -> guard refuses", "approved",
        {"HA1": ("complete", PRED, False), "HA2": ("pending", None, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc != 0 and r is None and "GUARD" in t, t)))
    # 6. DNF cells are reported, not scored, and (2026-11-09 rule) do not count as planned
    results.append(scenario(
        "DNF is not planned: 2 complete + 1 DNF -> evaluable", "approved",
        {"HA1": ("DNF", None, False), "HA2": ("complete", PRED, False), "HA3": ("complete", PRED * 1.1, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "pass" and r["A"]["planned"] == 2, t)))
    # 7. failed cell counts as planned: 2 complete + 1 failed -> needs ceil(0.75*3) = 3 -> not evaluable
    results.append(scenario(
        "failed cell is planned: 2 complete + 1 failed -> not evaluable", "approved",
        {"HA1": ("failed", None, False), "HA2": ("complete", PRED, False), "HA3": ("complete", PRED, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "confirmation_not_evaluable" and r["A"]["needed"] == 3, t)))
    # 8. Host A cell never attempted (not_run) counts as planned, as in the grid (2026-12-26 entry)
    results.append(scenario(
        "Host A not_run counts as planned: 2 complete + 1 not_run -> not evaluable", "approved",
        {"HA1": ("not_run", None, False), "HA2": ("complete", PRED, False), "HA3": ("complete", PRED, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "confirmation_not_evaluable" and r["A"]["planned"] == 3, t)))
    # 9. resource-rule skip (HA4 needs 12 GB free disk) is not a planned cell
    results.append(scenario(
        "HA4 skipped by the disk rule is not planned", "approved",
        {"HA1": ("complete", PRED, False), "HA2": ("complete", PRED, False), "HA4": ("skipped_resource_rule", None, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["decision"] == "pass" and r["A"]["planned"] == 2, t)))
    # 10. imprecise cells are scored and flagged
    results.append(scenario(
        "imprecise cell is scored and flagged", "approved",
        {"HA1": ("complete", PRED, True), "HA2": ("complete", PRED, False)},
        {"HB1": ("complete", PRED, False), "HB2": ("complete", PRED, False)},
        lambda rc, t, r: (rc == 0 and r["A"]["cells"]["HA1"]["imprecise"] is True, t)))
    # 11. the repository itself: while G2 is open the real command must refuse. Read-only; skipped once G2 is approved, so this test
    #     can never make the real command open the held-out folder.
    g2 = json.load(open(os.path.join(REPO, ".lab", "gates.json"))).get("G2", {}).get("status")
    if g2 == "approved":
        print("SKIP repository check: G2 is approved, the real command is not run from a test")
    else:
        env = {k: v for k, v in os.environ.items() if k != "BPW_ROOT"}
        p = subprocess.run([sys.executable, "-I", ANALYSE, "confirm"], env=env, capture_output=True, text=True, cwd=REPO)
        ok = p.returncode != 0 and "G2 is not approved" in (p.stdout + p.stderr)
        print(("PASS " if ok else "FAIL ") + f"repository: G2 is '{g2}', real `confirm` refuses (exit code {p.returncode})")
        results.append(ok)
    print(f"{sum(results)}/{len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
