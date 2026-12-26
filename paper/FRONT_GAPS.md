# Introduction, related work, limitations: open points (draft 2026-12-26)

Checked against originals on 2026-12-26
- Qwen3 report (arXiv:2505.09388): title, "Qwen Team", v1 14 May 2025, cs.CL, Apache 2.0, dense sizes (full text via alphaXiv). Bib author changed from "An Yang and others" to "Qwen Team", the author line on the paper. Individual author list on the arXiv listing not checked (arxiv.org not allowed in this session).
- STREAM: www.cs.virginia.edu/stream/ and ref.html opened. The page asks general citations to use McCalpin 1995 (TCCA Newsletter, Dec 1995, pp. 19-25) and the 1991-2007 technical report; both are in refs.bib. The 1995 paper itself was not opened.
- llama.cpp: LICENSE at commit 3259ab6e... is MIT, "Copyright (c) 2023-2026 The ggml authors". Tag b12129 -> commit mapping not re-checked (GitHub API refused).

Claims resting on summaries, not on a full read of the original (check before submission)
- na2024cpu: read from author manuscript and slides via summariser; quote about AMX in related work is from that summary. IISWC 2024 venue, DOI and pages unconfirmed (human, IEEE Xplore).
- khatib2026edge ("file size alone does not reliably predict latency"), prieto2025edge (normalises by peak bandwidth), malakhov2025cpuonly, zhang2025cpugpu, nguyen2025sbc, taherin2026hydra, shen2023cpu, wang2025bitnetcpp, zuo2026fairyfuse: landscape.md says some of the 17 sources were seen as summary report plus abstract only; which ones is flagged in lit/sources.csv `how_found`.
- davies2025liminal: "fits a constant to GPU data" is from a summariser (lit/na2024_check.md); number not used.

Not written yet (depends on results or on open items)
- Abstract, teaser, results, conclusion, data availability DOI, AI disclosure.
- The Host A not-run wording follows the proposed text in draft PR #26; it must match the PROTOCOL.md entry once that is appended (PROTOCOL.md is owned by the analysis thread).
- Q2 pair count comes from \PairCount (analysis); the text states no number.
