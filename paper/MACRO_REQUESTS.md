# Macros the paper text expects from analysis/analyse.py (requested 2026-12-26, paper-writer)
The paper prints a visible "[\X missing]" marker for each until numbers.tex defines it. Nothing in main.tex is a result.
Owner of the analysis code and any protocol entry is the "Prepare the analysis for the final numbers" thread; this file only lists what the text needs.

| Macro | Content (one claim-template sentence or phrase, PROTOCOL.md section 9) |
|---|---|
| \ClaimSentence | The single claim template matching the outcome (T-pos, T-pos-noQ3, T-neg-MAPE, T-neg-ratio, T-narrow, T-null, T-imprecise), with its numbers filled in. Used in abstract and conclusion. |
| \QOneOutcomeA, \QOneOutcomeB | Q1 outcome for Host A and Host B: per-host MAPE, 95% bootstrap CI, pass/fail against the threshold, or "not evaluable" with the completeness count |
| \QTwoOutcome | Q2 outcome sentence: mean difference, exact one-sided p, bootstrap lower bound, verdict (bytes wins / FLOPs not worse / inconclusive) |
| \PairCount | number of eligible completed quantisation pairs |
| \QThreeStatus | If dropped: the protocol's replacement reason clause (PROTOCOL.md deviation of 2026-11-10), verbatim. If kept: the Q3 outcome sentence |
| \QFourSummary | one paragraph, labelled exploratory |
| \HeldoutOutcome | empty until G2 |
| \CellCountsA, \CellCountsB | "planned P, eligible E, completed C, failed F, DNF D, skipped S" per host |
| table bodies | Table hostconst (B1, B2, F1, F2, eta, rho, drop decision) and Table cells (status, achieved precision) |
| figures | figures/pred_vs_measured.pdf and figures/ratio_tests.pdf (PROTOCOL.md section 9) |
