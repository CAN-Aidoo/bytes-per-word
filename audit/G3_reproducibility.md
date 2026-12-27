# G3 reproducibility audit

Commit audited: `5a95ea733b4e2ebacc53649b131fb6d889f1dedb` (main, merge of PR #36), clean clone, 2026-12-27.
Scope: rerun the analysis from the committed raw results, compare with what is committed and with the paper. No refit, no new measurement, no file under `results/`, `PROTOCOL.md`, `.lab/` or `heldout/` changed.

## Environment
Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, Linux x86-64, no GGUF files, no LaTeX, no GPU.
Note: the paper and `experiments/requirements.txt` pin NumPy 2.5.4 (the version the hosts used). This audit ran NumPy 2.5.3. The analysis is deterministic and outputs were byte-identical anyway; the older AMBER about `analysis/power.py` Monte Carlo rows (2026-11-09) is a different script and was not re-run.

## Commands and results
| # | Command | Result |
|---|---|---|
| 1 | `sha256sum` of `results/frozen_constants.json`, `results/hostB_constants.json`, `paper/numbers.tex` before | recorded |
| 2 | `make analysis` (`python3 analysis/analyse.py`) | ran; summary Q1_A not_evaluable, Q1_B fail_MAPE_above_20, Q2 refuted_flops_not_worse (n=3), Q3 dropped_descriptive |
| 3 | `sha256sum -c` after the run | **all three OK**; `git status` clean, so `analysis/tables/analysis_results.json` and `paper/numbers.tex` regenerate byte-identical |
| 4 | `python3 analysis/figures.py` | wrote figures and `paper/table1.tex`; `git status` clean, so both figures (pdf, svg) and Table 1 are byte-identical to the committed ones |
| 5 | `python3 experiments/cells.py --use-recorded` | ran; it rewrites `experiments/CELLS_plan.csv` (timestamps only); I restored it with `git checkout`, nothing of mine is in the PR |
| 6 | `python3 -m unittest discover -s analysis -p "test_*.py"` | ran 0 tests (the file has no unittest classes; it is a script). Not counted as a pass. The G2 packet says 11 synthetic tests pass; I did not re-run them |
| 7 | `make paper` | **not run**: no LaTeX here. Compared instead the text of the CI-built PDF (`/mnt/project-files/paper-pdf/main-final.pdf`, 9 pages, built from `e675845`; `paper/` and `figures/` are unchanged since, `git diff e675845 HEAD -- paper figures` is empty) with `numbers.tex` |
| 8 | `make freeze-hostB`, `analyse.py freeze`, `make confirm` | deliberately **not run** (one-shot, refuse to overwrite; confirm needs a held-out set) |

## Number-by-number comparison (paper PDF text vs regenerated `numbers.tex`)
Matches (appear in the PDF text exactly as generated): Host B MAPE 23.0 %; eta 0.5259; Q2 mean difference -0.068, bootstrap interval -0.440 to 0.260, sign-flip p 0.7500, one-sided lower bound -0.302; B1/B2/F1/F2 for both hosts (15.84, 8.68, 52.1, 37.9; 45.60, 44.69, 468.3, 916.8); rho 0.320 and rho2 0.119; llama.cpp commit; the per-cell precision column (5.0, 3.3, 1.7, 1.7 % on A; 6.5 and 16.4 % on B); pair count 3; cell counts. Mismatches between the regenerated tables and the paper: **none**.

Generated but not printed in the paper (macro exists in `numbers.tex`, PDF text has no occurrence): Host A MAPE 13.9 % and its interval [5.7, 22.1] (`\MapeA`, `\MapeCiA`), Host B interval [19.0, 27.1] (`\MapeCiB`), FLOPs MAPE F1 30.8 % (A) and 122.0 % (B), F2 30.8 % and 496.9 %, `\EtaFlopsOne`, `\EtaFlopsTwo`. The Results text says the FLOPs predictors and the B2 variant "are reported beside" the Q1 outcome. See red-team finding R3.

## Counting checks
- Host A cell counts: the paper prints "planned 6, completed 4, failed 0, DNF 1, not run or skipped 2" (4 + 1 + 2 = 7 cells). That is what the code does: planned = completed + failed + not_run (`analysis/stages.py:267-269`); the DNF cell is not planned (PROTOCOL 2026-11-09 completeness entry). The numbers are right, the row reads as if it does not add up, and Section "Eligibility" says the opposite ("DNF cells ... are planned cells"). See R5.
- `cells.py --use-recorded` reports Q2 planned pairs 5 to 6 (rule 1 only); the analysis scores 3 completed pairs. These are different quantities (planned versus run), not an error, and the paper uses the second.
- Host A 4B Q8_0 DNF and the two `not_run` cells are read from `results/raw/A/state.json` and `not_run.json`; they agree with the PROTOCOL 2026-12-26 entry.

## Sensitivity checks I computed from the raw round files (not part of the pre-registered analysis; exploratory)
Host B per-round values (`results/raw/B/*/..._round*.json`, `value_toks`), predictions taken from `analysis_results.json`:
| Estimator of cell speed | 4B Q4_K_M | 4B Q8_0 | Host B MAPE |
|---|---|---|---|
| mean of 8 rounds (pre-registered) | 8.06 | 7.68 | 23.0 % |
| median of 8 rounds | 7.90 | 7.06 | 21.1 % |
| mean without round 0 | 7.99 | 7.24 | 21.3 % |
Round 0 of 4B Q8_0 is 10.76 tok/s against 6.2 to 8.8 for the rest (already AMBER 2026-12-25). Host B stays above 20 % under all three, but by 1 point, not 3. Host A MAPE by calibration session (from `analysis_results.json`): 13.9 % (scored), 14.4 %, 19.0 %. The B2 variant on Host B is 71.6 %.

## Open limits of this audit
- The PDF was not rebuilt here; only its text was compared. The CI workflow `paper-pdf` succeeded on `e675845` (latest main run).
- No GGUF files, so `bytes_per_token.py` (the per-tensor D) was not re-run. D values are read from `experiments/CELLS.csv` and `frozen_constants.json`, as `analyse.py` does.
- Raw round files were taken as given; nothing here checks that the measurements were made as logged.
