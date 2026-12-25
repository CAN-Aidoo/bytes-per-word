# Methods section gaps (draft)

GAPS LIST (what is missing; none of these may be filled by hand)
1. paper/numbers.tex is empty. Every number below must be emitted by analysis/analyse.py as a macro:
   \MapeThreshold (20\%), \Bootstrap (10,000), seeds, llama.cpp commit, rounds per cell (5, extension to 8, calibration 10),
   n_gen (128), depth, T_A, T_B, precision target (2\%), sentinel limit (5\%), counts (planned, eligible, completed, failed, DNF, skipped) per host.
2. Host constants B1, B2, F1, F2 per host, eta, eta', eta'2, rho and the drop decision, with CVs: not stated in this draft (they are results-adjacent) ;
   Table 1 (host constants and drop decision) needs them from numbers.tex.
3. Validation table V1-V14 with per-host pass/fail and tolerances; the relaxed Host B limits as macros.
4. Host A facts: OS build, compiler/cmake versions, NumPy and psutil versions (host JSON files exist, not yet in numbers.tex).
5. Host A grid status: STATE.md says paused with 4/7 cells done (4B Q8_0 DNF; 1.7B Q4_K_M and 1.7B F16 left). If these complete, the eligibility
   and pair-count paragraphs change. STATE.md also predates the Host B grid (2026-12-25) and says it has not started.
6. Host B 504 MiB RAM figure and exact L2/L3 values in numbers.tex; the 504 MiB machine's model/stepping from hostB_facts_reference.json.
7. Preregistration commit and G1 commit hash (bb16169...) as a macro, plus the Zenodo DOI.
8. Na et al. summary-read limit statement is required by G1 condition 2 (belongs in Related Work/Limitations, not here).
9. Citations: STREAM, llama.cpp, Qwen3, Qiu et al. (arXiv:2609.14864) need \cite keys from refs.bib; not added here.
10. Q3 drop wording: the protocol replaced the T-pos-noQ3 reason clause; the paper should use that text verbatim.
11. The decision between the two Host B machines was made after both constant sets were known; it is disclosed above; the author should confirm the wording.

## Status after PR #22 alignment
- Closed from recorded facts: NumPy/psutil versions, Host B RAM and L3 bytes, Qiu and Na citation keys, Host B two-cell wording and D5 note (from PR #22's PROTOCOL entries), validation table for entries with results on file.
- Still open: macros not emitted by the PR #22 writer (MapeThreshold, Bootstrap, rounds, n_gen, thread counts, validation values, preregistration commit); Host B V3/V4/V14 rows; STREAM entry has no year or report number (not verified), Qwen3 author list abbreviated, llama.cpp entry not re-opened (network blocked for cs.virginia.edu and arxiv.org in this session); Host A 1.7B Q4_K_M / F16 session and the Q2 pair count; Zenodo DOI; Na et al. summary-read limit statement.
- Merge order: PR #22 first (it adds the PROTOCOL entries and the numbers.tex writer this section refers to).
- Design values now use PR #22 macros (MapeThreshold, BootstrapResamples, GeneratedTokens, Depth, RoundsPerCell, RoundsMax, RoundsCalibration, PrecisionTarget, SentinelLimit, CompletenessFraction, LlamaCommit). Remaining inline numbers (thread counts in prose, LLC multiple wording, 1.5 band in math, 1.0 GiB margin, 5% steal and plateau limits) have no macro yet.
