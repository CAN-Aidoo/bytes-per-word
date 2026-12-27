# Zenodo release: preparation (draft, nothing published)

Status: prepared for the author to publish personally. Nothing has been uploaded, tagged or released. Gate G4 is still open (see "Before you press Publish").

## Before you press Publish

1. **Gate G4.** Your G0 approval (condition 2) says "no preprint before G4", and the G0 charter lists a Zenodo DOI as part of G4 (red-team, outside reader, AI-use statement, dual-use check). You have decided on G2 (held-out set left unrun, protocol entry dated 2026-12-27), but G3 and G4 are still open. Publishing on Zenodo is public and the files cannot be withdrawn without a trace. Approve G3 and G4 first with `/lab-gate`, or decide on purpose to publish earlier and say so in `.lab/GATE_LOG.md` (only you may write gate entries). Keep this PR a draft until G4.
2. **Held-out set.** See "Held-out set" below.
3. **Private details.** See "Privacy scan" below and decide about each item.
4. Read the final PDF once yourself.

## Held-out set in a public archive

Decision of 2026-12-27 (PROTOCOL.md deviation entry, made after the evaluation results were seen): the held-out confirmation set will not be downloaded, produced, run or opened, so confirmation is "not evaluable" on both hosts. The paper says this plainly (Section on held-out confirmation, and the deviations list).

`heldout/` contains only `README.md`, a verbatim copy of PROTOCOL.md Appendix H (the definition). It holds no data, no model hashes and no results. Archiving it is consistent with the protocol.

Rules for the archive:
- Do not add anything to `heldout/`.
- Say in the Zenodo description that the confirmation set was defined but not run, and why (see the description below).
- If the author ever changes this decision, that is a new dated protocol entry and a new Zenodo version, never an edit of the first version.

## DOI before publishing (so the paper can carry it)

Zenodo can reserve a DOI before you publish, but only on a **manual upload**. With the GitHub integration (a GitHub release triggers the archive) the DOI exists only after the release. Source: Zenodo support page "Can I pre-reserve a DOI before a GitHub release?" and the help page "Digital Object Identifier (DOI)" (found by search; those two sites could not be opened from the cloud session, so please read them when you do this). Recommended route: manual upload.

Order of work:
1. In Zenodo, create a new upload and click **Get a DOI now!** (answer "No" to "Do you already have a DOI?"). Zenodo shows the DOI, for example `10.5281/zenodo.NNNNNNN`. Do not publish yet. Save the draft.
2. Send the DOI to me. I open a draft PR that puts it into `CITATION.cff`, `README.md` and the paper's Data and Code Availability section (removing the bracketed note). You review and merge it.
3. Build the archive from the merged commit (below), upload it to the same draft, check the metadata, press **Publish**.
4. Check that the DOI resolves, then I add nothing further. If the paper is submitted later with a changed text, that is a new version.

## Building the archive

From a clean clone of the merged commit:

```
git clone https://github.com/CAN-Aidoo/bytes-per-word
cd bytes-per-word
git rev-parse HEAD                      # write this hash into the Zenodo description
git archive --format=zip --prefix=bytes-per-word/ -o bytes-per-word-v1.0.0.zip HEAD
```

`git archive` packs only the tracked files at that commit. It does not include `.git`, so commit authors' email addresses in the history are not in the zip. The repository itself is public, so history is visible on GitHub regardless. Also upload `paper/main.pdf` built from the same commit (download it from the `paper-pdf` branch) as a separate file, so readers can open the paper without LaTeX.

## Metadata to enter (Zenodo upload form)

| Field | Value |
|---|---|
| Resource type | Software (recommended: the archive is the code, data and paper source). Dataset is also reasonable. |
| Title | Bytes per Word: A Pre-registered Transfer Test of a Bandwidth Predictor for CPU-only llama.cpp Decode |
| Creators | Aidoo, Clement; affiliation CANLABS. Add your ORCID if you have one (not recorded here). No other creator. |
| Publication date | The day you publish |
| Version | 1.0.0 (`CITATION.cff` currently says 0.1.0; I will align it in the DOI PR) |
| Licences | Code: MIT. Paper text, figures and data: CC BY 4.0. If the form allows several licences, add both; if only one, choose CC BY 4.0 and state MIT for code in the description. |
| Keywords | llama.cpp; CPU inference; LLM decode throughput; memory bandwidth; pre-registration; negative result; quantisation |
| Related identifiers | "is supplement to" https://github.com/CAN-Aidoo/bytes-per-word ; add the paper's arXiv or venue identifier later as a new version |
| Funding, communities | None known. Leave empty unless you have a grant to name. |
| Access | Open. No embargo. |

