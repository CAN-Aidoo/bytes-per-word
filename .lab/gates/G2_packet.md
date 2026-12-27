# G2 Results approved: Bytes per Word (technical note)
Date: 2026-12-27   Class: note (2 scored CPU hosts)   Author of packet: Claude, at Clement's request (research-director role not assumed)
Decision requested: **approve the scored results (G2)**, which also opens the held-out confirmation set (`heldout/`, PROTOCOL Appendix H).
This is Clement's decision alone. No gate entry is written here, `.lab/gates.json` is untouched, and nothing for the held-out set has been
downloaded, produced, hashed or opened.
Read first: this page, then `analysis/tables/analysis_results.json` (every number below), `paper/numbers.tex` (the paper's copy),
`PROTOCOL.md` §5.2, §5.7, Appendix H and `## Deviations`, `.lab/GATE_LOG.md`, `.lab/gates/G1_packet.md`.

## 1. Summary in plain words (one page)
**What the study asked.** Can one number, frozen on one laptop, predict how fast a CPU generates text on other machines and other
model sizes and compressions, using only the machine's measured memory bandwidth and the model's size in bytes? The pre-registered pass
mark was an average miss of 20% or less on each of the two machines, and a better score than a "compute speed" predictor.

**What happened.**
- **Host B (cloud machine): the bytes predictor missed by 23.0% on average (95% interval 19.0 to 27.1%), over 2 cells.** That is above 20%, so
  the claim fails there. Both cells were noisy (they hit the 8-round cap above the 2% precision target). The compute-speed predictor
  missed by 122% on the same cells.
- **Host A (laptop): not judged.** Only 4 of 6 planned cells exist (4B Q8_0 did not fit in memory; the two 1.7B files could not be
  downloaded to the laptop and were never run). Under the strict count you chose, that is below the 75% needed. For information only, the
  4 cells missed by 13.9% (interval 5.7 to 22.1%). The compute-speed predictor missed by 30.8%.
- **Compression test (Q2): the bytes predictor did not beat the compute predictor.** 3 pairs, mean difference -0.07, p = 0.75. The rule
  calls that "refuted", but 3 pairs is thin: 5 are needed for any pass.
- **Cross-machine test (Q3): dropped** before the data were seen, because fewer than 5 files are eligible on both machines.
- **Verdict under the pre-registration: the positive claim failed.** This is a negative result, reported as such. It is weak evidence
  (2 + 4 cells, noisy), not a clean refutation of the idea.

**What G2 means.** G2 is you saying "these scored results are the ones the paper reports". It also unlocks the held-out test: a one-time
run on files nobody has used (Q6_K compressions, plus one SmolLM2 model).

**Can the held-out test change the story? No.** The claim has already failed on Host B, and the protocol says a failure "in evaluation or
confirmation cells" on either host is enough. The held-out test could only add a footnote, and it can hardly do even that:
- **Cloud machine:** only 1 of its 4 held-out files (Qwen3-4B Q6_K) is large enough to count under the memory-residency rule. The protocol
  needs 2 completed cells, so the cloud machine's confirmation is "not evaluable" before anything is run.
- **Laptop:** its 4 held-out files need 1.6 GiB (0.6B), 2.6 GiB (1.7B Q6_K), 2.0 GiB (SmolLM2) and 4.1 GiB (4B, also needs 12 GB of free
  disk) of free memory, by the protocol's own rule (file + 1 GiB). With about 2 GiB free, 2 files could just about run and 2 could not.
  Under the strict count a never-run cell still counts as planned, so the laptop would also most likely end "not evaluable".

**My recommendation: approve G2 and leave the held-out set unrun**, recorded openly in `## Deviations`. The paper then says, as the
protocol already provides, that confirmation could not be judged on either machine. You keep the fully honest negative result and spend
no laptop session on a test that cannot change it. Section 6 gives the other options.

**Two things you must settle before G2 whatever you choose:** (1) the **outside reader** G0 required "by G2" is not named (Section 3);
(2) G2 then stands open until you approve it yourself with `/lab-gate` or by your own entry. G3 and G4 (red-team, citations, outside reader,
dual-use, AI wording, DOI) and everything public stay after G2.

## 2. Scored results, traced to files
All from `python3 analysis/analyse.py all` on current main (output unchanged by this PR: `git status` clean for `paper/numbers.tex` and
`analysis/tables/`). Frozen constants: `results/frozen_constants.json` (Host A), `results/hostB_constants.json` (Host B); never refit.

| Claim (PROTOCOL) | Result | Source | Reading |
|---|---|---|---|
| Q1 Host A (§5.2) | 4 completed of 6 planned, 5 needed: **not evaluable**. MAPE 13.9% (CI 5.7 to 22.1%) for information; 2 of the 4 cells imprecise | `analysis_results.json` Q1.A; `results/raw/A/state.json`, `not_run.json` | cannot pass or fail |
| Q1 Host B | 2 of 2 planned, 2 needed: **fail**, MAPE 23.0% (CI 19.0 to 27.1%); cells 4B Q4_K_M 19.0%, 4B Q8_0 27.1%, both imprecise (6.5%, 16.4% half-width) | Q1.B; `results/raw/B/` | above 20.0%, and the CI sits mostly above it |
| FLOPs predictor (secondary) | Host A 30.8%, Host B 122.0% (F1); F2 496.9% on Host B | Q1.A, Q1.B | worse than bytes on both hosts, but see Q2 |
| Q2 (§5.3) | n = 3 pairs (A 0.6B Q4:Q8, A 0.6B Q8:F16, B 4B Q4:Q8), mean Δ = -0.068, sign-flip p = 0.75, bootstrap 5% bound -0.30: **refuted by rule** (mean ≤ 0); cluster bootstrap and the R_B ≥ 1.5 filter give the same decision | Q2.primary, Q2.cluster_bootstrap | n < 5, so no pass was possible anyway |
| Q3 (§5.4, §4.5) | **dropped** (both-host eligible files at most 3, below 5); ρ = 0.320; V7: B1 and B2 host ratios differ by 78.8%, fail | Q3 | descriptive only |
| Joint positive claim (§1) | **fails** (Q1 Host B fails; Q1 Host A, Q2, Q3 cannot support it) | `analysis_results.json` summary | negative/null outcome |
| Held-out confirmation | not run | summary.confirmation_set | Section 4 and 5 |

Sensitivity worth knowing: Host A's 13.9% moves to 14.4% or 19.0% if the calibration session used for η is swapped for the two earlier
sessions (`Q1.A.session_sensitivity_mape_bytes_pct`); the three sessions disagreed by up to 16%.

## 3. Conditions attached to G0 and G1 (`.lab/GATE_LOG.md`), and whether each is met
| Gate | Condition | Status | Evidence |
|---|---|---|---|
| G0 (1) | Na et al. read in full before G1 and before any scored run; if it answers the question, re-run G0 | **Not met as worded.** Only summary reads. G1's approval moved the full read to "before G3" (G1 cond. 2), which changed the G0 timing. The paper states the limit (`paper/main.tex` Limitations, "from the author manuscript and slides") | `lit/na2024_check.md`; `paper/FRONT_GAPS.md` |
| G0 (2) | Plan of record SEC 2027 or CAL; ISPASS stretch with go/no-go 2026-11-19; no gate skipped; no preprint before G4 | Met so far. No go/no-go record found in the repo; ISPASS was not pursued. Zenodo files are only prepared in draft PR #35, nothing published; you chose to follow the gates | PR #35; `release/` |
| G0 (3) | Class standard only with 3+ scored hosts, else note; cloud Xeon labelled third host | Met: technical note, 2 hosts, Host B labelled shared and virtualised | `PROTOCOL.md:4`, §3.1 |
| G0 (4) | G1 fixes MAPE threshold, calibration cell, drop rule, two benchmarks, held-out set, licences, SHA-256 | Met at G1 (G1 packet table). Later amendments are dated entries (below) | `G1_packet.md` |
| G0 (5) | Sole author; AI-use disclosure in every version | Met in form: sole author Clement Aidoo; "Acknowledgment of Tool Use" in the paper (your 2026-12-26 choice replaces the earlier "AI disclosure" wording; G4 should confirm it is enough) | `paper/main.tex:212` |
| G0 (5) | **Outside reader named by G2** | **Not met.** No name recorded anywhere in the repo or project notes | you |
| G0 (6) | Verify SJR, CORE and ISPASS CFP, confirm funding, before choosing a venue | **Open.** SJR UNVERIFIED for all journals; ISPASS 2027 CFP not found; funding not recorded. No venue is chosen yet | `.lab/gates/venue.md` |
| G1 (1) | Statistician re-confirms `analysis/POWER.md:131` before the first scored run | Met in substance: confirmed 2026-11-09 with a note; same day as the Host A calibration sessions, hour not recorded | `POWER.md:308`; T9 |
| G1 (2) | Author reads Na et al. in full before G3; paper states the summary-read limit | Limit stated (met). Full read **pending for G3** | you |
| G1 (3) | Host A scored sessions on mains, WSL shut down, highest-performance mode | **Partly verified.** `plugged` = true in all 4 session records; power scheme recorded as "Balanced" (the "Best performance" mode is a separate Windows setting that the session files do not store); WSL state not recorded. The paper's wording rests on your statement | `results/raw/A/state.json` sessions; PROTOCOL §3.8 |
| G1 (4) | V7 decided on validation-phase constants before any model run | **Not met on timing.** V7 is computed (fails, 78.8%), but its wording decision (D5) was closed on 2026-12-25 after the grid, as "not adopted because Q3 is dropped" | `P3_decisions.md` D5; PROTOCOL 2026-12-25 entry |
| G1 (5) | Later changes only as dated entries in `## Deviations` | Met: every change below has an entry | PROTOCOL `## Deviations` |

## 4. Deviations and known gaps (all in `## Deviations` unless marked)
Set after results were seen, and therefore noise declarations, not validations (disclosed in each entry and in the paper):
- Host A bandwidth rules amended four times; V6 floor not met (B1_A about 31% of peak); V5/V9 limits relaxed (2026-11-07, 11-08).
- Host B B1 gate relaxed to CV ≤ 10% (2026-11-09); F1 to ≤ 20% and V8 to ≤ 8% (2026-12-24), after failing results; AMBER 2026-12-25.
- Host B moved between machines (the 2-vCPU 8 GB plan, then a 260 MiB L3 machine, a 504 MiB L3 machine, the 260 MiB machine again, and the
  504 MiB machine of record on 2026-12-25); the choice between the 260 and 504 MiB machines was made after both constant sets were known (disclosed).
- Host A calibration: 3 sessions disagree by up to 16%; scored one flagged (sentinels 7.8% apart); the 120 s cool-down was not applied.
- 1.7B Q4_K_M was downloaded on Host B without approval to read its tensor table (not run, deleted; disclosed).
- Q3 dropped (2026-11-10, 2026-12-25); D5 not adopted; Host A `not_run` counted as planned, Host B `skipped_by_author` not (different on
  purpose, disclosed). The asymmetry can be questioned: it is the strict reading on the laptop and the lenient one on the cloud machine.
- Four Host A session records on 2026-11-10 against a budget of 3 sessions (PROTOCOL §8); not raised as an alert. Please say whether the
  first two were one restarted session.
Gaps, not deviations:
- Q4 thread-scaling, depth-1024 and cache-regime runs were never made (paper says so).
- Imprecise cells: 2 of 4 on Host A, 2 of 2 on Host B (reported with precision).
- Open in `paper/FRONT_GAPS.md` and `METHODS_GAPS.md`: Host B V3/V4/V14 rows, eight sources read only as summaries, Qwen3 author list, DOI,
  Zenodo. The paper has not been proof-read by you.
- `analysis/analyse.py`'s summary text still says the confirmation set "waits for G2" (cosmetic).

## 5. Can the committed analysis score the held-out set unchanged?
**Checked first, as asked.** An earlier review said the held-out scoring was missing. It is not: `analyse.py confirm` (→ `stages.confirm`)
was committed in `bca6dce`. It refuses unless `.lab/gates.json` shows G2 approved, uses the frozen η and host constants, takes D from a
`heldout/CELLS.csv` made after G2, applies the 20.0% point rule, the 75% completeness rule and "fewer than 2 completed cells is not
evaluable", and writes `analysis/tables/confirmation_results.json`.
**But it had two defects, found by testing on made-up data and fixed in this PR** (`analysis/stages.py`, 11 lines):
1. A Host A cell recorded `not_run` (never attempted, e.g. a file that cannot be downloaded) made the guard abort the whole run, and it
   would not have counted as planned. It now counts as planned, as the grid does since 2026-12-26 (a skip can never help).
2. A cell skipped by the disk rule (HA4 needs 12 GB free) aborted the run too. Status `skipped_resource_rule` is now accepted and not planned.
Test: `python3 analysis/test_confirm_synthetic.py` (11 cases: pass on both hosts, MAPE fail, one cell not evaluable, G2 open refuses and
writes nothing, pending cell guard, DNF not planned, failed planned, not_run planned, resource skip, imprecise flag, and the real repo
refusing while G2 is open). All 11 pass. It builds throw-away trees in a temporary folder with invented constants and invented tok/s; it
never reads `heldout/` or real results, and it skips its repository check if G2 is ever approved. `analyse.py all` output is byte-identical
before and after the fix.
**What is still missing for a real held-out run (build only after G2, none of it is an analysis change):**
- A runner for the held-out cells. `grid_hostA.py` and `grid_hostB.py` are hard-coded to the Qwen3 grid. They need a cell list from
  Appendix H, the `llama-quantize` recipe at commit `3259ab6e…`, the seed-20261106 order, and `heldout/MODELS.csv`.
- `heldout/CELLS.csv` (D_bytes per file) via `analysis/bytes_per_token.py` (its default `GGUF_PY` is a Windows path).
- The protocol says analysis is "as committed at G2, unchanged": if you approve G2 on this PR's commit, `stages.py` is that code.
Status vocabulary for `results/raw/heldout/<A|B>/state.json`: `complete`, `DNF`, `failed`, `not_run`, `ineligible_rule1`, `skipped_resource_rule`.
Not covered by any code: the rule "if a host's hardware changed in between, its confirmation is invalid". Host B has changed machine several
times, so check L3 = 504 MiB and the reference file at the start of any Host B session.

## 6. What the held-out run needs, host by host, and who can reach 2 completed cells
Rule 1 (W_read ≥ 4 × LLC), rule 2 (available memory ≥ file + KV + 1 GiB) and the Appendix H conditions. Q6_K sizes are **estimates** from the
recorded Q8_0 sizes × (6.5625 / 8.5 bits per weight) = 0.772; the real tensor table is only readable after G2. SmolLM2 KV is my estimate
(24 layers, 32 KV heads, 2048 wide). Nothing from the held-out set was opened to get these.

| Cell | Host | Eligible? | Download / disk | Free memory needed | Time (rough) |
|---|---|---|---|---|---|
| HA1 Qwen3-1.7B Q6_K | A | rule 1 yes (≥ 32 MiB) | F16 4.07 GB then quantise to about 1.7 GB: **5.4 GiB disk at once** | **2.6 GiB** | long: 1.7B models never downloaded on this laptop |
| HA2 Qwen3-0.6B Q6_K | A | yes | F16 1.5 GB then about 0.6 GB: 2.0 GiB disk | 1.6 GiB | download + quantise ~15 min, rounds ~15 min |
| HA3 SmolLM2-1.7B q4_k_m | A | yes | 1.06 GB direct | **2.0 GiB** (right at the limit) | download ~10 min, rounds ~20 min |
| HA4 Qwen3-4B Q6_K | A | only if free disk ≥ 12 GB at session start | F16 8.05 GB + 3.3 GB: 10.6 GiB | 4.1 GiB | not possible at 5.5 GiB free |
| HB1 Qwen3-1.7B Q6_K | B | **No**: W_read about 1.41 GB < 2.11 GB threshold (4 × 504 MiB) | 4.07 GB F16 + 1.7 GB | n/a | exploratory only |
| HB2 Qwen3-4B Q6_K | B | **Yes**: about 3.30 GB ≥ 2.11 GB | 8.05 GB F16 + 3.3 GB, plenty of cloud disk | fine (16 GB) | about 1 h with downloads |
| HB3 Qwen3-0.6B Q6_K | B | No (about 0.49 GB) | small | n/a | exploratory only |
| HB4 SmolLM2-1.7B q4_k_m | B | No (about 1.06 GB) | 1.06 GB | n/a | exploratory only |

- **Host B can reach at most 1 completed eligible cell (HB2). The minimum is 2, so Host B's confirmation is "not evaluable" by
  construction.** Appendix H lists HB1 as "always", but its decision clause scores "completed eligible" cells only, and §3.5 rule 1 makes
  ineligible cells unscored, so HB1, HB3 and HB4 can run only as exploratory cache-regime cells. (Appendix H was written for an 8 GB, 260 MiB
  machine; the 2026-12-24/25 entries already say HB1 to HB4 are affected.)
- **Host A can reach 2 only if HA2 and HA3 both complete, and with the strict count it then needs all of HA1, HA2 and HA3.** Planned cells
  are HA1 to HA3 (HA4 is dropped by the disk rule). The 75% rule gives ceil(0.75 × 3) = 3, so two completions plus an unrun HA1 fail
  ("not evaluable"). A DNF would not count as planned, so HA1 recorded DNF (file present, memory short) would leave planned = 2 and
  pass the count. That is an odd incentive: attempting a cell and failing it is treated better than not attempting it. If any laptop
  run goes ahead, decide this in a dated entry **before** the session.
- On the laptop's current figures (about 2 GiB free memory, 5.5 GiB free disk): HA2 fits, HA3 is at the edge, HA1 does not fit in memory and
  its 4.07 GB F16 download is the kind that failed before. Earlier sessions had 3.4 to 4.4 GiB available with other programs closed, so a
  clean restart could change this.
- Budget: PROTOCOL §8 allows Host A at most 3 sessions of 3 h; four session records exist (Section 4), so another laptop session needs your explicit OK. Host B's limit is 12 h in total.

## 7. Clement's options at G2
**Chosen 2026-12-27 on a decision card: option A** (dated entry appended to `PROTOCOL.md` `## Deviations` in this PR). G2 itself is still to be approved by Clement.
All three keep the same scored results. Only Clement can approve G2.

**A. Approve G2; leave the held-out set unrun (recommended).** Record a dated `## Deviations` entry saying the confirmation set was not
run for resource reasons, after the primary claim failed, and mark all cells `not_run` or `ineligible_rule1`; `confirm` then reports
"not evaluable" on both hosts. *Paper:* negative result stands unchanged; one sentence says confirmation could not be evaluated on
either host (this is the protocol's own wording). *Cost:* nothing more to run. *Risk:* a reviewer may ask why; the answer (1 eligible
cell on Host B, memory and disk limits on the laptop, claim already failed) is in the record. *Why recommended:* the claim already failed,
the cloud machine cannot reach 2 cells, the laptop is unlikely to, and the protocol allows "not evaluable".

**B. Approve G2; run the held-out set as far as the machines allow.** Needs a new runner, one laptop session for HA2 and HA3
(HA1 only if memory allows), and one cloud session for HB2. Decide the `not_run` rule first. *Paper:* the same negative result plus a
footnote with the cells that ran (probably one or two on Host A, one on Host B), still "not evaluable" on Host B, and on Host A only
if all three cells complete. *Cost:* several hours of laptop time, about 7 GB of downloads on the laptop and 8 GB on the cloud machine, and a real chance of a "not evaluable"
anyway. *When it makes sense:* if you want the paper to show that the bytes predictor was tried on unseen files at all, even weakly.

**C. Do not approve yet.** Name the outside reader, finish the open paper items, run the laptop session for the missing evaluation cells
if you can get the files, then decide. *Paper:* if Host A gets its two 1.7B cells, Host A's Q1 could become evaluable (the strict count
still needs 5 of 6, so at least one of the two). *Cost:* a delay, and it would not change Host B's failure or the headline.
*Note:* the Host A 1.7B cells are a separate decision you made on 2026-12-26 ("no more laptop run needed"); this option reopens it.

Whatever you choose: G2 is not a preprint release. Zenodo and any public posting wait for G3 and G4 (G0 condition 2).
