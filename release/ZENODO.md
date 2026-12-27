# Zenodo and engrXiv release: preparation (draft, nothing published)

Status: prepared for the author to publish personally, on Zenodo (code, data, paper source) and engrXiv (the paper as a preprint). The IEEE CAL letter is on hold. The engrXiv part is the last section of this file. Nothing has been uploaded, tagged or released. Gate G4 is still open (see "Before you press Publish").

## Before you press Publish

1. **Gate G4.** Your G0 approval (condition 2) says "no preprint before G4", and the G0 charter lists a Zenodo DOI as part of G4 (red-team, outside reader, AI-use statement, dual-use check). You have decided on G2 (held-out set left unrun, protocol entry dated 2026-12-27) and, on 2026-12-27, to publish without an outside reader (draft PR 40: a dated protocol entry and a plain sentence in the paper). That decision is not a G3 or G4 approval: G3 and G4 are still open, and the gate log is not changed. Publishing on Zenodo is public and the files cannot be withdrawn without a trace. Approve G3 and G4 first with `/lab-gate`, or decide on purpose to publish earlier and say so in `.lab/GATE_LOG.md` (only you may write gate entries). Keep this PR a draft until G4.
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


---

# engrXiv preprint (added 2026-12-27; nothing posted)

Plan decided by the author on 2026-12-27: publish the paper on engrXiv and the archive on Zenodo. Nothing has been posted to either.

## Points for you to check on engrXiv before posting (I could not open engrxiv.org)

What I know comes only from a web search, not from engrXiv's own pages:
- engrXiv is free, moderated, uses CC BY 4.0 (among others) for papers, and gives its own DOI.
- **Posting cannot be withdrawn afterwards.** Corrections are made by uploading a new version.

What I could not confirm, so please read these on engrxiv.org yourself:
1. **Its policy on AI-assisted work.** The paper keeps its "Acknowledgment of Tool Use" section, which says you directed the work and are responsible, and that Claude was an assistive tool and not an author. If engrXiv asks for a different statement, change that section, not the facts in it.
2. **Whether a preprint with a negative result and a gate-based pre-registration is in scope** (it should be: engineering, computing).
3. **Whether moderators want an ORCID, an affiliation proof or an institutional email.** CANLABS is the affiliation in the paper. Say so only if it is true as you enter it.
4. **Which licences the form offers**, and whether it takes the licence per paper (CC BY 4.0 is what the paper and the data licence say).
5. **Gate G4.** Your G0 approval says "no preprint before G4". G3 and G4 are still open, and engrXiv is a preprint server. Settle the gates first, or record a deliberate change in `.lab/GATE_LOG.md`. I do not write gate entries.

## The PDF itself

Checked on 2026-12-27 (`main-g3-final.pdf`): nothing in the PDF text says or suggests that the paper was submitted to, accepted by or published by IEEE or any venue. There is no conference name, copyright block, "Transactions" or "Letters" line, and no page header. The only trace is the layout: the paper is typeset with the `IEEEtran` conference class and the IEEE-style reference format, which is a typesetting choice only. If you want the layout to look neutral, tell me and I switch the class in a separate PR. That is cosmetic and changes no text.

## Metadata to paste

| Field | Value |
|---|---|
| Title | Bytes per Word: A Pre-registered Transfer Test of a Bandwidth Predictor for CPU-only llama.cpp Decode |
| Author | Clement Aidoo, CANLABS. Add your ORCID if you have one. No other author. |
| Subject / discipline | Computer engineering, computer architecture (a second one: computer science, software engineering for performance). Pick the nearest ones in engrXiv's list. |
| Keywords | llama.cpp; CPU inference; LLM decode throughput; memory bandwidth; pre-registration; negative result; quantisation |
| Licence | CC BY 4.0 |
| Type | Preprint, not peer reviewed |
| Links to other materials | The Zenodo DOI (data and code) and https://github.com/CAN-Aidoo/bytes-per-word |
| Conflict of interest, funding | None known. Say "none" only if that is true. |
| Data availability | See the paper's Data and Code Availability section. The Zenodo DOI goes in once reserved. |

Abstract (paste; it is the abstract of the paper, with the generated numbers filled in as they are printed in the PDF):

