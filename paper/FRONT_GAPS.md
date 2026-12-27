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

## Reference working notes (moved out of refs.bib 2026-12-26 so printed entries are clean citations)
- gholami2024memorywall: IEEE Micro (extended version on arXiv)
- shen2023cpu: NeurIPS 2023 (as stated on paper footer; arXiv v2); full text read via alphaXiv 2026-12-26
- zhang2025cpugpu: arXiv (cs); full text read via alphaXiv 2026-12-26
- qiu2026gguf: arXiv (cs.AI); stated as submitted to IEEE
- chen2026membound: arXiv (cs.AR)
- poperszky2026pipeline: arXiv
- zhang2026budgeting: arXiv (cs.AR); draft for workshop submission
- nguyen2025sbc: arXiv; full text read via alphaXiv 2026-12-26
- prieto2025edge: arXiv
- taherin2026hydra: arXiv; full text read via alphaXiv 2026-12-26
- zuo2026fairyfuse: arXiv; full text read via alphaXiv 2026-12-26
- wang2025bitnetcpp: arXiv; full text read via alphaXiv 2026-12-26
- yuan2024roofline: arXiv
- chordiya2026spec: arXiv (cs.AI)
- khatib2026edge: arXiv (cs.DC)
- frantar2023gptq: ICLR 2023 (venue per reference lists of opened pages 2609.04238 and 2607.17283)
- lin2024awq: MLSys 2024 (venue per reference list of opened page 2607.17283)
- na2024cpu: Venue, pages and DOI as given in the reference list of Prieto and Abad (arXiv:2511.22334v2, ref. 11), read 2026-12-26; not confirmed on IEEE Xplore (not reachable). Content read from the NSF PAR author manuscript https://par.nsf.gov/servlets/purl/10576248 (summary read only)
- davies2025liminal: full text read via alphaXiv. arXiv v2, 13 Nov 2025, preliminary work under review
- malakhov2025cpuonly: opened: abstract
- anon2026armgemv: opened: full. Not peer reviewed; date not stated on page
- mccalpin1991stream: Continually updated technical report. Opened 2026-12-26: title, author, institution and the "1991-2007" form are as given on the page https://www.cs.virginia.edu/stream/ref.html. Benchmark version used: stream.c v5.10 (SHA-256 in PROTOCOL.md 3.2)
- mccalpin1995stream: Opened 2026-12-26: reference as given by the STREAM page (ref.html) for papers citing STREAM in general. The paper itself was not opened
- ggml2026llamacpp: Tag b12129, commit 3259ab6e5dd86fad1931962d784702cb53c7877b, MIT licence, copyright holder as read in LICENSE (PROTOCOL.md 8). Opened 2026-12-26: LICENSE file at this commit (raw.githubusercontent.com): MIT License, 'Copyright (c) 2023-2026 The ggml authors'. The tag-to-commit mapping was not re-checked (GitHub API refused in this session)
- yang2025qwen3: Opened 2026-12-26 (full text via alphaXiv): title, 'Qwen Team' as the author line on the paper, arXiv:2505.09388v1 [cs.CL] 14 May 2025, dense sizes 0.6B/1.7B/4B/8B/14B/32B, 'publicly accessible under Apache 2.0'. The individual author list on the arXiv listing was not checked

## Update 2026-12-26 (fourth pass: hosts allowed by Clement)
- Na et al. venue, pages and DOI confirmed on Crossref: IISWC 2024, pp. 169-180, doi 10.1109/IISWC63097.2024.00024, published 15 Sep 2024, six authors as in refs.bib. Closed. Content claims still rest on the NSF PAR author manuscript (par.nsf.gov now allowed; not re-read in this pass).
- Malakhov (CEUR Vol-4164 paper11): full text read (14 pages). Reports tokens/s, latency and memory for seven 4-bit GGUF models on three Intel CPUs; mentions memory bandwidth qualitatively; no predictor. The related-work claim holds; the "abstract only" caveat was removed from the paper.
- Still open: Qwen3 individual author list (arxiv.org not allowed; alphaXiv shows "Qwen Team").
## Authorship statement (2026-12-26)
The author asked that the paper present him as sole author and owner and Claude only as a tool he directed. The AI disclosure is replaced by a short acknowledgment of tool use (list of uses kept). No file names Claude or Anthropic as author, owner or contributor (CITATION.cff, LICENSE, README, paper title block checked). Dated protocol log entries and git history are unchanged. New commits in this repository carry no Co-Authored-By line.

