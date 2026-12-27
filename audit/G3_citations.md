# G3 citation check (status of `paper/FRONT_GAPS.md`)

State at main `5a95ea733b4e2ebacc53649b131fb6d889f1dedb`. `paper/refs.bib` has 25 entries; every `\cite` key in `main.tex` is in the bib and every entry is cited (script check).

## Closed since the first FRONT_GAPS pass (per that file)
Khatib, Prieto and Abad, Shen, Wang, Zuo, Davies, Nguyen, Taherin, Zhang and Huang, Malakhov: full text read. Na et al. venue, pages and DOI: confirmed on Crossref (IISWC 2024, 169-180, 10.1109/IISWC63097.2024.00024). LICENSE and CITATION.cff filled; data licence CC BY 4.0.

## Done in this audit
**Na et al. (na2024cpu), content.** I downloaded the NSF PAR author manuscript (`par.nsf.gov/servlets/purl/10576248`, 12 pages, HTTP 200) and read the text against the three claims in Related Work. (a) Decode described as memory-bound: yes ("decode phase being more memory-bound", memory bandwidth "crucial"). (b) AMX CPUs give lower latency and higher throughput (Key Finding 1) while GPUs with offloading degrade: yes. (c) BF16 models in a different runtime (Intel Extension for PyTorch), batch sizes 1 to 32, no predictor, no llama.cpp or GGUF, no quantised-file analysis: yes (no occurrence of llama.cpp, GGUF or an analytic model; one passing reference to weight-only quantisation as related work). So the Related Work sentence holds against the manuscript. Limits: this is the author manuscript, not the published article; the G1 approval (condition 2) names the author as the reader of the full paper, so that condition stays Clement's.

## Still open
| Item | Status | Risk | Suggested action |
|---|---|---|---|
| Qwen3 individual author list (yang2025qwen3) | bib says "Qwen Team", the byline of the report; arxiv.org listing not reachable | low | Clement compares the bib entry with the arXiv listing 2505.09388, or keep "Qwen Team" |
| yuan2024roofline, poperszky2026pipeline | `lit/sources.csv`: "summary report opened (quote from search abstract snippet)", never read in full | medium (cited for the roofline premise and a CPU co-design claim) | read in full via alphaXiv and check the two sentences that cite them |
| frantar2023gptq, lin2024awq | abstract snippet only; venues (ICLR 2023, MLSys 2024) taken from other papers' reference lists | low (cited as inputs only) | confirm venues on Crossref or the proceedings |
| mccalpin1995stream | reference taken from the STREAM page; the 1995 paper not opened | low | accept as is, or open it |
| ggml2026llamacpp tag-to-commit (b12129 to 3259ab6e) | LICENSE checked; the mapping was not re-checked (GitHub API was refused in that session) | low; reproducibility-relevant | `gh api repos/ggml-org/llama.cpp/git/ref/tags/b12129` from a session that is allowed |
| na2024cpu published article | only the manuscript read (above) | low | Clement's full read (G1 condition 2) |
| Zenodo DOI, one bracketed "[For author review ...]" note in Data Availability | open by decision (no publication before G4) | blocking for submission, not for G3 | leave until G4 |
| outside reader | named by Clement before G4 (G2 note) | G4 | Clement |

No citation was found whose claim contradicts its source among those read in full. Not checked here: sources outside the table above that FRONT_GAPS lists as read in full (I did not repeat those reads).