> A common rule says that batch-1 LLM decoding on a CPU runs at memory bandwidth divided by the bytes read per token, but it is rarely tested as a prediction. We pre-registered a test on CPU-only llama.cpp with Qwen3 models (0.6B to 4B; Q4_K_M, Q8_0, F16) on two hosts, one a shared virtual machine. A bytes predictor with one efficiency constant, frozen on one laptop cell and with bandwidth measured by a STREAM-type benchmark on each host, was scored against an equally constrained FLOPs predictor. A single frozen efficiency constant did not transfer: MAPE on host B was 23.0 % (threshold 20 %), a point estimate over 2 scored cells. Host A could not be judged (4 of 6 planned cells completed, 5 needed). On the quantisation-ratio test the FLOPs predictor was not worse than the bytes predictor by the pre-registered rule (mean difference -0.068, range of the 3 unit differences -0.440 to 0.260); with 3 pairs this is weak evidence and does not show that the bytes-per-token idea is false. The pre-registered positive claim therefore fails on these data. The held-out confirmation set that the protocol defined was not run, a decision taken after these results were seen, so nothing here was confirmed on files outside development. Every deviation from the protocol is listed with its date.

(I left out the paper's "Validation level" sentence, which is a lab-template phrase and not needed on a preprint page. The abstract in the PDF stays as it is.)

## Order of work, so the paper and the Zenodo record point to each other

Both services give a DOI. The Zenodo DOI can be reserved before publishing, the engrXiv one only exists after posting, and engrXiv posts cannot be withdrawn. So the paper should carry the Zenodo DOI, and the Zenodo record should be updated afterwards with the engrXiv DOI.

1. **Gates.** Settle G3 and G4 (or record the change), and read the final PDF yourself.
2. **Zenodo, reserve.** Reserve the DOI on a manual upload (section "DOI before publishing"). Do not publish. Send me the DOI.
3. **Repository.** I open a draft PR that puts the Zenodo DOI into `CITATION.cff`, `README.md` and the paper's Data and Code Availability section, removes the bracketed note, and rebuilds the PDF. You review and merge it.
4. **Zenodo, publish.** Build the zip from the merged commit, upload the zip and `main.pdf` to the draft, and press Publish. The DOI resolves.
5. **engrXiv, post.** Upload the same `main.pdf` (it already carries the Zenodo DOI), fill the metadata above, add the Zenodo DOI as the link to the data and code, and submit. Moderation takes some time. After it is posted you get the engrXiv DOI.
6. **Zenodo, update.** On the published Zenodo record click **Edit**, add the engrXiv DOI under related identifiers ("is supplemented by" or "is described by"), and publish the edit. Zenodo's help pages say a metadata edit does not create a new version and does not change the DOI, so the Zenodo DOI printed in the paper stays the current one. A new version is needed only if files change. I could not open Zenodo's help pages from here; this comes from search results that cover metadata edits in general and do not name related identifiers, so check the "Edit" button on the published record. If it does not let you change related identifiers, make a new version and keep the earlier one. Send me the engrXiv DOI.
7. **Repository, last.** I open a draft PR that adds the engrXiv DOI to `README.md` and `CITATION.cff` (as a preferred citation). The paper itself is not changed again, because a posted version cannot be withdrawn. If the text must change, post a new engrXiv version.

## Click-by-click on engrXiv (first time)

I could not open the site, so the button names below are from general knowledge of OSF-based preprint servers (engrXiv runs on that platform) and may differ. Treat them as a guide.

1. Go to engrxiv.org and sign in or create an account (an OSF account, an ORCID login or an email address).
2. Choose **Add a preprint**.
3. Upload `main.pdf` (the file from step 5 above).
4. Enter title, abstract, author, subject, keywords and licence from the table. Say there is no conflict of interest and no funding, if that is true.
5. Add the data and code link (the Zenodo DOI). If a field "has data" or "data availability statement" appears, choose "available" and paste the DOI.
6. Check the preview. Pay attention to the author name, the licence and the PDF.
7. Submit. The preprint goes to moderation. Tell me when it is posted, and send me the DOI.

## Outside reader (decision of 2026-12-27)

You decided to publish without an outside reader. The paper (once draft PR 40 is merged) says so in its deviations and limitations: no person other than you has read it before release, and the audits that were done were made with the AI tool. What to do on the two sites:
- **Zenodo description and engrXiv comments field:** if either asks how the work was reviewed, say "not peer reviewed; no independent reader before release; reproducibility audit and red-team review made with an AI tool, listed in `audit/`". Do not call the paper reviewed.
- **Order of work:** merge PR 40 before step 3 of the engrXiv order (the DOI PR), so that the PDF you upload to Zenodo and engrXiv already contains the sentence.
- **Gates:** G3 still needs your own written decision; the file `.lab/GATE_LOG.md` is yours to approve or leave open, and I do not write to it.