## Update 2026-12-27 (response to the G3 red-team, audit/G3_redteam.md on draft PR 38)
- R1: generated claim sentence and conclusion reworded after the results were seen (template change in `analysis/stages.py`): the 23.0% and the pre-registered labels are unchanged; "the law is refuted" replaced by "the pre-registered positive claim fails; weak evidence". Disclosed in the paper's deviations.
- R2, R4: Table "Q1 and the rivals" added (bytes B1, B2 variant, calibration-session spread, FLOPs F1 and F2, both hosts) and a paragraph on how Q1 and Q2 differ. New generated macros `\MapeBtwo*` and `\MapeSessionRange*`. No scored number changed (frozen constants checked by sha256 before and after).
- R3: paragraph "No open choice can help the positive claim" (in words, no new numbers); L3 caveat added to limitations.
- R5: eligibility sentence rewritten to match the code. R6: intervals over two or three values called ranges. R7: abstract states that the held-out set was not run. R9, R10, R11, R12: FLOPs-rival limitation, reproducibility wording, "one model per host", caption grammar.
- R8: spot-checked 13 hand-typed Methods numbers against sources, all match: kernel 6.18.44, L3 528,482,304 B (504 MiB), RAM 16.87 GB (16,868,483,072 B), model 167, 4 vCPUs (`results/hosts/hostB_facts_reference.json`); NumPy 2.5.4 and psutil 7.2.2 (`experiments/requirements.txt`); mask 0x555 (`experiments/cal_hostA.py`); Host A L3 8 MiB (`LlcBytesA`); DDR4-3200 dual-channel peak 51.2 GB/s (arithmetic); STREAM v5.10, 1.0 GiB margin, steal > 5%, CV limits 10/20/8% (PROTOCOL.md); V4 0.139% (`experiments/CELLS.csv`). About 25 other typed numbers were not checked one by one.
- R13 (sources): Yuan et al. (arXiv:2402.16363v6) read via alphaXiv: a survey with a roofline tool; its tables show decode as memory-bound on an A6000 GPU, so the claim "roofline analyses of transformer inference" holds (GPU example, no CPU measurements). Poperszky (arXiv:2608.23841v1) read via alphaXiv: an independent report (not peer reviewed) that states decode on CPUs is bandwidth-bound and latency follows bytes moved; no predictor tested; the text now says "independent report that has not been peer reviewed".
- Needs a PROTOCOL.md dated entry (analysis thread, author's yes): the wording change to the T-neg-ratio claim template. Not written here.

## Update 2026-12-27 (hand-typed numbers, second pass)
Checked against sources, no mismatch: Host A (6 cores / 12 threads, 5500U, DDR4-3200 dual channel 51.2 GB/s, mask 0x555, L3 8 MiB); Host B (kernel 6.18.44, model 167, 4 vCPUs, L3 504 MiB = 528,482,304 B, RAM 16.87 GB); software (clang and LLVM OpenMP 20.1.8, STREAM v5.10, NumPy 2.5.4, psutil 7.2.2); procedures (B1 20 iterations, median of 2 to 20; F1 4096 cubed, one warm-up and five timed products; F2 pp512; five rounds, three more once, maximum eight; 30 min round limit; 300 s wait; load below 0.3; steal above 5%; rule 1 factor 4 raised to 8; 1.0 GiB margin; CV limits 10, 20, 8%); validation table rows for V3 to V14 against `results/hosts/*.json` and the dated PROTOCOL entries (V5, V9, V11, V13 on both hosts; V8 and V14 on Host A; V10 on Host B; V12 on both; V3, V4, V14 on Host B not recorded). Test script run: 10 of 10 pass. The dated PROTOCOL entry for the wording change was added.