Description (paste; edit freely):

> Pre-registered test of whether a CPU's memory bandwidth, divided by the bytes read per generated token, predicts llama.cpp decode speed across model sizes, quantisation levels and machines, using one frozen efficiency constant and no per-host or per-quantisation fitting. The study ran dense Qwen3 models (0.6B, 1.7B, 4B; Q4_K_M, Q8_0, F16) at batch size 1 on two x86 CPU hosts. The pre-registered positive claim was not supported: on the cloud host the bytes predictor had a 23.0% mean absolute percentage error against a 20% threshold on two cells; on the laptop the first-question test was not evaluable (4 of 6 planned cells, 5 needed, two cells were not run); the quantisation-pair test was refuted by the pre-registered rule on three pairs, with weak evidence; the cross-machine test was dropped. The archive holds the protocol with its dated deviations, raw per-round results, host records, model hashes, analysis code, figures and the paper source. The held-out confirmation set is defined (`heldout/README.md`) but was not run, a decision made after the evaluation results were seen; confirmation is therefore not evaluable on either host. Code: MIT. Paper, figures and data: CC BY 4.0. Source commit: [paste the git hash].

Not in the archive: the model files (third-party Apache-2.0 works, referenced by repository and SHA-256 in `experiments/MODELS.csv`).

## Privacy scan (tracked files, 2026-12-26)

Checked: email addresses, tokens and keys, IP addresses, serial numbers, machine IDs, Windows paths, personal names.

| Finding | Where | Suggested handling |
|---|---|---|
| Your Windows user folder name (`C:\Users\Clement Nana Aidoo\...`, which includes your middle name; the paper uses "Clement Aidoo") | **Removed from the four scripts and `hardware/HOSTS.md` in this PR.** The scripts now build the same default path from the user's home folder (`os.path.expanduser("~")`), so they behave as before on the laptop; `LLAMA_BENCH` or `GGUF_PY` override it. Still present, by choice: `PROTOCOL.md:554` (dated, append-only log entry) and recorded paths in `results/hosts/hostA_v10.json`, `results/raw/A/state.json`, `results/raw/A/sessions/S20261110T111709Z.json` | Recorded data and the protocol log are unchanged, so provenance holds. PROTOCOL.md line 469 says "no user names in logs", so these remaining paths contradict it; say so in the paper's deviations if you leave them, or redact with a dated note. |
| Your personal Gmail address | Not in any tracked file. It is the author email on 15 commits in git history | Visible on GitHub because the repository is public. A zip from `git archive` does not contain it. Only a history rewrite would remove it, which I do not recommend. |
| `.lab/` and `lit/` | Internal gate notes with your chat quotes (for example "just do it for me"), agent names, and summaries of third-party papers | Not private, but a public reader will see the working process. Fine to include; you decide. |
| Tokens, keys, IP addresses, serial numbers, hostnames, MAC addresses | None found. The only IP-like strings are version numbers such as `0.3.34.106` | None needed. |

The repository is already public (checked through the GitHub API), so none of these are newly exposed by Zenodo. Zenodo makes them permanent, because a published record cannot be edited out of earlier versions.

## Click-by-click (first time on Zenodo)

1. Go to zenodo.org and log in (a GitHub or ORCID login works). Confirm your email.
2. Click **Upload**, then **New upload**.
3. Under **Digital Object Identifier**, answer "No", click **Get a DOI now!**, and copy the DOI. Click **Save draft**. Send me the DOI.
4. Wait for my PR with the DOI to be merged. Then build the zip (section above).
5. Return to the draft. Drag in the zip and `main.pdf`.
6. Fill the fields from the table above and paste the description. Set the licences.
7. Click **Save draft** and then **Preview**. Check title, creator, licences, files, DOI.
8. Only when everything is right and G4 is settled, click **Publish**. This cannot be undone.
9. Open the DOI link to check that it resolves. Tell me, and I will note it in `paper/FRONT_GAPS.md`.
