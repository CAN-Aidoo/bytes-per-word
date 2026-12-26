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

## Update 2026-12-26 (second pass)
- Khatib et al. (arXiv:2609.08307v1, cs.DC, 8 Sep 2026): full text read. Quote: "parameter count and downloaded weight-file size alone do not reliably predict observed accuracy or latency". Ollama/GGUF; Jetson Orin and a Xeon server (CPU-only and T4 GPU). Text adjusted to say this.
- Prieto and Abad (arXiv:2511.22334v2): full text read. "we normalize each model's throughput by the peak theoretical memory bandwidth"; conclusion "memory bandwidth emerges as the dominant factor". Their reference 11 gives Na et al. as IISWC 2024, pp. 169-180, doi 10.1109/IISWC63097.2024.00024: copied into refs.bib as second-hand, not confirmed on IEEE Xplore (not reachable).
- Not reached from this session: ieeexplore.ieee.org (Na et al. original), arxiv.org (author list of Qwen3 listing).
- Not rechecked this pass: shen2023cpu, wang2025bitnetcpp, zuo2026fairyfuse, nguyen2025sbc, taherin2026hydra, malakhov2025cpuonly, zhang2025cpugpu, davies2025liminal (summary reads).
- LICENSE still has the template line "Copyright (c) <year> <author>, CANLABS" and CITATION.cff still has template fields (title, authors, date, repo). Owned by release-manager; Clement to confirm name and year.
- Data licence (CC BY 4.0 in the template), Zenodo DOI: not set; Zenodo publication needs Clement's yes.

## Update 2026-12-26 (third pass: sources, full text via alphaXiv)
- Read in full and checked against the Related Work text: Shen et al. (2311.00502), Wang et al. Bitnet.cpp (2502.11880), Zuo et al. FairyFuse (2604.20913), Davies et al. LIMINAL (2507.14397v2), Nguyen and Nguyen (2511.07425), Taherin et al. Hydra (2608.25053), Zhang and Huang (2505.06461).
- Corrected: "report speed-ups, not predictions" was too strong for Bitnet.cpp and FairyFuse, which discuss bandwidth saturation or a roofline for their own kernels; the text now says none tests a bandwidth predictor out of sample across files and machines. "Note bandwidth as important" did not hold for Nguyen and Nguyen (SBC speeds, power; no bandwidth analysis), so the sentence is split by study. Hydra (Jetson, GPU offload) and Zhang and Huang (iPhone, CPU vs GPU) are not CPU-only; the text says so.
- LIMINAL: claims confirmed (8xH100, vLLM, BF16, MAPE 7.6%, per-layer exposed latency fitted by least squares; GPU only).
- Still not read: malakhov2025cpuonly (ceur-ws.org not reachable; abstract only). The text says so.
- Still not confirmed: Na et al. venue, pages, DOI (IEEE Xplore); Qwen3 individual author list (arxiv.org).
- LICENSE and CITATION.cff filled in from the paper (Clement Aidoo, 2026, paper title, 2026-12-26, repo URL) for Clement to check. Data licence and DOI stay open; no Zenodo publication.

- Data licence: CC BY 4.0 for paper text, figures and data, MIT for code (Clement's choice via the coordinator, 2026-12-26 16:18 UTC). Recorded in the Data and Code Availability section; README already said the same. The Zenodo DOI and the AI disclosure are still open.

## Authorship statement (2026-12-26)
The author asked that the paper present him as sole author and owner and Claude only as a tool he directed. The AI disclosure is replaced by a short acknowledgment of tool use (list of uses kept). No file names Claude or Anthropic as author, owner or contributor (CITATION.cff, LICENSE, README, paper title block checked). Dated protocol log entries and git history are unchanged. New commits in this repository carry no Co-Authored-By line.
