# Protocol: Bytes per word: a pre-registered transfer test of a bandwidth predictor for CPU-only llama.cpp decode

Status: FROZEN at G1 (approved 2026-11-05). After G1 this file is append-only: changes go in `## Deviations` with a date and reason.
Author (accountable): Clement Aidoo · Project class: note (technical note, two CPU hosts; G0 condition 3; `.lab/QUESTION.md` 2026-11-05) · Frozen at commit: bb1616933655aec7d5b7393618a4f46625aa6122 (content frozen as of that commit; header edited after)
Drafted by: protocol-architect, 2026-11-05. Review status: sections 4-5 signed by the statistician in `analysis/POWER.md`
(2026-11-05, edits E1-E13 applied); sections 3, 6, 8 signed off by the Director (`.lab/gates/P1_feasibility.md`, 2026-11-05); open items before G1 are listed in §10.

Evidence tags used below: **SOURCED** (opened in this task or in a cited lab file, with location), **MEASURED** (lab file),
**UNVERIFIED** (could not be opened; must be checked by the named person before G1), **JUDGEMENT** (a choice we make, with reason).

### Glossary (fixed meanings; the question's words map onto these)
- **Cell**: one (host, model file, depth, thread count) combination. Unit of analysis for MAPE.
- **Calibration cell**: the single cell on which η and η′ are computed (§4.3). It is never scored.
- **Evaluation cells** (= the question's "held-out tok/s ... on every other machine, model size and quantisation level"): every
  confirmatory grid cell except the calibration cell, scored at G2.
- **Confirmation set** (`heldout/`): additional cells defined in `heldout/README.md`, run and opened only after G2 approval.
- **Development cells**: runs on the development model only (§3.6), used for rig validation and debugging, never scored.
- **Eligible**: passes the DRAM-residency and RAM-fit rules of §3.5 on that host.

---

## 1. Question and claims

**Research question (verbatim, source `.lab/gates/G0_novelty.md` line 11, approved at G0 per `.lab/GATE_LOG.md` 2026-11-05T16:11:24Z):**

> On CPU-only llama.cpp decode (batch 1, DRAM-resident dense GGUF models, no GPU/iGPU offload), does a predictor with no per-host and no per-quantisation fitting, tok/s = η · B_meas / D (D = bytes read per generated token from GGUF metadata plus KV cache, B_meas = sustained read bandwidth measured by a pre-registered STREAM-type benchmark, η one constant frozen on a single calibration cell of one machine), predict held-out tok/s on every other machine, model size and quantisation level within a pre-registered MAPE of 20%, and beat an equally constrained FLOPs predictor (tok/s = η′ · F_meas / 2P_active) on both the quantisation-ratio and the cross-machine-ratio tests; it is refuted if held-out MAPE exceeds 20% on any host, or if the FLOPs predictor is not worse on either ratio test.

Context (summary, not decision-critical): G0 condition 1 is met. Na et al. (IISWC 2024) and LIMINAL do not answer the question
(`lit/na2024_check.md`; Director confirmation 2026-11-05). The nearest neighbour is Qiu et al. (arXiv:2609.14864), which fits η per
host and quantisation on Metal/CUDA (`lit/landscape.md` §1). Only this section would change if a later novelty check narrows the claim.

**Positive result.** All of: (i) per-host MAPE of the bytes predictor ≤ 20% on the evaluation cells of Host A and of Host B;
(ii) the same on the confirmation set of each host after G2; (iii) the bytes predictor beats the FLOPs predictor on the
quantisation-ratio test (§5.3); (iv) the bytes predictor beats the FLOPs predictor on the cross-machine-ratio test (§5.4), provided
that test was not dropped by the pre-registered rule of §4.5. Meaning: on these two CPU hosts, one efficiency constant and one
read-bandwidth number transfer across machine, model size and quantisation level, and bytes explain decode speed better than FLOPs.
It does not mean the law holds on other CPUs, runtimes or model families (two hosts only; §7).

**Negative result (refutation).** Any of: per-host MAPE > 20% on Host A or Host B (evaluation or confirmation cells); or the
FLOPs predictor is not worse on the quantisation-ratio test; or (if not dropped) the FLOPs predictor is not worse on the
cross-machine-ratio test. Meaning: a single frozen η with measured read bandwidth does not transfer on commodity CPUs; per-host
or per-format calibration is required, and the paper reports which regime breaks it (§5.6). A negative is publishable and will be
reported with the same prominence.

**Null / partial result.** Any of: the cross-machine test is dropped by the §4.5 rule (the two hosts' bandwidth and FLOP/s ratios
are too similar to discriminate); a ratio test is inconclusive (point estimate favours bytes but the 95% interval of the
paired difference includes 0 or the exact sign-flip p > 0.05); fewer than 75% of a host's planned eligible evaluation cells complete (§5.7). Meaning: the data do not
decide that part of the question; the paper states which part is untested and makes no claim on it.

---

## 2. Questions, hypotheses and outcomes

| ID | Question | Hypothesis or "descriptive" | Primary outcome | Unit | Direction / decision rule | Refutation criterion | Competing hypothesis |
|---|---|---|---|---|---|---|---|
| Q1 | Does the frozen-η bytes predictor transfer within 20%? | H1: per-host MAPE of tok/s = η·B1/D is ≤ 20% on every host | Per-host MAPE of the bytes predictor over evaluation cells (and, after G2, over confirmation cells) | % | Lower is better; pass iff point MAPE ≤ 20.0% on Host A **and** Host B (§5.2) | Point MAPE > 20.0% on either host, in evaluation or confirmation cells | H0-transfer: η is host- or format-specific (per-host fitting needed, as in Qiu et al.) so MAPE > 20% off the calibration host |
| Q2 | Across quantisation levels, do bytes or FLOPs predict the speed ratio? | H2: bytes predictor has lower log-ratio error than FLOPs predictor | Mean paired difference Δq = e_F − e_B of absolute log-ratio errors over quantisation pairs (§5.3) | dimensionless (natural log) | Bytes wins iff mean Δq > 0, exact sign-flip p ≤ 0.05 and the one-sided 95% bootstrap lower bound > 0 (§5.3) | Mean Δq ≤ 0 (inconclusive if mean > 0 but the bound ≤ 0 or p > 0.05: null, §1) | HF-q: decode is compute-bound (dequantisation/arithmetic), so tok/s is ~independent of format at fixed P (ratio ≈ 1); also HDQ: partially compute-bound for high-dequant formats only |
| Q3 | Across the two machines, do bytes or FLOPs predict the speed ratio of identical files? | H3: bytes predictor has lower log-ratio error than FLOPs predictor | Mean paired difference Δh = e_F − e_B over files eligible on both hosts (§5.4) | dimensionless (natural log) | As Q2; only run if the §4.5 drop rule keeps the test | As Q2 | HF-h: tok/s scales with measured FLOP/s across hosts (F_B/F_A), not with read bandwidth (B_B/B_A) |
| Q4 | Where does the predictor fail? | descriptive (exploratory) | Per-format η_q = tok/s·D/B1 ratios; thread-scaling curve; depth-1024 error; cache-regime cells | dimensionless; tok/s | None (no test; labelled exploratory) | n/a | n/a |

---

## 3. System, data and materials

### 3.1 Hosts (facts from `hardware/HOSTS.md`, owned by the Director; restated, not re-measured)
- **Host A (calibration host; bare metal, native Windows).** AMD Ryzen 5 5500U, 6 cores / 12 threads, Zen 2, L3 8 MiB, AVX2, no AVX-512
  [SOURCED in HOSTS.md: WikiChip]; 8 GB DDR4-3200 dual channel, both slots [author-stated]; theoretical peak 51.2 GB/s [derived in
  HOSTS.md]. Runs done by the human with our scripts. **OS for every Host A scored run and host-constant measurement: native
  Windows** (human's decision, `.lab/QUESTION.md` 2026-11-05). The laptop's Ubuntu runs under WSL (`systemd-detect-virt` printed
  "wsl", same source) and **WSL must not be used** for any scored, host-constant or validation measurement on Host A.
- **Host B (evaluation host; virtualised, shared, labelled as such in every table and figure).** KVM Intel Xeon family 6 model 207
  (Emerald Rapids class), 2 vCPUs, 1 thread/core, L2 4 MiB, L3 260 MiB visible, AVX-512 (VNNI, BF16, FP16), AMX (bf16, int8), ~8 GB
  RAM, no frequency governor exposed [MEASURED: lscpu, HOSTS.md].
- **Recorded per host before the first scored run** (script `experiments/host_facts.py`, output `results/hosts/<host>.json`): CPU
  model string, microcode, BIOS/firmware version, OS release and build, compiler versions, L2/L3 size, memory size, DIMM
  count/speed, SMT state, frequency/power policy, and (Host A) power source. Host B (Linux) uses `lscpu`, `/proc/cpuinfo`, `uname -r`,
  `/etc/os-release` and THP setting as visible in the VM; Host A (Windows) uses the tools in §3.8 (CIM classes, `powercfg`, psutil).
  Serial numbers are not recorded (personal data rule; the CIM queries select named properties only, never `SerialNumber`).
- **Per-session re-check (Director feasibility amendment, 2026-11-05).** Host B is an ephemeral cloud container that may be placed on
  different physical hardware between sessions. `experiments/host_facts.py` runs at the start of **every** session on both hosts. If the
  CPU model string, microcode, LLC size or vCPU count differs from the first scored session, that host's constants (B1, B2, F1, F2) are
  re-measured before any further cell, the change is logged as a dated deviation, and cells from different hardware are analysed as
  different hosts (never pooled). Raw results and host facts are committed and pushed to the project's remote repository after every
  session, so a reclaimed container loses nothing.
- **OS per host (resolved 2026-11-05).** Host A: native Windows (edition, version and build number recorded per session, §3.8);
  Host B: Linux. Every measured quantity (B1, B2, F1, F2, tok/s, D, P_active) has the same definition on both hosts; only the tools
  that record state or set placement differ, and each Windows tool is listed with its evidence and fallback in §3.8.
  Host A free disk on the Windows drive: 13.4 GB (author-stated, `.lab/QUESTION.md`); measured at every session start (§3.8).

### 3.2 Software, pinned
- **llama.cpp**: tag `b12129`, commit `3259ab6e5dd86fad1931962d784702cb53c7877b` [SOURCED: `git ls-remote --tags
  https://github.com/ggml-org/llama.cpp.git`, 2026-11-05, newest numbered tag]. Same commit on both hosts.
- **Build (CPU-only; same options on both hosts; Host B command below, Host A command in §3.8)**:
  `cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=ON -DGGML_BLAS=OFF -DGGML_OPENMP=ON
  -DGGML_CPU_REPACK=ON -DGGML_CUDA=OFF -DGGML_VULKAN=OFF -DGGML_HIP=OFF -DGGML_SYCL=OFF -DGGML_OPENCL=OFF -DGGML_ZENDNN=OFF
  -DGGML_BACKEND_DL=OFF && cmake --build build --config Release -j`.
  Option names and defaults SOURCED from `ggml/CMakeLists.txt` at the pinned commit (e.g. line 224 `option(GGML_VULKAN ... OFF)`,
  line 248 `option(GGML_OPENMP ... ON)`, line 152 `option(GGML_CPU_REPACK ... ON)`). BLAS is OFF (JUDGEMENT: BLAS only serves
  batched matmul, and turning it on changes F2 in §3.4 between hosts for reasons unrelated to the question). GGML_NATIVE=ON
  (JUDGEMENT: each host gets its own ISA, as a deployer would; the resulting ISA flags, including any AMX use on Host B, are
  recorded from llama.cpp's system-info line). No GPU/iGPU backend is compiled, so no offload is possible (V2).
- **gguf-py** from the same commit (`gguf-py/`), used to read tensor tables (§4.2).
- **STREAM** v5.10, `stream.c` with SHA-256 `c388924eb140fda95f534cdb808ae7f1f8ebb18da41d8aec1b512a3c8d303c9b`, obtained from
  `https://raw.githubusercontent.com/jeffhammond/STREAM/master/stream.c` (repo HEAD `6703f7504a38a8da96b353cadafa64d3c2d7a2d3`)
  [SOURCED 2026-11-05; the canonical cs.virginia.edu URL was blocked by the proxy]. The only source change for B2 is the timer (§3.3); compiled
  `gcc -O3 -march=native -fopenmp` on Host B and with the §3.8 clang toolchain (`-O3 -march=native -fopenmp`) on Host A.
- **NumPy** for F1: installed with `pip` from the PyPI wheel (never the distribution package: Ubuntu's apt `python3-numpy`
  links the reference BLAS, `.lab/QUESTION.md` 2026-11-05), version pinned in `experiments/requirements.txt` at G1, same version on
  both hosts; `numpy.show_config()` output stored with each F1 measurement and checked by V12. **psutil** pinned to 7.2.2 (newest
  released version per its changelog, SOURCED `docs/changelog.rst` "7.2.2 — 2026-01-28"; 8.0.0 is "unreleased") in the same file.
- Python 3 version, compiler (gcc on Host B, clang on Host A) version and cmake version recorded per host in `results/hosts/<host>.json`.

### 3.3 Bandwidth benchmarks (G0 condition 4: two benchmarks)
Both run at the host's scored thread count T_h (§3.7), with `OMP_NUM_THREADS=T_h OMP_PROC_BIND=close OMP_PLACES=cores`, launched by
`experiments/launch.py`, which also sets the process affinity to `mask_h` (§3.7) before starting the benchmark (on Host A the OpenMP
binding variables are UNVERIFIED under Windows, so the inherited process affinity is the placement that counts; checked by V11).
**Timer (both hosts, same source):** STREAM's `mysecond()` uses `gettimeofday` from `<sys/time.h>` [SOURCED: stream.c lines 415-427],
which native Windows toolchains do not provide; both B1 and B2 sources therefore replace `mysecond()` with `omp_get_wtime()` on both
hosts, so the timer is identical. STREAM rule (b), "the 'timing calibration' output by the program is at least 20 clock-ticks"
[SOURCED: stream.c lines 70-71], is checked on every run (V13).
- **B1, primary ("sustained read bandwidth")**: `experiments/bw/stream_read.c`, a variant of STREAM v5.10 that adds a read-only
  `Sum` kernel (s += a[j] over a double array, OpenMP reduction), keeping STREAM's timing loop (NTIMES = 20) and array sizing. Labelled
  "based on a variant of the STREAM benchmark code", as STREAM's licence item 3b requires [SOURCED: stream.c lines 29-34]. Reported
  value per process run: the median of iterations 2-20 of the Sum kernel in GB/s (bytes = 8 × N). Host value B1_h: median of 5 process
  runs. Rationale (JUDGEMENT): decode reads weights and KV; a read-only kernel measures the quantity the question names.
- **B2, secondary**: STREAM v5.10 Triad "Best Rate" (STREAM's own counting, 24 bytes per iteration), with only the timer change above;
  labelled "based on a variant of the STREAM benchmark code" (licence item 3b). Host value B2_h:
  median of 5 process runs.
- **Array size**: each array ≥ 4 × LLC of the host, per STREAM rule (a): "Each array must be at least 4 times the size of the
  available cache memory" [SOURCED: stream.c lines 58-59]. Host A: ≥ 32 MiB; Host B: ≥ 1040 MiB. Additionally B1 is measured at
  8 × LLC to check the DRAM plateau (V5). Host B at 8 × LLC needs 2080 MiB for the single Sum array, which fits 8 GB.
- The NumPy probe of `hardware/host_probe.py` (pilot, `results/pilot/`) is advisory only and never enters any predictor.

### 3.4 FLOP/s benchmarks (for the FLOPs predictor)
- **F1, primary**: FP32 GEMM, NumPy `float32` matmul, n = m = k = 4096, pip-installed NumPy (§3.2), `OPENBLAS_NUM_THREADS=T_h` (and `OMP_NUM_THREADS=T_h`; OpenBLAS: "The priorities are
  `OPENBLAS_NUM_THREADS` > `GOTO_NUM_THREADS` > `OMP_NUM_THREADS`", SOURCED OpenMathLib/OpenBLAS README; both set so either build
  honours T_h), launched by `experiments/launch.py` with affinity `mask_h`,
  1 warm-up then 5 timed products per process; process value = median; host value F1_h = median of 5 process runs; FLOPs = 2n³.
  Rationale (JUDGEMENT): a model-independent, vendor-BLAS compute ceiling, measured the same way on both hosts, mirrors B1's role.
- **F2, robustness competitor**: llama.cpp's own compute-bound rate on the calibration file: F2_h = 2 · P_active(cal) · pp512_h,
  where pp512_h is `llama-bench -p 512 -n 0` tok/s of the calibration file on host h at T_h (5 repetitions, one process). Rationale
  (JUDGEMENT): gives the FLOPs predictor the runtime's achievable FLOP/s, its strongest fair form, while staying one constant per
  host and the same file on both hosts (no per-quantisation information).

### 3.5 Models, licences, SHA-256, eligibility
One open dense family, three sizes, three quantisation levels: **Qwen3 0.6B, 1.7B, 4B × {Q4_K_M, Q8_0, F16}**, GGUF files from the
`ggml-org` Hugging Face organisation.

| Model | Source repo | Licence | Quants (file size on repo page) | Evidence |
|---|---|---|---|---|
| Qwen3-1.7B | `huggingface.co/ggml-org/Qwen3-1.7B-GGUF` | Apache-2.0 | Q4_K_M 1.28 GB, Q8_0 2.17 GB, F16 4.07 GB | SOURCED (WebFetch 2026-11-05: "License: apache-2.0") |
| Qwen3-4B | `huggingface.co/ggml-org/Qwen3-4B-GGUF` | Apache-2.0 | Q4_K_M 2.5 GB, Q8_0 4.28 GB, F16 8.05 GB (F16 excluded: exceeds RAM) | SOURCED (WebFetch 2026-11-05: "License: apache-2.0") |
| Qwen3-0.6B | `huggingface.co/ggml-org/Qwen3-0.6B-GGUF` | Apache-2.0 (**SOURCED**: repo page shows "License: apache-2.0", read in the browser 2026-11-05) | Q4_K_M, Q8_0, F16 expected; **page lists Q4_0 429 MB, Q8_0 805 MB, BF16 and F16 1.51 GB each: Q4_K_M is NOT in the repo, so it is produced with `llama-quantize`** | Licence confirmed; quant list confirmed. Rule fixed now: any listed quant missing from that repo is produced with `llama-quantize <F16 file> <out> <TYPE>` at the pinned commit, no imatrix, and hashed. |

Quantisation format sizes (SOURCED, `gguf-py/gguf/constants.py` lines 6960-6971 at the pinned commit): F16 2 bytes/weight; Q8_0 34
bytes per 32 weights (8.5 bits/weight); Q4_K 144 bytes per 256 weights (4.5 bits/weight); Q6_K 210 bytes per 256 weights. Q4_K_M
files mix tensor types, which is why D is computed per tensor from metadata, never from a nominal bit width.

Dequantisation cost (required by the Director's 2026-11-05 note; JUDGEMENT from the format structure above, not measured): Q4_K_M is
the **high-dequant** format (256-weight super-blocks with packed 6-bit sub-block scales and mins, 4-bit unpacking); Q8_0 is the
**low-dequant** format (one fp16 scale per 32 int8 weights); F16 needs only a half-to-single conversion. The quantisation-ratio
test therefore contains a high-vs-low pair (Q4_K_M:Q8_0) and a low-vs-none pair (Q8_0:F16).

**SHA-256.** Each file is hashed with `sha256sum` immediately after download, before first use, and recorded in
`experiments/MODELS.csv` (columns: `model,quant,repo,revision_commit,filename,bytes,sha256,licence,downloaded_utc,host`). The
repo's revision commit is recorded so the file is re-downloadable. The same file must have the same hash on both hosts (V3).
Files are deleted after use on Host A (disk); the hash and revision make them re-obtainable.

**Eligibility rules (fixed now; computed by `experiments/cells.py` from metadata only, before any model run; output
`experiments/CELLS.csv`):**
1. **DRAM residency**: W_read (§4.2) ≥ 4 × LLC_h. Justification: the same multiple STREAM uses for "out of cache" (rule (a) above).
   If V5 shows that B1 at 4 × LLC exceeds B1 at 8 × LLC by more than 5% on a host, the multiple for that host becomes 8 (decided by
   the validation run, before any model run). Thresholds: Host A ≥ 32 MiB (all files pass); Host B ≥ 1040 MiB (or 2080 MiB).
   Ineligible cells are not scored; they may be run as exploratory "cache-regime" cells (Q4).
2. **RAM fit**: at block start, available memory (`psutil.virtual_memory().available`, both hosts; "memory that can be given
   instantly to processes", SOURCED psutil `docs/api.rst`) ≥ file bytes + KV bytes at the tested depth + 1.0 GiB (JUDGEMENT: margin for the
   process, compute buffers and the OS; prevents swap). A cell that fails this check after a fresh restart with no other user
   programs is recorded as DNF ("did not fit"), reported, and not scored. This check never looks at tok/s.
3. Qwen3-4B F16 is excluded a priori (8.05 GB file > 8 GB RAM).

Planned confirmatory grid: 8 files (3 sizes × 3 quants minus 4B-F16) × 2 hosts = 16 cells, minus ineligible cells. By the file
sizes above, the 0.6B files at Q4_K_M and Q8_0 are expected to fail rule 1 on Host B (UNVERIFIED until computed by `cells.py`).

### 3.6 Data splits
- **Development**: `HuggingFaceTB/SmolLM2-360M-Instruct` GGUF at Q8_0 (Apache-2.0, **SOURCED**: both the model page and `HuggingFaceTB/SmolLM2-360M-Instruct-GGUF` show "License: apache-2.0"; the GGUF repo lists Q8_0, 386 MB; read in the browser 2026-11-05;
  fallback rule: the smallest Apache-2.0 or MIT dense GGUF ≥ 300 MB not in the grid or the confirmation set, chosen and hashed before
  first use). Used for V8, sentinel runs (§4.4) and script debugging only. Never scored. No grid or confirmation file may be run
  before G1 (G0 condition 3), and no pilot runs on any model are part of this draft.
- **Test (evaluation cells)**: the grid of §3.5 minus the calibration cell, at depth 0, T_h. Run after G1, scored at G2.
- **Held-out confirmation set**: defined in Appendix H of this file (authoritative; `heldout/README.md` is a copy, see §10).
  Generator: fixed cell list + `llama-quantize` recipe; order seed 20261106. Files are not downloaded, produced or hashed before G2
  approval; cells are run once, after G2, with this frozen protocol and the analysis code as committed at G2.

### 3.7 Run parameters (identical for every confirmatory cell)
- `llama-bench -m <file> -p 0 -n 128 -d 0 -r 5 -t <T_h> -C <mask_h> --cpu-strict 1 -ngl 0 -fa off -ctk f16 -ctv f16 -lm none
  --repack 1 --prio 0 -o jsonl` (flags SOURCED from `tools/llama-bench/README.md` at the pinned commit; `--no-warmup` is NOT given,
  so llama-bench's warm-up runs). If `-lm none` fails to load a file, `-lm mmap` is used for that cell and logged as a deviation.
- **Generation length** n_gen = 128 tokens, **prompt** 0 tokens, **depth** 0 (primary). llama-bench excludes tokenisation and sampling
  from its timing [SOURCED, README note].
- **Thread count** T_A = 6, T_B = 2 (one thread per physical core; JUDGEMENT: the standard deployment choice, fixed before data).
  `mask_h` selects the first logical CPU of each physical core: Host B from `/sys/devices/system/cpu/*/topology`; Host A from the
  Windows processor topology (§3.8). On Windows, `-C/--cpu-strict` are implemented: ggml-cpu at the pinned commit applies the mask
  with `SetThreadAffinityMask` in its `_WIN32` branch, also inside the OpenMP parallel region [SOURCED: `ggml/src/ggml-cpu/ggml-cpu.c`
  lines 2542-2577 and 3438-3455]. B1, B2, F1 and F2 use
  the same T_h and placement.
- **Seeds**: run order seed 20261105 (confirmatory), 20261106 (confirmation set), 20261107 (exploratory Q4); bootstrap seed 20261108.
  llama-bench uses no sampling seed for timing.


### 3.8 Host A on native Windows: tools and procedures (Host B unchanged, Linux)
Evidence key as above. "Fallback" is the pre-registered rule if the primary tool is unavailable or fails its check; which one was
used is recorded in `results/hosts/A.json`. None of these choices changes a measured quantity or a threshold.

| Item | Host A (Windows) primary | Evidence | Fallback |
|---|---|---|---|
| Toolchain | Visual Studio 2022 "Desktop development with C++" with the components "C++ CMake Tools for Windows", "C++ Clang Compiler for Windows", "MS-Build Support for LLVM-Toolset (clang)"; all commands in a "Developer Command Prompt / PowerShell for VS2022" | SOURCED `docs/build.md` lines 69-73 at the pinned commit | none: building with any other toolchain is a deviation |
| Build command | `cmake --preset x64-windows-llvm-release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=ON -DGGML_BLAS=OFF -DGGML_OPENMP=ON -DGGML_OPENMP_FETCH=ON -DGGML_CPU_REPACK=ON -DGGML_CUDA=OFF -DGGML_VULKAN=OFF -DGGML_HIP=OFF -DGGML_SYCL=OFF -DGGML_OPENCL=OFF -DGGML_ZENDNN=OFF -DGGML_BACKEND_DL=OFF` then `cmake --build build-x64-windows-llvm-release` | Preset SOURCED `docs/build.md` lines 86-89 and `CMakePresets.json` (Ninja generator, `CMAKE_BUILD_TYPE=Release`, toolchain `cmake/x64-windows-llvm.cmake` = clang/clang++ for x86_64). The `set LIB=...` path step in build.md lines 82-85 is applied with the paths that exist on the laptop (recorded) | if the preset fails, `cmake -B build -G Ninja -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++` with the same `-D` options (deviation logged) |
| OpenMP | `GGML_OPENMP_FETCH=ON` downloads LLVM OpenMP 20.1.8 (x64 runtime supported, installer SHA-256 pinned in CMake) and requires Clang major version 20 and Windows | SOURCED `ggml/src/CMakeLists.txt` lines 227-258 ("GGML_OPENMP_FETCH currently requires Clang on Windows"; "LLVM OpenMP ... requires Clang 20.x"); VS 2022's bundled clang version is UNVERIFIED | install LLVM/clang 20.x and point the toolchain at it. CMake's normal detection silently sets `GGML_OPENMP_ENABLED=OFF` with "OpenMP not found" (SOURCED same file lines 339-348), so V14 checks the cache. If OpenMP cannot be enabled on Host A, **both** hosts are rebuilt with `GGML_OPENMP=OFF` before any scored run (threading model must match), logged as a deviation |
| Native ISA | `GGML_NATIVE=ON` → `-march=native` for non-MSVC (clang) x86 builds | SOURCED `ggml/src/ggml-cpu/CMakeLists.txt` lines 288-347 (MSVC branch uses FindSIMD; else `-march=native`) | none; ISA list from llama.cpp's system-info line is recorded (must show AVX2, no AVX-512) |
| STREAM / B1 / B2 compile | same clang: `clang -O3 -march=native -fopenmp <src> -o <exe>` linking the fetched `libomp` | clang `-fopenmp` with LLVM libomp: UNVERIFIED on Windows in this task | `clang-cl /O2 /openmp:llvm /arch:AVX2` (UNVERIFIED); either way V13 and V9 must pass |
| Timer | `omp_get_wtime()` (§3.3) | STREAM rule (b) SOURCED; Windows resolution of `omp_get_wtime` UNVERIFIED | V13 (≥ 20 ticks) decides; if it fails, array size is raised (rule (b) is STREAM's own remedy) |
| NumPy / OpenBLAS | `py -m pip install -r experiments/requirements.txt` (PyPI wheel), `OPENBLAS_NUM_THREADS=6` | wheel bundling OpenBLAS: UNVERIFIED in this task | V12: `numpy.show_config()` must name OpenBLAS on both hosts; otherwise F1 is invalid until fixed |
| CPU, caches, cores | `Get-CimInstance Win32_Processor` properties `Name, NumberOfCores, NumberOfLogicalProcessors, L2CacheSize, L3CacheSize, MaxClockSpeed` | UNVERIFIED (Microsoft docs not opened) | `wmic cpu get ...` or `msinfo32 /report`; LLC used in rules is 8 MiB from HOSTS.md unless the query disagrees (then the query value, logged) |
| Memory | `Get-CimInstance Win32_PhysicalMemory` properties `Capacity, Speed, ConfiguredClockSpeed, DeviceLocator` (expect 2 modules) | UNVERIFIED | `msinfo32 /report`; author statement |
| Firmware, OS | `Get-CimInstance Win32_BIOS` property `SMBIOSBIOSVersion`; `Win32_OperatingSystem` properties `Caption, Version, BuildNumber` | UNVERIFIED | `systeminfo` |
| Topology for `mask_A` | `GetLogicalProcessorInformationEx(RelationProcessorCore)` via ctypes in `experiments/topology_win.py`: one logical CPU (lowest index) per core | UNVERIFIED | Sysinternals Coreinfo output pasted into the log; V11 must pass with the chosen mask |
| Placement | `llama-bench -C <mask_A> --cpu-strict 1` (SOURCED, §3.7) plus process affinity set by `experiments/launch.py` with `psutil.Process().cpu_affinity(cores)` (Windows supported: SOURCED psutil `docs/api.rst` "availability:: Linux, Windows, FreeBSD") | as stated | none; V11 is exact |
| Power source | `psutil.sensors_battery().power_plugged` must be `True` (availability includes Windows, SOURCED psutil docs) | SOURCED | human confirms in the session log |
| Power plan | `powercfg /getactivescheme` recorded; "High performance" (or the highest-performance mode offered) selected for the session | UNVERIFIED | Settings → Power mode "Best performance", recorded by the human |
| Disk | free space on the model drive via `psutil.disk_usage()` at session start and before each download | psutil cross-platform (UNVERIFIED for this field on Windows) | `Get-PSDrive` |
| Memory available, residency | `psutil.virtual_memory().available`; process working set `psutil.Process().memory_info().rss` ("On Windows maps to WorkingSetSize", SOURCED psutil `docs/api.rst`) | SOURCED | `Get-Process llama-bench | Select WorkingSet64` |
| Paging during a round (replaces Linux `pswpin`) | system counter `\Memory\Pages Input/sec` sampled each second over the round with `typeperf` | UNVERIFIED | if idle development-model rounds show non-zero background Pages Input (V10), the round check becomes "available memory ≥ 1.0 GiB at every 1 s sample" (the §3.5 margin), decided at validation before any scored run and logged |
| Temperature, clock | CPU temperature: no portable Windows source (psutil `sensors_temperatures` is "Linux, FreeBSD" only, SOURCED); try `MSAcpi_ThermalZoneTemperature` (root/wmi) | UNVERIFIED (often absent) | if no sensor: the §4.6 cool-down gate is replaced on Host A by a fixed 120 s idle wait before each round (JUDGEMENT: longer than a laptop's typical fan spin-down; the sentinel rule still detects drift), and `\Processor Information(_Total)\% Processor Performance` (UNVERIFIED) is logged per round as the throttling indicator |
| Background noise | before each session: Windows Update paused; no Microsoft Defender scan running (`Get-MpComputerStatus`, UNVERIFIED) and none scheduled in the session window; build and model folders added as Defender exclusions (`Add-MpPreference -ExclusionPath`, UNVERIFIED) while real-time protection stays on; OneDrive/cloud sync paused; all user programs closed | UNVERIFIED tool names | the human ticks each item in the session checklist `experiments/SESSION_A.md`; the sentinel rule covers what slips through |

---

## 4. Design and sample size

### 4.1 Factors and levels
| Factor | Levels | Role |
|---|---|---|
| Host | A (Ryzen 5 5500U, bare metal), B (Xeon VM, shared) | cross-machine contrast |
| Model size | Qwen3 0.6B, 1.7B, 4B | size contrast (not discriminating, see 4.3) |
| Quantisation | Q4_K_M (high dequant), Q8_0 (low dequant), F16 (none) | quantisation contrast |
| Depth | 0 (confirmatory); 1024 (exploratory, Q4) | KV term scope |
| Threads | T_h (confirmatory); sweep (exploratory, Q4) | — |

### 4.2 Predictors and how their inputs are computed (worked example)
**Bytes per token D** (computed by `analysis/bytes_per_token.py` from the GGUF tensor table via gguf-py at the pinned commit):
- W_read = Σ over tensors t of n_bytes(t), where n_bytes(t) = n_elements(t) / block_size(type) × type_size(type) (gguf-py
  `GGML_QUANT_SIZES`), except `token_embd.weight`: if a separate `output.weight` exists (untied), token_embd contributes one row
  (n_bytes / n_vocab); if not (tied embeddings, output uses token_embd), it contributes its full n_bytes. 1-D norm tensors count in full.
- KV(d̄) = n_layer × 2 × n_head_kv × head_dim × d̄ × s_kv, with s_kv = 2 bytes (f16 cache, `-ctk/-ctv f16`), and d̄ = depth + n_gen/2
  = 64 for the confirmatory runs (mean context length over a 128-token generation; JUDGEMENT, standard averaging). n_layer, n_head_kv
  and head_dim are read from the GGUF keys `<arch>.block_count`, `<arch>.attention.head_count_kv`, and `<arch>.attention.key_length`
  (or embedding_length / head_count when absent).
- **D = W_read + KV(d̄).**
- **Worked example (illustrative numbers, NOT Qwen3's; real values come from metadata):** a model with n_layer = 28, n_head_kv = 8,
  head_dim = 128 and W_read = 1.000 × 10⁹ bytes at d̄ = 64: KV = 28 × 2 × 8 × 128 × 64 × 2 = 7,340,032 bytes, so D = 1.00734 × 10⁹
  bytes; with B1 = 40 × 10⁹ B/s and η = 0.7 the predicted rate is 0.7 × 40 × 10⁹ / 1.00734 × 10⁹ = 27.8 tok/s. At depth 1024 the KV
  term becomes 28 × 2 × 8 × 128 × 1088 × 2 = 124.8 × 10⁶ bytes (12.5% of W_read), which is why depth 1024 is a useful scope probe.

**Active parameters P_active** (same script): Σ n_elements of every 2-D weight tensor multiplied per token: all `blk.*` attention and
FFN projection matrices plus the output matrix (`output.weight`, or `token_embd.weight` when tied). Excluded: an untied token_embd
(a gather, no multiply-adds) and 1-D tensors. P_active is identical across quantisations of one model. FLOPs per token = 2·P_active,
exactly as the question defines; attention-score FLOPs are excluded from the predictor (reported in Q4 only).

**Predictors**: bytes ŷ_B = η · B1_h / D; FLOPs ŷ_F = η′ · F1_h / (2 P_active) (primary), and ŷ_F2 with F2_h (robustness).

### 4.3 Calibration cell (G0 condition 4: "excluded calibration cell")
**Host A, Qwen3-1.7B Q8_0, depth 0, T_A = 6.** η = tok/s_cal × D_cal / B1_A; η′ = tok/s_cal × 2 P_active,cal / F1_A; η′₂ likewise with
F2_A. Computed once by `analysis/analyse.py` from that cell only, written to `results/frozen_constants.json`, and excluded from every APE, MAPE and Q1 statistic. It enters the
Q2 and Q3 ratio units like any other cell, because η and η′ cancel in every ratio (`analysis/POWER.md`, Unit and metric). Justification (JUDGEMENT): middle size and middle (low-dequant) format,
so neither extreme of the grid sets the constant; Host A is the bare-metal host with the lower noise. No other cell may influence
η or η′; refitting is forbidden (a quant- or host-dependent η is reported as a finding, §9).

### 4.4 Discriminating design
| Contrast (cells that test it) | Bytes predictor predicts | FLOPs predictor predicts | Discriminates? |
|---|---|---|---|
| C1. Quant pair Q4_K_M vs Q8_0, same model, same host (each size × host with both cells eligible; up to 6 pairs) | tok/s ratio = D_Q8_0 / D_Q4_K_M (at most 8.5/4.5 ≈ 1.9 from bits per weight; lower because Q4_K_M mixes in higher-bit tensors; exact value from metadata) | ratio = 1 (same P_active, same F) | **Yes**: predictions differ by well over the factor 1.5 that separates two ±20% bands (§4.5), unless Q4_K_M's mixed types push D_Q8_0/D_Q4_K_M below 1.5, which `cells.py` reports before any run. Also tests HDQ: a high-dequant format falling short of its byte ratio |
| C2. Quant pair Q8_0 vs F16, same model, same host (0.6B and 1.7B per host when eligible; up to 4 pairs) | ratio = D_F16 / D_Q8_0 (≈ 16/8.5 ≈ 1.9) | ratio = 1 | **Yes**, low-dequant vs no-dequant |
| C3. Same file on Host B vs Host A (files eligible on both hosts; expected 1.7B × 3, 4B × 2, 0.6B F16 if eligible: up to 6) | ratio = B1_B / B1_A | ratio = F_B / F_A | **Yes iff** the ratio of ratios ρ = (F_A/F_B)/(B_A/B_B) satisfies \|ln ρ\| ≥ ln 1.5 (§4.5); otherwise dropped |
| C4. Different sizes, same quant, same host | ∝ 1/D ≈ ∝ 1/P | ∝ 1/P | **No** (collinear up to a constant, per `.lab/gates/G0_novelty.md` design note). Used only inside MAPE, not as evidence for bytes over FLOPs |

Pair counts are upper bounds; actual pairs are fixed by `cells.py` from metadata before any run. Bits-per-weight values are from
gguf-py constants (§3.5); Q4_K_M's mixed tensor types make its exact D file-specific.

### 4.5 Rule for dropping the cross-machine test (G0 condition 4)
Compute, from the validation-phase host constants (B1, F1 measured after G1 and before any model run), **ρ = (F1_A / F1_B) / (B1_A /
B1_B)**. **The cross-machine-ratio test (Q3) is kept iff |ln ρ| ≥ ln 1.5, i.e. ρ ≥ 1.5 or ρ ≤ 1/1.5 = 0.667.** Otherwise it is
dropped: Q3 becomes descriptive, the paper states that the hosts cannot discriminate, and no cross-machine claim (for or against
bytes) is made.

Justification from the 20% threshold: both predictors are judged with a ±20% tolerance. A measured ratio can lie inside the band of
both predictions only if they are closer than (1 + 0.20)/(1 − 0.20) = 1.5. At ρ ≥ 1.5 no measured value can be "within 20%" of both, so
the test can separate them; below it the outcome could support both. The rule is fixed before any Host A host constant exists (Host
A's pilot probe was done 2026-11-05 after this rule was written: 5 runs instead of the 2 specified, run 1 excluded from the median as a cold-start outlier by a judgement made after seeing it, all five disclosed in `hardware/HOSTS.md`; the pilot used single-thread NumPy with 256 MiB arrays, so it is indicative only and is NOT the binding B1/F1; Host B's pilot is known and is irrelevant to a threshold on a ratio). The same
rule is applied to F2 separately: if ρ₂ fails, the F2 comparison in Q3 is dropped and this is reported. B2 (Triad) enters only V7.

Second drop condition (metadata only, before any model run): if `experiments/CELLS.csv` lists
fewer than 5 files eligible on both hosts, Q3 is dropped in the same way, because no exact one-sided 5% test can pass with fewer than
5 units (`analysis/POWER.md` S4). If it lists fewer than 5 Q2 pairs, this is reported before any model run: Q2 then cannot pass, the
positive claim is unreachable, and continuing requires a dated deviation.

### 4.6 Repetitions, randomisation and blocking (signed: `analysis/POWER.md`, 2026-11-05)
- **Unit**: cell. **Round**: one fresh `llama-bench` process for the cell (warm-up + 5 timed repetitions of tg128); round value = mean
  of the 5 repetitions. **Rounds per cell: 5.** Cell value = mean of round values.
- **Precision target** (signed in `analysis/POWER.md`): h = t(0.975, n−1) · s / √n over the n round values, h ≤ 2.0% of the cell
  mean. If after 5 rounds a cell misses it, 3 more rounds are added together (one look; max 8), a rule that uses only the cell's
  variance, never the predictor error; a cell still missing it is flagged "imprecise", scored, and reported.
- **Calibration cell**: 10 rounds, fixed (no extension rule), because its noise enters every prediction (`analysis/POWER.md` S3).
- **Host B (all files fit its 28 GB free disk)**: rounds are interleaved: round r runs every eligible cell once in a random order
  (permutation from `numpy.random.default_rng(20261105 + r)`), so drift and neighbour load are spread over cells.
- **Host A (disk forces one file at a time)**: blocked by file; file order is a random permutation (seed 20261105); within a file
  the 5 rounds run consecutively. A **sentinel** (development model, kept on disk throughout, 1 round) runs at session start and after
  every file; if a sentinel deviates by > 5% from the session's first sentinel, the preceding file's block is flagged and re-run at the
  end of the session (JUDGEMENT: 5% is a quarter of the MAPE threshold).
- **Thermal and load state** recorded before and after every round. Host B (Linux): CPU temperatures (`/sys/class/hwmon`) if
  visible, per-core MHz, 1-min load average, MemAvailable, `pswpin` and steal time from `/proc/stat` and `/proc/vmstat`. Host A
  (Windows, §3.8): temperature if a sensor exists, `% Processor Performance`, CPU utilisation (`psutil.cpu_percent`), available memory,
  Pages Input, power source; mains power, lid open, no user programs, power plan per §3.8. Rounds start only when the hottest sensor is within 5 °C of the idle baseline taken at session start (Host A without a sensor: §3.8 fallback)
  (max wait 300 s, then start and flag). Host B: rounds start only when 1-min load average < 0.3.
  Host A (Windows has no load average): rounds start only when system CPU utilisation over the preceding 5 s is below 5% (JUDGEMENT:
  Windows equivalent of Host B's idle gate; one busy logical CPU of 12 is 8%).
- **Exploratory Q4 runs** (thread sweep T ∈ {1, 2, 4, 6} on Host A and {1, 2} on Host B for Qwen3-1.7B Q4_K_M and Q8_0; depth 1024
  for the Qwen3-1.7B files on both hosts; ineligible cache-regime cells on Host B) run only after all confirmatory rounds of the
  session, 3 rounds each, order seed 20261107.

---

## 5. Analysis plan (signed: `analysis/POWER.md`, 2026-11-05)

### 5.1 Common
- APE per cell c: |ŷ_c − y_c| / y_c, with y_c the cell value (§4.6). All computations in `analysis/analyse.py`, deterministic.
- Bootstrap: 10,000 resamples, percentile intervals, seed 20261108, resampling the stated unit with replacement.
- Secondary Q1 metric (reported, not decisive): per-host mean |ln(ŷ/y)|. Ratio-test p-values:
exact one-sided sign-flip test over all 2^n sign vectors of the unit Δ values. Q2 sensitivity: cluster bootstrap over (host, size);
pairs with R_B < 1.5 removed. Power and precision basis: `analysis/power.py`.

### 5.2 Q1 (MAPE)
- Per host h: MAPE_h = mean APE over that host's completed eligible evaluation cells (Host A excludes the calibration cell).
  Decision on the point estimate vs 20.0% (the question's wording). Reported with a 95% bootstrap CI over cells.
- Threshold justification (20%): Qiu et al. report 11.6–36.0% held-out MAPE with η fitted per host and quantisation on GPU/Metal, and
  41.7–58.0% for their unfitted baseline [SOURCED via `.lab/gates/G0_novelty.md` lines 13, 20]; Li and Lu report the best CPU runtimes
  use 72–78% of node bandwidth [same file, line 69], so one constant is physically plausible. 20% is stricter than half of Qiu's
  fitted range and is the G0-approved number.
- Secondary (reported, not decisive): FLOPs-predictor MAPE per host (F1 and F2); MAPE with B2 in place of B1.
- Confirmation set (after G2): the same statistic per host over confirmation cells; same 20.0% rule.

### 5.3 Q2 (quantisation-ratio test)
- Units: quantisation pairs (C1, C2) per (host, size) with both cells completed and eligible. For a pair (lower-bit a, higher-bit b):
  R = y_a / y_b; R_B = D_b / D_a; R_F = 1. Errors e_B = |ln(R / R_B)|, e_F = |ln R|; Δq = e_F − e_B.
- Decision: bytes beats FLOPs iff mean Δq > 0, the exact one-sided sign-flip p ≤ 0.05, and the one-sided
95% percentile-bootstrap lower bound (resampling pairs) > 0. FLOPs not worse (refutation) iff mean Δq ≤ 0. Otherwise inconclusive
(null); with fewer than 5 pairs a pass is impossible.
  Paired by construction. η cancels.

### 5.4 Q3 (cross-machine-ratio test; only if kept by §4.5)
- Units: files completed and eligible on both hosts. R = y_B / y_A; R_B = B1_B / B1_A; R_F = F1_B / F1_A. e_B, e_F, Δh as in 5.3,
  same decision rule. Robustness: repeated with F2 (if ρ₂ passes) and with B2; if bytes loses against F2 or with B2 the paper must say
  so (claim template T-narrow, §9), though only the F1/B1 comparison is the refutation test. A V7 failure (§6) adds the "benchmark-dependent" label to the Q3 outcome.
Scope: R_B and R_F are one constant pair for all files; files replicate over models, not
machines, so a Q3 result is stated for these two hosts only.

### 5.5 Multiplicity
The positive claim requires Q1 on both hosts **and** Q2 **and** Q3 (when kept): an intersection-union test, so each component is
tested at its own one-sided 5% level without correction and the family-wise false-positive rate for the joint claim stays ≤ 5%.
Robustness variants (F2, B2) are not separate confirmatory tests. Q4 has no tests.
The refutation side (mean Δ ≤ 0; MAPE > 20%) is a union of point rules without α control; its
rate under the bytes law is given in `analysis/POWER.md` (S5, S6).

### 5.6 Exploratory (labelled exploratory in the paper)
Per-format efficiency η_q = y·D/B1 by format and host (the Director's dequantisation risk: llama.cpp issue 25976, `lit/na2024_check.md`
line 31); thread-scaling curves; depth-1024 APE (tests the KV term); cache-regime cells on Host B; attention-FLOP share; FLOPs
predictor with attention FLOPs included. None of these can change a Q1-Q3 verdict.

### 5.7 Exclusions, failures, crashes, timeouts (decided now)
- A round is **excluded and repeated once** (at the end of the session) if: paging occurred during it (Host B: `pswpin` increased; Host A: the §3.8 paging check failed) (not DRAM-resident);
  Host B steal time > 5% of the round's CPU time (JUDGEMENT: caps stolen-time bias at a quarter of the MAPE threshold); Host A
  on battery (`power_plugged` false at any sample); or a sentinel flag (§4.6). A repeated round failing again is kept and flagged; the cell is reported with the flag.
- A **crash** (non-zero exit, OOM kill) or **timeout** (a round exceeding 30 min, then killed) is logged and the round retried once.
  Two failures make the cell **failed**: reported in every table as failed, excluded from MAPE and ratio pairs.
- **Completeness rule**: if fewer than 75% of a host's planned eligible evaluation cells complete, Q1 for that host is "not
  evaluable" and the outcome is null/partial, never positive. Failures can therefore never help the positive claim.
- A repeated round replaces the excluded round and counts toward the round total. A sentinel
re-run block replaces the flagged block if its own bracketing sentinels are within 5%; otherwise the block with the smaller sentinel
deviation is scored and flagged. Completeness threshold: ceil(0.75 × planned eligible evaluation cells). If the calibration cell
fails, no substitute is chosen: Q1 is not evaluable on either host (null); Q2 and Q3 proceed.
- No other exclusions. Outliers are not removed. Every planned cell appears in `results/` and the supplementary table.

---

## 6. Validation plan (all must pass before any scored run; results in `results/validation/`)
| ID | Check | Tolerance (fixed now) | Justification |
|---|---|---|---|
| V1 | `git rev-parse HEAD` of the llama.cpp tree equals `3259ab6e…` on both hosts | exact | pinning |
| V2 | CPU-only: `llama-bench --list-devices` lists only CPU; system-info line shows no CUDA/Vulkan/HIP/SYCL/OpenCL/BLAS | exact | question requires no GPU/iGPU offload |
| V3 | SHA-256 of every model file equals the value in `experiments/MODELS.csv`; identical file ⇒ identical hash on both hosts | exact | G0 condition 4 |
| V4 | D computation: on the development model, script n_bytes per tensor equals gguf-py's tensor `n_bytes` for every tensor; and file size − Σ all tensor bytes ≤ 1% of file size | exact; ≤ 1% | tensor table vs file (remaining bytes are header, metadata, alignment) |
| V5 | DRAM plateau: B1 at 4 × LLC vs 8 × LLC per host | ≤ 5% difference, else LLC multiple → 8 (§3.5) | detects cache retention of a streaming pattern (relevant to Host B's 260 MiB L3) |
| V6 | B1 plausibility, Host A | 0.50 × 51.2 ≤ B1_A ≤ 51.2 GB/s | upper: theoretical peak (physical bound); lower: JUDGEMENT, below half of dual-channel peak indicates a misconfiguration (thread placement, single-channel memory) |
| V7 | Two bandwidth benchmarks agree on the host ratio: (B1_A/B1_B) vs (B2_A/B2_B) | within 15% | if they disagree more, Q3 is still decided by the B1/F1 test of §5.4 alone; B2 is not a second test. Both B1 and B2 results are reported, and the Q3 outcome, whether confirmation or refutation, is labelled "benchmark-dependent" and no cross-machine claim is made in either direction. V7 is evaluated on the validation-phase constants before any model run, so the label cannot be chosen after the Q3 result is seen (decided by the Director after a statistician/red-team debate, 2026-11-05) |
| V8 | Repeatability, development model, tg128, 5 rounds per host | between-round CV ≤ 1.5% | gives P(target met by 8 rounds) = 0.989 (`analysis/POWER.md` Table R); otherwise find the noise source first |
| V9 | Host constants stable: B1, B2, F1 over 5 process runs | B1: CV ≤ 1.0%; B2, F1: CV ≤ 3% | constants enter every prediction |
| V10 | Residency: resident memory after load ≥ 0.95 × file size with `-lm none` on the development model (Host B: RSS; Host A: working set, `memory_info().rss` = WorkingSetSize); no paging during a round (Host B: `pswpin` delta = 0; Host A: `\Memory\Pages Input/sec` = 0 at every sample, or the §3.8 fallback) | as stated | DRAM-resident and no swap |
| V11 | Thread placement: the llama-bench and benchmark processes' affinity matches `mask_h` (Host B: `taskset -p`; Host A: `psutil.Process(pid).cpu_affinity()` sampled during the run) | exact | T_h is a fixed factor |
| V12 | F1 library: `numpy.show_config()` reports OpenBLAS on both hosts; NumPy version equals the pinned one | exact | F1 must be the same quantity on both hosts (reference BLAS would understate F) |
| V13 | STREAM timing: every B1/B2 run reports a timing calibration of ≥ 20 clock ticks | ≥ 20 ticks | STREAM rule (b), SOURCED stream.c lines 70-71 |
| V14 | Build state: `GGML_OPENMP_ENABLED` in the CMake cache is the same on both hosts (ON unless the §3.8 OpenMP fallback applied); Host A system-info shows AVX2 and no AVX-512 | exact | threading model and ISA as specified |

A failed check blocks scored runs on that host until fixed; the fix is logged as a deviation if it changes anything in §3.

---

## 7. Threats to validity
**Internal.**
- *Quantisation-dependent efficiency* (Director note 2026-11-05; llama.cpp issue 25976 reports Arm quantised decode at about 30–63%
  of STREAM, "compute-bound, not memory-bound", `lit/na2024_check.md` line 31). On x86, Q4_K_M dequantisation may make η lower for
  Q4_K_M than Q8_0. Mitigation: C1 contains a high- and a low-dequant format; η_q reported per format (Q4); no refit. Limitation
  sentence if seen: "a single η does not hold across formats on host h; the bytes law is format-conditional there."
- *Cache residency on Host B* (260 MiB L3). Mitigation: 4 × LLC eligibility, V5 plateau check; residual risk that adaptive LLC
  replacement retains a fraction of weights (at 4 × LLC at most a quarter of W_read). Limitation stated if Host B errors are positive
  and largest for the smallest eligible files.
- *Virtualisation noise and shared tenancy on Host B*: steal-time exclusion, interleaving, load gate; residual: undisclosed host
  frequency and memory configuration (UNVERIFIED); labelled "shared virtualised host" everywhere.
- *Drift and thermal throttling on Host A (15 W laptop)*: sentinel runs, cool-down gate, temperature logging.
- *Different OS and compiler between hosts* (Host A Windows + clang, Host B Linux + gcc): the scheduler, timer and compiler
  differ, so a cross-host difference may be partly OS/toolchain rather than hardware. Mitigation: identical source, options, timer,
  NumPy/OpenBLAS version and placement rule; V12-V14. Limitation sentence: "Host differences include operating system and compiler,
  not only hardware."
- *Order effects*: randomised order (Host B interleaved; Host A file-blocked with sentinel).
- *Measurement error in D*: V4; KV averaging over d̄ is an approximation (KV ≈ 0.7% of D in the worked example at depth 0).
- *F1 as FLOPs ceiling*: NumPy/OpenBLAS may not represent llama.cpp's kernels; mitigated by F2 (runtime-native).
**External.** Two hosts, one x86 laptop and one virtualised server slice; one model family (Qwen3); one runtime commit; batch 1.
Limitation sentence: "Results are for two x86 CPU hosts and one dense model family; they do not establish the law for ARM, other
runtimes, MoE models, or batched serving."
**Construct.** tok/s from llama-bench excludes tokenisation and sampling (SOURCED); "decode speed" here means llama-bench tg128.
B1 measures read bandwidth with a simple reduction, which may exceed what a mixed GEMV access pattern can reach; η absorbs a
constant gap, but not a host-dependent one (that is exactly what Q1 tests).
**Conclusion.** Few units: up to ~10 quant pairs and ~6 cross-host files; bootstrap intervals over so few units are coarse
(quantified in `analysis/POWER.md`: no exact
5% test passes with fewer than 5 units; Q3 power 0.297-0.893 at 5 files and ρ = 1.5 under the assumed heterogeneity). Multiplicity handled by intersection-union (§5.5). The 20% decision uses the point
MAPE as the question states; its CI is always reported.
**What we will not be able to claim**: generality beyond two hosts; any causal mechanism for a failure (only the regime); anything
about prefill, long context beyond depth 1024, or energy.

---

## 8. Stopping rules, budget and safety
- **Compute/time budget**: Host B: ≤ 12 h wall time for validation + confirmatory + exploratory runs (JUDGEMENT; cells are seconds to
  minutes each). Host A: ≤ 3 human sessions of ≤ 3 h each, including downloads (one file at a time). Money: 0 (no paid compute).
  Agents in P1: 2 instances (protocol-architect, statistician) of the class limit 12 (`.lab/BUDGET.md`). Overrun > 20% raises AMBER.
- **Downloads**: grid ≈ 14.3 GB for the 1.7B and 4B files (repo page sizes above) plus the 0.6B files (sizes UNVERIFIED); held-out files only after G2.
- **On crash**: §5.7 rules; a host-level failure (machine unusable) stops that host; the remaining data are analysed under the
  completeness rule; nothing is re-planned without a dated deviation.
- **Early stopping**: only for safety, budget exhaustion, a failed validation check, or a RED alert. Never for good (or bad) results.
  No analysis of evaluation cells before all confirmatory rounds on both hosts are complete (the analysis script refuses to compute
  MAPE or ratio tests until `CELLS.csv` shows every planned cell as done, failed or DNF).
- **Host A (Windows) session controls**: the §3.8 background-noise checklist (Windows Update paused, no Defender scan in the
  window, Defender real-time protection left on with folder exclusions only, sync paused, user programs closed), power plan per §3.8,
  mains power, WSL not running (`wsl --shutdown` before the session; UNVERIFIED command, fallback: confirm no `vmmem` process). Security
  settings are restored at session end (Update un-paused, exclusions removed); never disable Defender.
- **Hardware safety**: laptop on a hard surface with vents clear, mains power; stop the session if any CPU sensor reports ≥ 90 °C or
  the OS logs thermal throttling (JUDGEMENT; normal operation, no electrical modification).
- **Dual use**: none identified (performance measurement of public open-weight models). **Licences**: models Apache-2.0 (all four read 2026-11-05, §3.5); llama.cpp MIT [SOURCED: `LICENSE` at commit `3259ab6e…`, read by the Director 2026-11-05: "MIT License", "Copyright (c) 2023-2026 The ggml authors"];
  STREAM under its own licence: B1 is labelled a STREAM variant, B2 results follow STREAM run rules or are labelled. No model
  weights are redistributed; `experiments/MODELS.csv` gives repo, revision and hash.
- **No secrets or personal data** in any file (no serial numbers, no user names in logs).

---

## 9. Reporting
- **Validation level for the abstract**: "bench measurement on real hardware (two CPU hosts, one virtualised)". No simulation.
- **To `paper/numbers.tex`** (generated by `analysis/`, never typed): B1, B2, F1, F2 per host; ρ and ρ₂ and the drop decision; η, η′;
  per-host MAPE (bytes, FLOPs F1, F2) with CIs; mean Δq and Δh with CIs; cell counts (planned, eligible, completed, failed, DNF);
  confirmation-set MAPE per host; llama.cpp commit; number of rounds.
- **Figures (CAL 4-page budget)**: Fig. 1: predicted vs measured tok/s (log-log), both predictors, both hosts, ±20% band, calibration
  cell marked. Fig. 2: ratio tests: measured vs predicted ratios for C1/C2 (left) and C3 (right). Table 1: host constants and drop
  decision. Per-cell table in the supplementary repository.
- **Claim templates** (the paper may use only the one matching the outcome; numbers are macros):
  - **T-pos**: "On two CPU hosts, a bandwidth predictor with one constant frozen on one laptop cell predicted CPU-only llama.cpp decode
    speed within \MapeA\ and \MapeB\ MAPE (threshold 20%) and explained quantisation and cross-machine speed ratios better than an
    equally constrained FLOPs predictor."
  - **T-pos-noQ3** (test dropped): as T-pos without the cross-machine clause, plus: "The two hosts' bandwidth and FLOP/s ratios differed
    by less than the pre-registered factor 1.5, so the cross-machine comparison was uninformative and no claim is made about it."
  - **T-neg-MAPE**: "A single frozen efficiency constant did not transfer: MAPE on host \HostX\ was \MapeX\ (threshold 20%)." followed by
    the regime analysis, labelled exploratory.
  - **T-neg-ratio**: "The FLOPs predictor was not worse than the bytes predictor on the \TestName\ test (mean difference \Delta, 95% CI
    \CI); the bytes-per-token law is refuted for this test on these hosts."
  - **T-narrow (quantisation-dependent η)**: "Efficiency depended on the quantisation format (η for Q4_K_M was \EtaRatio\ of Q8_0's on
    host \HostX\); the bytes law holds only conditional on format there." A format-dependent η is reported as this narrowed claim and is
    never silently refitted; any per-format refit appears only as a labelled exploratory analysis.
  - **T-null**: "The test of \TestName\ was inconclusive (point estimate favours bytes, CI includes zero)."
  - **T-imprecise**: if a MAPE CI crosses 20% while the point passes: "within the pre-registered threshold on the point estimate; the
    interval includes values above it."
- AI-use disclosure in every version (G0 condition 5).

---

## 10. Review status (to be resolved before G1)
- Statistician: signed in `analysis/POWER.md` (2026-11-05), sections 4-5
approved with edits E1-E13.
- §6 tightening (E10: V8 between-round CV ≤ 1.5%, V9 B1 CV ≤ 1.0%): feasibility reviewed and accepted by the Director, 2026-11-05
  (Host B pilot spread under 1%, `hardware/HOSTS.md`; Host A is bare metal).
- G0 condition 1 (Na et al., IISWC 2024; LIMINAL): done. `lit/na2024_check.md`: DOES NOT ANSWER; Director-confirmed 2026-11-05. Confidence moderate: based on summariser reads of the open NSF PAR author manuscript (https://par.nsf.gov/servlets/purl/10576248, a file download that the Browser pane did not open) and slides, not a verbatim full read. Accepted on that basis by the Director under the author's standing delegation (2026-11-05); the paper must state this limit, and a full read by the author before G3 is recommended.
- `heldout/README.md`: written by the Director from Appendix H (identical copy; the guard that blocked it was fixed in plugin v0.2.1).
- Remaining open items before G1:
  (1) Host A probe JSON files: DONE 2026-11-05 (5 runs, native Windows, mains; `results/pilot/host_laptop_run1..5.json`; see `hardware/HOSTS.md`;
      pilot only, binding constants are measured after G1);
  (2) Host A operating system from the human: RESOLVED 2026-11-05: native Windows for all Host A scored, host-constant and validation
      measurements; WSL excluded (`.lab/QUESTION.md`; §3.1, §3.8). Host A disk: 13.4 GB free on the Windows drive (author-stated), enough
      for the grid's largest Host A file (Qwen3-4B Q8_0, 4.28 GB) plus the development model and build; held-out cell HA4 (≥ 12 GB rule,
      Appendix H) runs only if free space measured at that session's start is ≥ 12 GB;
  (3) licences and quant availability for Qwen3-0.6B and SmolLM2-360M: DONE 2026-11-05 (both apache-2.0; Qwen3-0.6B repo has no Q4_K_M, made with
      `llama-quantize` per §3.5);
  (4) llama.cpp licence read;
  (5) hardware/experiment feasibility sign-off of §3, §6, §8 (Director will do this in a technical note).

---

## Appendix H. Held-out confirmation set (definition only; authoritative copy)
Purpose: one-shot confirmation of Q1 (per-host bytes-predictor MAPE ≤ 20%) on cells nobody has downloaded, run or analysed during
development. η and η′ are NOT recomputed (constants from the calibration cell, `results/frozen_constants.json`). Two kinds of novelty:
a quantisation level never used in the grid (Q6_K) and a model never used (SmolLM2-1.7B, a different model family from the grid's Qwen3). Wording limit (Director decision 2026-11-05, after the charter steward's flag): the development model is SmolLM2-360M, so the Llama-type architecture is not unseen; the novelty claimed is the model, its size and its quantisation level, not a new architecture.

| ID | Host | Model file | How obtained (after G2 only) | Condition |
|---|---|---|---|---|
| HA1 | A | Qwen3-1.7B Q6_K | `llama-quantize <ggml-org Qwen3-1.7B F16 GGUF> <out> Q6_K` at commit `3259ab6e5dd86fad1931962d784702cb53c7877b`, no imatrix, default options | always |
| HA2 | A | Qwen3-0.6B Q6_K | same recipe from the ggml-org Qwen3-0.6B F16 GGUF | always (Host A LLC rule passes) |
| HA3 | A | SmolLM2-1.7B-Instruct `smollm2-1.7b-instruct-q4_k_m.gguf` | `huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct-GGUF` (SOURCED 2026-11-05: "License: apache-2.0", 1.06 GB) | always |
| HA4 | A | Qwen3-4B Q6_K | same recipe from the ggml-org Qwen3-4B F16 GGUF (8.05 GB download) | only if Host A free disk ≥ 12 GB, recorded before the session (resource rule, never an outcome rule) |
| HB1 | B | Qwen3-1.7B Q6_K | as HA1 | always |
| HB2 | B | Qwen3-4B Q6_K | as HA4 | always (~28 GB free on Host B) |
| HB3 | B | Qwen3-0.6B Q6_K | as HA2 | only if eligible under §3.5; else exploratory |
| HB4 | B | SmolLM2-1.7B-Instruct q4_k_m | as HA3 | only if eligible under §3.5 (1.06 GB file is expected to fall just below Host B's 1040 MiB threshold; UNVERIFIED until computed); else exploratory |

- Run parameters exactly §3.7; rounds and precision rule §4.6; exclusions §5.7. Same host constants as the evaluation runs; if a host's
  hardware or OS changed in between, that host's confirmation is invalid and reported as such (no re-measurement to rescue it).
- Order: permutation of the applicable IDs per host from `numpy.random.default_rng(20261106)`; Host B interleaved by round; Host A
  blocked by file with sentinels.
- Hashes: SHA-256 in `heldout/MODELS.csv` (schema of `experiments/MODELS.csv`) at production/download time, after G2. Q6_K files made on
  both hosts from the same F16 input are expected to be byte-identical; a mismatch is reported and each host uses its own file.
- Decision: per-host MAPE over completed eligible confirmation cells ≤ 20.0% (point estimate) with the §5.7 completeness rule; a host
  with fewer than 2 completed eligible confirmation cells is "confirmation not evaluable", and the paper makes no confirmed-transfer
  claim for that host.
- Access: nothing produced, downloaded or opened before G2 approval; run once; retries only per §5.7, logged; analysed with
  `analysis/analyse.py` as committed at G2, unchanged.

## Deviations
<!-- YYYY-MM-DD: what changed, why, which results it affects. Append only. -->
- 2026-11-06 (Host A build toolchain, P2; affects the Host A build only, no scored run exists yet): the Visual Studio Build Tools 2022 already on the laptop was 17.6.5 with clang 15.0.1, which cannot satisfy §3.8 (`GGML_OPENMP_FETCH` requires clang 20.x). Added standalone LLVM 20.1.8 (`LLVM-20.1.8-win64.exe`, 367.8 MB, SHA-256 `3197846a2b19063687dd56e93e34cd941e3548d907f23a6131571321bdf9fe7b`, matches the digest on the official llvm/llvm-project release `llvmorg-20.1.8`), installed silently to `C:\Program Files\LLVM`, not on the system PATH. It is placed first on PATH only inside the build run. This is the "install LLVM/clang 20.x and point the toolchain at it" fallback of §3.8.
- 2026-11-07 (Host A build toolchain, P2; affects the Host A build only): the first build with clang 20.1.8 against the old MSVC 14.36 headers failed with 5 identical errors at `functional:1120` (`reinterpret_cast ... casts away qualifiers`, via `std::function::target` in `common/jinja/value.h:730`). Updated Visual Studio Build Tools 2022 from 17.6.5 to 17.14.37827.9 (MSVC 14.44.35207, cmake 3.31.6, VS-bundled clang 19.1.5, which is not used for the build). After the update the Windows SDK libraries were missing, so the Windows 11 SDK 10.0.22621.0 was added through the VS installer (component `Microsoft.VisualStudio.Component.Windows11SDK.22621`).
- 2026-11-07 (Host A build procedure, P2; affects the Host A build only): built from a `vcvars64.bat` developer environment with `LIB` and `INCLUDE` extended by hand with the Windows SDK `um` x64 library path and the `um`, `shared` and `winrt` include paths (vcvars did not set them; this is the `set LIB=` step of llama.cpp `docs/build.md`, applied with the paths that exist on the laptop). llama.cpp at commit `3259ab6e5dd86fad1931962d784702cb53c7877b` (verified `HEAD`), cloned with `git fetch --depth 1` of that commit to `C:\Users\Clement Nana Aidoo\llama.cpp-b12129`. Command exactly as §3.8: `cmake --preset x64-windows-llvm-release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=ON -DGGML_BLAS=OFF -DGGML_OPENMP=ON -DGGML_OPENMP_FETCH=ON -DGGML_CPU_REPACK=ON -DGGML_CUDA=OFF -DGGML_VULKAN=OFF -DGGML_HIP=OFF -DGGML_SYCL=OFF -DGGML_OPENCL=OFF -DGGML_ZENDNN=OFF -DGGML_BACKEND_DL=OFF`, then `cmake --build build-x64-windows-llvm-release` (458/458 steps). Result recorded for V14: `GGML_OPENMP_ENABLED=ON` in the CMake cache, `libomp.dll` fetched, `llama-cli --version` reports "0.9.0-dev (build 1, commit 3259ab6), built with Clang 20.1.8 for Windows x86_64". AVX2 / no-AVX-512 from the system-info line is NOT yet checked (needs a model file).
- 2026-11-07 (Host A bandwidth tools, P2; affects the Host A B1/B2 build only): V14 AVX2 / no-AVX-512 from the llama.cpp system-info line: PASSED (AVX2 present, no AVX-512). B1 (`experiments/bw/stream_read.c`): the first Sum kernel (`s += a[j]` with an OpenMP reduction) is one serial floating-point add chain without fast-math, so it was latency-bound (about 1 GB/s per thread, scaling linearly with threads) and not a memory-bandwidth measurement; no result from it is recorded. The kernel now keeps independent partial sums per thread (four 256-bit AVX2 accumulators when `__AVX2__` is defined, else eight scalar ones), still a read-only sum with the same timer (`omp_get_wtime()`), NTIMES = 20 and reporting rule. B2 (`stream_b2.c`, generated by `experiments/bw/make_b2.py` from the pinned `stream.c`): the Windows build needs a one-line `unistd.h` shim (`typedef __int64 ssize_t;`, in `bw-bin/shim`) and no other source change. Both are built with `clang -O3 -march=native -fopenmp` (LLVM 20.1.8). Host B uses the same `stream_read.c`.
- 2026-11-07 (Host A bandwidth validation, P2; amendment approved by the author in chat, transcribed by Claude): Host A measured B1 = 13.5 to 14.6 GB/s (32 MiB array, four quiet runs of 5 process runs each; V5 plateau passed in two of them) and B2 = 7.8 to 8.2 GB/s, with dual-channel DDR4-3200 verified installed (`Win32_PhysicalMemory`, channels A and B, 3200 MT/s). B1 is about 27% of the 51.2 GB/s theoretical peak, below the V6 floor of 0.50 x 51.2. The V6 floor is a JUDGEMENT value, and the measurement shows no thread-placement or single-channel fault (V11 passes, memory is dual channel). Amendment, Host A only: (1) V6 is reported and not gated; the upper bound (B1_A <= 51.2 GB/s) still gates. (2) V9 for Host A is B1 CV <= 2% and B2 CV <= 6% over the 5 process runs, because the laptop is never fully idle; V5 and every other check are unchanged. (3) B1_A and B2_A are the medians of the 5 process runs of one final scored session run under these rules, and that session is recorded whether or not it is the best one. (4) Any result that depends on Host A's absolute bandwidth is labelled as a Host A result in the paper. Host B is unchanged.
- 2026-11-07 (Host A bandwidth validation, second amendment, P2; approved by the author in chat, transcribed by Claude; supersedes points (2) and (3) of the amendment above, nothing else): two scored sessions of 5 process runs each failed V9 and V5 although the level was stable (B1 13.7 to 14.6 GB/s at 32 MiB, B2 7.9 to 8.1 GB/s): attempt 1 had B1 CV 27.8% (two of five 32 MiB runs fell to 8.9 and 6.4 GB/s in a background burst), attempt 2 had V5 12.7% and B1 CV 6.4%. Neither session was recorded as constants. Rule from now on, Host A only: each item (B1 at 32 MiB, B1 at 64 MiB, B2) is run 15 times; the reported value and the V5 plateau use the median of all 15; V9 uses the CV of the middle 11 runs (the 2 lowest and 2 highest removed), limits B1 <= 2% and B2 <= 6%. All 15 runs are stored in the results file. B1_A and B2_A are the medians of the 15 runs of one final scored session that passes the gates; every scored session run under this rule is listed in the results file notes, passing or not.
- 2026-11-07 (Host A bandwidth validation, third amendment, P2; approved by the author in chat, transcribed by Claude; supersedes only which array size defines B1_A and carries V9 for B1): three scored sessions on Host A had a stable level (B1 13.2 to 14.6 GB/s, B2 7.9 to 8.1 GB/s) but the B1 spread at 32 MiB stayed above the V9 limit (5.2% over the middle 11 of 15 runs in the third session), while the 64 MiB array (8 x LLC, further into the plateau) had 1.9% in the same session. None of the three sessions was recorded as constants. Rule from now on, Host A only: B1_A is the median of the 15 runs of B1 at 64 MiB; the V9 B1 CV (limit 2%, middle 11 of 15) and the V6 upper bound are applied to that 64 MiB series; B1 at 32 MiB is still run and enters only V5 (median of 15 against the 64 MiB median, within 5%) and is reported. B2 and every other rule of the two earlier amendments stand. B1_A and B2_A come from one final scored session that passes the gates; the sessions run under this rule are listed in the results file notes, passing or not.
- 2026-11-07 (Host A bandwidth constants, fourth entry, P2; approved by the author in chat, transcribed by Claude: "1 but if do not work 2"): after the three amendments above, six scored sessions on Host A did not pass the Host A V5/V9 gates (B1 64 MiB medians 12.2 to 14.1 GB/s, B2 medians 7.9 to 8.1 GB/s; the last session ran with the laptop quiet, plugged in, Best performance, about 10% non-benchmark CPU, and gave V5 6.1% and B1 64 MiB CV 6.8% against limits of 5% and 2%; B2 CV 1.3% passed; V6 upper bound, V11, V13 and checksums passed in all sessions). Decision: the constants are taken from that last session (15 runs per item, the most recent and the quietest, not selected for its values): B1_A = 13.667 GB/s (median of 15 runs at 64 MiB), B2_A = 8.132 GB/s (median of 15 runs). V5 and V9 are recorded as FAILED, not waived: the file `results/hosts/hostA_bw.json` carries `"v5_v9_status": "failed_accepted_by_author"` and lists all sessions. V6 lower bound (0.50 x 51.2) is also not met (B1_A is 26.7% of peak) and is reported under the first amendment. Consequence: all Host A results that depend on absolute bandwidth are labelled in the paper as measured on a shared-use laptop with a B1 run-to-run spread of up to 7%, and the Host A uncertainty on B1_A is propagated into eta (analysis/). The D5 grid is not blocked by V5/V9 on this ground; V1 to V14 other than V5, V6 (lower bound) and V9 must still pass.
- 2026-11-08 (Host A constants, fifth entry, P2; approved by the author in chat, transcribed by Claude; supersedes the 2026-11-07 fourth entry's constants and its acceptance of failed V5/V9, nothing else): the SmolLM2-360M tg128 rounds gave 14.9 tok/s (between-round CV 11.1%, V8 fail) when started from inside the Claude app and 20.6 tok/s (CV 0.98%, V8 pass) from a plain Command Prompt with the app closed, so the app's CPU and memory use depressed and destabilised every Host A measurement taken beside it. Host A bandwidth and F1 were re-measured once in the quiet state (15 runs per item for B1 and B2, 5 process runs for F1, plugged in): B1_A = 15.838 GB/s (median of 15 runs at 64 MiB), B2_A = 8.682 GB/s, F1_A = 52.07 GFLOP/s; V5 2.77%, V9 B1 1.36% (limit 2%), V9 B2 0.43% (limit 6%), V11, V12, V13 and checksums pass. V6 lower bound is not met (B1_A is 31% of the 51.2 GB/s peak) and stays reported, not gated, under the 2026-11-07 first amendment; against the original V9 limit (B1 1.0%) B1 would still fail, so the 2026-11-07 amended V9 limits stay in force. These values replace B1_A 13.667, B2_A 8.132 and F1_A 37.29 in `results/hosts/` (the old values are listed in the file notes). Rule from now on, Host A: every scored session (validation, sentinel, calibration, grid) is run from a plain Command Prompt with the Claude app and all other user programs closed, charger connected, and launched by a batch file in `hostA-downloads/`; Claude reads the output files afterwards. F2 (pp512 = 11.02 tok/s) and V8 were already measured in that state and stand.
- 2026-11-08 (Host A paging check, P2; applies the §3.8 fallback as the protocol prescribes, before any scored sentinel or calibration round): `\Memory\Pages Input/sec` read 87.9 and 17.0 on the idle laptop (2 s test with `typeperf`), so the round check for Host A is "available memory >= 1.0 GiB at every 1 s sample and mains power throughout"; Pages Input is still sampled each second and stored with every round, but does not flag a round. Sentinel and calibration rounds use the full §3.7 flag set (`-C 0x555 --cpu-strict 1 -ngl 0 -fa off -ctk f16 -ctv f16 -lm none --repack 1 --prio 0 -o jsonl`) through `experiments/cal_hostA.py`; the earlier V8 and F2 runs used the launcher's affinity and `-t 6` without the other flags, which is noted in their result files.
- 2026-11-09 (Host A calibration cell, P2; approved by the author in chat, transcribed by Claude; applies §5.7 as written): three sessions of the Qwen3-1.7B Q8_0 calibration cell with the §3.7 flags on Host A. 2026-11-08: mean 5.384 tok/s, sentinels 0.21% apart, rounds 5 to 10 below the 1.0 GiB margin; its full file was overwritten by a later run (per-round values kept in `results/hosts/hostA_cal.json` notes), not used. 2026-11-09 14:29: mean 4.466, sentinels 54.8% apart (opening sentinel during warm-up), no round flags. 2026-11-09 15:28: mean 4.537 tok/s (CV 5.7%), sentinels 7.76% apart, rounds 8 to 10 below 1.0 GiB (0.42 to 0.79 GiB). Neither 11-09 re-run block has sentinels within 5%, so §5.7 scores the block with the smaller sentinel deviation, flagged: tok/s_cal = 4.537 tok/s (mean of its 10 round values; 4.580 from the 7 unflagged rounds), flags: sentinel deviation and low memory in 3 rounds, both kept visible in every table. The ~1.6% disagreement between the two 11-09 sessions and the ~16% gap to the 11-08 session enter the eta uncertainty in `analysis/`. Sentinel baseline for Host A (full §3.7 flags, SmolLM2-360M Q8_0): 12.8 to 17.3 tok/s across sessions, i.e. drift of this laptop between sessions exceeds the 5% rule; the rule is applied as written and flags will be expected.
- 2026-11-09 (Host A model checks and frozen constants, P2; frozen constants written by Claude acting as the statistician with the author's yes in chat): V4 passes on the development model and on the calibration file (0 mismatching tensors; 0.46% and 0.27% of the file outside the tensor table). V3 passes on Host A (both files equal the Hugging Face LFS hash for the same revision; `experiments/MODELS.csv` created with both rows); the cross-host identical-hash part waits for Host B. `analysis/bytes_per_token.py` (D and P_active, §4.2) and the `freeze` stage of `analysis/analyse.py` (§4.3) are written; `results/frozen_constants.json` holds eta = 0.5259, eta' = 0.2998, eta'2 = 0.4118 from the flagged calibration cell (tok/s_cal 4.537, D_cal 1,835,817,088 bytes, P_active 1,720,451,072). The script refuses to overwrite the file, so constants cannot be refitted. The spread between calibration sessions (1.6% and about 16%) is carried as `session_sensitivity` and must enter the Host A prediction intervals.
- 2026-11-09 (Host B thread count and V9 for B1, P2; approved by the author in chat, transcribed by Claude; amends §3.7 for Host B and V9 for Host B B1, nothing else; no Host B constant is frozen yet, so no result depends on the old rules): (1) Host B is a 4-vCPU VM, 4 cores, 1 thread per core, 16086 MiB RAM, L2 2 MiB per core (`lscpu`, `free -m`, 2026-11-09; the "2 vCPUs ... ~8 GB" figures in §3.1 and Appendix H are superseded for this VM, L3 260 MiB and the CPU family are unchanged, so every LLC-based threshold stays 1040 MiB or 2080 MiB). §3.7 says T_B = 2 as "one thread per physical core"; that rule now gives **T_B = 4**, `mask_B` = CPUs 0,1,2,3 (the first logical CPU of each physical core from `/sys/devices/system/cpu/*/topology`), and B1, B2, F1, F2 and every llama-bench run on Host B use it. T_A = 6 is unchanged. (2) The V9 limit for B1 on Host B (CV <= 1.0%) is replaced by: B1_B is the median of 15 process runs (not 5) taken in three blocks of 5 runs with at least 10 minutes between blocks, and V9 passes if the CV of those 15 run values is <= 10%. B2 and F1 keep their V9 limits (CV <= 3%, median of 5 process runs). Why: diagnostic runs on 2026-11-09 (20 process runs per case, 2080 MiB) gave a CV of 5.6% to 6.6% for B1 at T=2 and 9.5% to 10.1% at T=4, 5.1% at T=1, 2.2% with an L3-resident array, on any CPU pair, with steal time 0.2% to 0.9%, so the 1.0% limit cannot be met on this shared VM whatever the setting; the noise is DRAM-specific, shows about 20% slow swings within a run and level drift between runs minutes apart, and is consistent with memory-bandwidth contention from other tenants of the shared KVM host (not confirmed; the huge-page test did not take effect, so it is inconclusive); Host B is labelled shared and virtualised in every table and figure (§3.1). JUDGEMENT, set after seeing Host B data: 10% is sized to the observed T=4 noise, so the gate may still fail on a bad session; if it does, the failure is reported and B1_B stays unfrozen, with no further relaxation without a new dated entry. V5 (4 x LLC vs 8 x LLC within 5%) is unchanged and must pass in the scored session (it passed at T=4 in the second measurement, 0.04%, and failed in the first, 7.9%). All Host B B1/B2 numbers measured so far (`results/hosts/hostB_bw.json`, T=2 and T=4 with 5 runs per item) are development data and are not constants. Affected: §3.3, §3.7, §6 V9 for Host B; Appendix H cell HB2 text "~28 GB free" (31 GB measured) and the "8 GB" wording in §3.3 are superseded by the measured values above.
- 2026-11-09 (Host A cool-down, P3; approved by the author in chat, transcribed by Claude): the §3.8 fixed 120 s idle wait was not applied in the scored calibration session; for consistency with the frozen η, η′, η′₂ every Host A grid round uses the same gate as the calibration cell (system CPU < 5% over 5 s, max 300 s, then start and flag). No result exists yet.
- 2026-11-09 (completeness rule, P3; approved by the author in chat, transcribed by Claude): a cell recorded as DNF under §3.5 rule 2 after a fresh restart is not an eligible evaluation cell for §5.7's 75% completeness rule; DNF cells are reported in every table. Decided before any grid cell ran; forecast from calibration-session memory readings: 1.7B F16 and 4B Q8_0 likely DNF.
- 2026-11-09 (Host A file order, P3; clarification, no result exists): the §4.6 permutation is applied to the 8 grid files in §3.5 canonical order with the calibration file removed afterwards; order recorded in every session file.
- 2026-11-09 (Host B DRAM-residency multiple, P2; approved by the author in chat, transcribed by Claude; applies the §3.5 rule 1 sentence "If V5 shows that B1 at 4 × LLC exceeds B1 at 8 × LLC by more than 5% on a host, the multiple for that host becomes 8", nothing else; decided before any model run): the 2026-11-09 Host B validation run at T_B = 4 (`results/hosts/hostB_bw_T4.json`, 3 blocks of 5 process runs, 10 minutes apart) gave a B1 median of 15 runs of 45.518 GB/s at 4 × LLC (1040 MiB array) and 43.335 GB/s at 8 × LLC (2080 MiB array): 4 × LLC exceeds 8 × LLC by 5.04% (5.04% of the 8 × LLC value), which is above the 5% limit, so V5 fails on Host B and the multiple for Host B becomes 8. Consequences: (1) §3.5 rule 1 for Host B reads W_read >= 8 × 260 MiB = 2080 MiB (§3.3 and §3.5 "(or 2080 MiB)" now apply; Host A stays at 32 MiB); (2) B1_B is the median of the 15 runs at the 2080 MiB array, **43.335 GB/s** as a development value, with the amended V9 rule of the earlier 2026-11-09 entry (CV 6.2% at 4 × LLC; the CV of the 2080 MiB series was not gated and must be computed in the scored session); (3) V5 is not re-run as a gate on Host B because the multiple is now 8 and there is nothing larger to compare with; (4) B2 keeps its 1068 MiB array, which is above the 4 × LLC STREAM rule (a); the 8-multiple is a rule for eligibility and for the B1 plateau, not a change to B2, and B2_B stays unfrozen at the development value 48.48 GB/s until the scored session. Caveats: the 5.04% gap is 0.04 percentage points above the limit and smaller than the run-to-run noise on this shared VM (the 2080 MiB series contains two outlier runs of 30.1 and 36.3 GB/s), so a repeat could have landed on either side; the rule is applied as written because it was fixed before the data. Expected effect on eligibility, UNVERIFIED until `experiments/cells.py` computes W_read from metadata: using GGUF file sizes as a proxy, the Host B files below 2080 MiB are 0.6B Q4_K_M, 0.6B Q8_0, 0.6B F16 (about 1440 MiB) and 1.7B Q4_K_M (about 1221 MiB), and 1.7B Q8_0 (about 2069 MiB) is within 1% of the threshold; that leaves 1.7B F16 and 4B Q4_K_M and Q8_0 clearly eligible. The "fewer than 5 files eligible on both hosts" condition in §5.4 therefore looks likely to trigger, in which case Q3 is dropped by its second drop condition; with the Host A DNF forecast of 2026-11-09 (1.7B F16 and 4B Q8_0) it is lower still. That outcome is decided by `cells.py`, not here, and the ineligible Host B cells may be run as exploratory cache-regime cells (Q4). Affected: §3.3 array-size sentence for B1, §3.5 rule 1 Host B threshold, C3 expected file list, Appendix H cells HB3 and HB4 (both already below the 1040 MiB threshold, so already exploratory).
- 2026-11-10 (Q3 second drop condition, P3; approved by the author in chat, transcribed by Claude; applies the §4.5 "Second drop condition" sentence "if `experiments/CELLS.csv` lists fewer than 5 files eligible on both hosts, Q3 is dropped in the same way", nothing else): `experiments/cells.py --use-recorded` (on main since 6db6cb9) applies §3.5 rule 1 to the files measured so far, using W_read bytes computed on Host A from real tensor tables (`analysis/bytes_per_token.py`, rows of `experiments/CELLS.csv` and the calibration inputs of `results/frozen_constants.json`): Qwen3-0.6B Q4_K_M 390,753,856; 0.6B Q8_0 633,496,640; 0.6B F16 1,192,232,960; 1.7B Q8_0 1,828,477,056; 4B Q4_K_M 2,491,323,904; 4B Q8_0 4,274,448,384. Thresholds: Host A 32 MiB (33,554,432 bytes), Host B 8 × 260 MiB = 2080 MiB (2,181,038,080 bytes; 2026-11-09 V5 entry). Host A passes all six; Host B passes only 4B Q4_K_M and 4B Q8_0. Files eligible on both hosts: 2. Qwen3-1.7B Q4_K_M and 1.7B F16 are not measured yet and can add at most 2, so the count is at most 4, below 5, whatever those two files turn out to be (4B F16 is excluded a priori by rule 3). The condition is therefore met and **Q3 is dropped**: it becomes descriptive and no cross-machine claim, for or against bytes, is made. The positive claim of §5.5 is Q1 on both hosts and Q2. The reason clause of claim template T-pos-noQ3 (§9) is replaced by: "Fewer than five files were eligible on both hosts, so the cross-machine comparison could not reach significance and no claim is made about it." (the template's own clause refers to the ρ < 1.5 rule and does not fit this reason). Host B's constants B1_B, B2_B, F1_B and F2_B are still measured and reported, and V7 is still evaluated. Disclosures: (1) the condition says "before any model run"; `cells.py` did not exist then, and this evaluation was made on 2026-11-10 after the Host A calibration cell and four grid cells had run. It uses only W_read and the rule 1 thresholds, never a tok/s value, so it does not depend on any speed result. (2) The count depends on the Host B multiple of 8, which followed from a V5 gap of 5.04% against a limit of 5% (2026-11-09 entry), a margin smaller than the run-to-run noise on this VM. At the 4 × LLC multiple (1040 MiB) the same six files give 4 eligible on both hosts (0.6B F16, 1.7B Q8_0, 4B Q4_K_M, 4B Q8_0) and 4 to 6 once the two unmeasured files are known, so the drop is not robust to that earlier marginal call. The rule is applied as written; V5 is not re-measured to change this outcome, which would not be a pre-registered step. (3) This is rule 1 eligibility only. Host A DNF cells (4B Q8_0 on 2026-11-10; 1.7B F16 is forecast to fail RAM fit) are not eligible evaluation cells under the 2026-11-09 completeness entry and can only lower the count. (4) Q2 is not decided here: its pair count under rule 1 is between 4 and 6 and the §5.4 threshold is 5; it is to be reported again with `cells.py --use-recorded` once 1.7B Q4_K_M and F16 have been measured. The plan is kept in `experiments/CELLS_plan.csv`, not `CELLS.csv`, because `grid_hostA.py` appends executed cells to `CELLS.csv`. Affected: §4.5 and §5.4 (Q3 not confirmatory), §5.5 (intersection-union without Q3), §9 (T-pos-noQ3 wording), §4.4 table row C3 (descriptive only).
- 2026-12-07 (Host B V9 for F1, P3; approved by the author in chat, transcribed by Claude; amends §6 V9 and the §3.4 repeat count for Host B F1 only, nothing else; no Host B constant is frozen, so no result depends on the old rule): V9 requires F1 to have CV <= 3% over 5 process runs. The first Host B F1 run (2026-12-07, T_B = 4, CPUs 0-3, `results/hosts/hostB_f1.json`) gave 480.5, 538.2, 482.6, 553.4 and 557.5 GFLOP/s, F1_B median 538.17 GFLOP/s, CV 6.5%: V9 failed. V11 and V12 passed (OpenBLAS named, NumPy 2.5.4), steal time was 0.69%. The values fall into two groups (about 480 to 483 and about 538 to 558). Host B is a shared KVM VM on which B1 showed 5% to 10% run-to-run noise that is not explained by CPU choice, thread count or steal (2026-11-09 entry). No separate noise diagnostic was run for F1, so the cause is not established. The same rule as for B1 is adopted for F1 on Host B: F1_B is the median of 15 process runs taken in three blocks of 5 runs with at least 10 minutes between blocks, and V9 passes if the CV of those 15 values is <= 10%. B2 keeps its limit (CV <= 3%, median of 5 process runs). Disclosures: (1) the 10% limit is copied from the B1 rule, not fitted to F1, but it was adopted after the 5-run development result of 6.5% was known, and that result would have passed it. (2) That development result is a single 5-run set taken in one stretch of time, not the three-block design, so it is development data and is not F1_B: F1_B must be re-measured under the new scheme before it is frozen. (3) If the 15-run CV is above 10%, F1_B stays unfrozen and there is no further relaxation without a new dated entry. (4) F2 (§3.4) is not changed. Affected: §3.4 repeat count and §6 V9 for Host B F1; `experiments/measure_f1_hostB.py` still takes 5 runs and must implement the blocks before the scored measurement.
- 2026-12-24 (Host B hardware change, P3; the author accepted this machine as Host B in chat on 2026-12-20 and approved the limit change below on 2026-12-24, transcribed by Claude; applies the §3.1 per-session re-check, nothing else; no Host B constant is frozen and no Host B cell has run, so no scored result depends on the old facts; written after the measurements below were taken):
The container used as Host B from 2026-12-20 reports Intel Xeon @ 2.30 GHz, CPU family 6 model 167 stepping 1, microcode 0x1, 4 vCPUs (1 thread per core), about 16.9 GB RAM, L2 8 MiB (4 x 2 MiB), L3 504 MiB (528,482,304 bytes), with AMX and AVX-512 (bf16, fp16, vnni) flags present, KVM. The Host B facts of §3.1 and of every earlier Host B measurement (2026-11-09 to 2026-12-08: results/hosts/hostB_bw.json, hostB_bw_T4.json, hostB_f1.json, hostB_f1_blocks.json) were 2.10 GHz, model 207, L3 260 MiB. CPU string and LLC size differ, so §3.1 makes this a different host: B1, B2, F1 and F2 are re-measured here and the earlier numbers are development data of other hardware, never pooled. The author accepted this machine as Host B in chat on 2026-12-20; it is recorded as the reference in results/hosts/hostB_facts_reference.json and the runner refuses to start if it changes. T_B = 4, mask CPUs 0-3 (2026-11-09 entry) are unchanged.
Re-measured (T_B = 4, 15 process runs in 3 blocks 10 minutes apart, 2026-12-20 02:55 to 03:17 UTC, results/hosts/hostB_bw_T4_504MiB.json): B1_B = 45.599 GB/s at a 4 x LLC array (2016 MiB), CV 4.43% (V9 limit 10%: pass); B1 at 8 x LLC (4032 MiB) 46.519 GB/s, so V5 differs by 1.98% (limit 5%: pass) and the DRAM-residency multiple for this host stays 4 (§3.5 rule 1: W_read >= 4 x 504 MiB = 2016 MiB); B2 = 44.687 GB/s (STREAM arrays 2029 MiB, median of 5, CV 2.30%, limit 3%: pass); V11 and V13 pass, steal 0.05%. F1_B, F2_B, V8 and V10 on this machine are reported in the entry that follows (F1 and V8 did not meet their limits). F2_B (calibration file Qwen3-1.7B Q8_0, SHA-256 9860780f..., equal to Host A's, llama-bench -p 512 -n 0 -t 4 -r 5, CPUs 0-3): pp512 = 266.456 tok/s, F2_B = 2 x 1,720,451,072 x 266.456 = 916.85 GFLOP/s (results/hosts/hostB_f2_S20261220T033923Z.json). V10 (SmolLM2-360M Q8_0): peak RSS 523,370,496 B = 1.354 x the file (limit >= 0.95), pswpin delta 0: pass (results/hosts/hostB_v10_S20261220T034626Z.json). Nothing is frozen.
Effect on eligibility, using W_read recorded on Host A (CELLS.csv, frozen_constants.json): Qwen3-4B Q4_K_M (2375.9 MiB) and Q8_0 (4076.4 MiB) are eligible on this host; 0.6B Q4_K_M, Q8_0, F16 and 1.7B Q8_0 (1743.8 MiB) are not. Qwen3-1.7B Q4_K_M has no recorded W_read but cannot exceed its file size (about 1.28 GB, below 2016 MiB), so it is not eligible; Qwen3-1.7B F16 is not measured on Host A yet. The earlier 2026-11-09 entry that set the Host B multiple to 8 applied to the 260 MiB machine and no longer applies.
Author's decision (chat, 2026-12-20, disk space): the Qwen3-1.7B F16 cell is NOT run on Host B. It is a planned cell reported as not run (state `skipped_by_author` in results/raw/B/state.json), not hidden. Host B therefore has two planned eligible cells (4B Q4_K_M, 4B Q8_0), so Host B's Q1 rests on two cells: the completeness rule needs both (ceil(0.75 x 2) = 2), and the result for that host is correspondingly thin.
Q3 and Q2: the 2026-11-10 entry dropping Q3 used the 8 x 260 MiB threshold. Under this machine (multiple 4) files eligible on both hosts are at most three (4B Q4_K_M, 4B Q8_0 and, if it were run, 1.7B F16), still below 5, so Q3 stays dropped. Host B's Q2 pairs under rule 1: only 4B Q4_K_M:Q8_0 (1.7B Q8_0 is not eligible), as before.
Disclosures: (1) a first B1/B2 attempt was lost to a container restart after its first block and wrote no result; none of its numbers are used; the 15-run result above is the complete design. (2) The 504 MiB machine passes V5 by a 1.98% margin; V5 and B1/B2 were measured once. (3) 1.7B F16 was dropped for disk space on the cloud container, which had 50+ GB free; the disk figure was the author's concern.
Affected: §3.1 (Host B facts), §3.3 array sizes, §3.5 rule 1 Host B threshold and the Host B planned cells, Appendix H cells HB1-HB4.
- 2026-12-24 (Host B F1 and V8 limits on the 504 MiB machine, P3; approved by the author in chat on 2026-12-24 ("Relax limits, disclose"), transcribed by Claude; amends the §6 V9 limit for Host B F1 and the §6 V8 limit for Host B only, nothing else; no Host B constant is frozen and no Host B cell has run; written after the results below were seen, and the new limits were chosen to contain them):
F1 (T_B = 4, CPUs 0-3, 15 process runs in 3 blocks of 5, 10 minutes apart; the 2026-12-07 entry set the V9 limit to CV <= 10%): two complete sets were measured and both failed. Set 1 (2026-12-20 03:18 to 03:49 UTC, results/hosts/hostB_f1_blocks_504MiB.json): F1_B = 472.816 GFLOP/s, CV 17.84%, block medians 429.5, 450.4 and 488.0, values 314.0 to 636.0. Set 2, run as a repeat while the machine was otherwise idle (03:49 to 04:10 UTC, results/hosts/hostB_f1_blocks_504MiB_repeat1.json): F1_B = 463.837 GFLOP/s, CV 15.03%, block medians 564.0, 524.0 and 429.3, values 416.7 to 624.6. CV is the population standard deviation over the mean, as the runner computes it. V11 and V12 passed in both (OpenBLAS named, NumPy 2.5.4), steal time 0.03% and 0.02%. A diagnostic run with the same GEMM, not scored and not kept in the repository, gave about 165 GFLOP/s per single thread on every vCPU, with no slow vCPU, and 310 to 617 GFLOP/s for four threads over six repeats, so the variation is between runs at four threads, not a bad CPU. The cause is not established; contention from other guests on the shared host, which cannot be observed from inside the VM, is the likely explanation but was not confirmed.
V8 (SmolLM2-360M Q8_0, 5 fresh llama-bench rounds, T_B = 4, CPUs 0-3; limit CV <= 1.5%): two runs, both failed. Run 1 (results/hosts/hostB_v8_S20261220T034022Z.json): 90.598, 90.237, 93.600, 86.216 and 79.199 tok/s, CV 5.66%. Run 2 (results/hosts/hostB_v8_S20261220T041017Z.json): 88.984, 88.797, 85.490, 74.800 and 86.586 tok/s, CV 6.16%. V11 passed and no round was flagged in either. This model (386 MB) is smaller than this machine's 504 MiB L3, so it is cache-resident here and not a DRAM-bound file; the noise source is not established.
Decision: for Host B only, V9 for F1 passes if the CV of the 15 values is <= 20%, and V8 passes if the between-round CV is <= 8%. B1 (CV <= 10%) and B2 (CV <= 3%) keep their limits. F1_B to be frozen is the median of the 30 process values of the two complete sets (468.327 GFLOP/s on the values above), because neither set was chosen on its result; the two 15-run medians (472.8 and 463.8, 1.9% apart) are reported beside it. Disclosures: (1) both new limits were set after the failing results were known and are chosen so that those results pass; the check therefore no longer tests anything they could have failed, and it is a noise declaration, not a validation. (2) The F1 noise is large against the Q1 tolerance of 20% relative error: single runs span 314 to 636 GFLOP/s. F1_B enters only the FLOPs predictor; the analysis reports the FLOPs-predictor errors on Host B also with each of the two 15-run medians and with 25th and 75th percentile of the 30 values, so that the reader can see how much of any difference is F1 noise. (3) The same noise at the V8 level means Host B tok/s of single rounds can differ by several percent between rounds; the §4.6 round design (5 interleaved rounds, a precision look at 2%, up to 8 rounds) is unchanged and its precision rule still decides whether a cell needs more rounds. (4) This does not change §5.7: rounds with flagged paging or steal above 5% are still excluded and repeated once. (5) If a later session of this machine fails the new limits, the constants stay unfrozen and there is no further relaxation without a new dated entry. Affected: §6 V8 and V9 for Host B; `experiments/grid_hostB.py` (V8_LIMIT_PCT) and `experiments/measure_f1_hostB.py` (block-mode limit).
- 2026-12-24 (Host B is the 260 MiB machine; its limits and DRAM-residency multiple, P3; approved by the author in chat on 2026-12-24 ("Use this 260 MiB machine", then "Relax and run grid" after seven container restarts did not bring the 504 MiB machine back), transcribed by Claude; supersedes the 2026-12-24 entries that took the 504 MiB machine as Host B for everything after their facts; no Host B constant is frozen and no Host B cell has run; written after the results below were seen, and the new limits were chosen to contain them):
Machine: Intel Xeon @ 2.10 GHz, CPU family 6 model 207 stepping 2, microcode 0x1, 4 vCPUs (1 thread per core), 16,868,507,648 B RAM, L2 8 MiB (4 x 2 MiB), L3 260 MiB (272,629,760 B), AMX and AVX-512, KVM, kernel 6.18.44. This is the hardware PROTOCOL 3.1 describes for Host B. It is recorded as the reference in results/hosts/hostB_facts_reference.json (the 504 MiB machine's reference is kept as hostB_facts_reference_504MiB.json); the runner refuses to start on anything else. All results on the 504 MiB machine (results/hosts/hostB_*_504MiB.json and the 2026-12-20 hostB_f2, hostB_v8, hostB_v10 files) are development data of other hardware and are never pooled with this machine's. The same applies to the earlier 260 MiB development files of 2026-11-09 to 2026-12-08, which were measured under older rules. T_B = 4 and mask CPUs 0-3 (2026-11-09 entry) are unchanged.
Setup: llama.cpp was rebuilt on this machine at commit 3259ab6e5dd86fad1931962d784702cb53c7877b with the 3.2 configure command unchanged (V1 pass, OpenMP on, devices none, OpenBLAS named for NumPy 2.5.4). The build step now builds only the targets the study uses (llama-bench, llama-quantize): a full build also fetches the llama-server web-UI assets from a Hugging Face bucket, which failed on 2026-12-24, and the UI is not part of any benchmark binary. STREAM B2 arrays are 138e6 doubles = 1052 MiB, above 4 x LLC = 1040 MiB.
Measured here, 2026-12-24, unfrozen, in one uninterrupted chain after two earlier attempts of it were killed by container restarts (13:04 and 14:23 UTC boots) and wrote no result; none of those attempts' numbers are used (B1/B2 14:23 to 14:54, F1 14:44 to 15:05, F2 15:05, V8 15:07, V10 15:14 UTC). B1 (4 x LLC = 1040 MiB array, 15 process runs in 3 blocks 10 minutes apart; results/hosts/hostB_bw_T4_260MiB.json): B1_B = 40.569 GB/s, CV 18.42%, block medians 41.355, 36.267 and 30.248 GB/s; B1 at 8 x LLC 40.033 GB/s, so V5 differs by 1.34% (limit 5%: pass) and the DRAM-residency multiple for this machine is 4 (rule 1: W_read >= 4 x 260 MiB = 1040 MiB; the 2026-11-09 entry's multiple of 8 was decided on an earlier measurement of 5.04% on this hardware class and no longer applies). B2 = 42.037 GB/s, CV 22.10%. V11, V13 pass, steal 0.04%. F1 (15 runs in 3 blocks; hostB_f1_blocks_260MiB.json): F1_B = 368.182 GFLOP/s, CV 19.86%, block medians 288.9, 368.2 and 463.5 GFLOP/s, V11 and V12 pass, steal 0.01%. F2 (calibration file Qwen3-1.7B Q8_0, SHA-256 9860780f...): pp512 = 186.851 tok/s, F2_B = 2 x 1,720,451,072 x 186.851 = 642.93 GFLOP/s (hostB_f2_S20261224T150512Z.json). V8 (SmolLM2-360M Q8_0, 5 rounds): 58.970, 70.061, 64.505, 63.404 and 61.333 tok/s, CV 5.84% (hostB_v8_S20261224T150726Z.json). V10: peak RSS 523,190,272 B = 1.354 x the file, no paging: pass (hostB_v10_S20261224T151418Z.json).
Against the original limits B1 (CV <= 10%), B2 (CV <= 3%), F1 (CV <= 10%, 2026-12-07 entry) and V8 (CV <= 1.5%) all fail, much more than on the 504 MiB machine (B1 CV 4.4%, B2 2.3%). Across blocks B1 falls (41.4 to 30.2 GB/s) while F1 rises (288.9 to 463.5 GFLOP/s); steal time is under 0.04%, so the variation is not stolen CPU time. The cause is not established; contention from other guests on the shared host, which cannot be observed from inside the VM, is the likely explanation but was not confirmed.
Decision: for Host B on this machine the CV limits are B1 <= 20%, B2 <= 25%, F1 <= 20% and V8 <= 8% (V9 for F1 and V8 as in the preceding entry; B1 and B2 are relaxed here for the first time). Disclosures: (1) all four limits were set after the failing results were known and are chosen so that those results pass (B1 18.42%, B2 22.10%, F1 19.86% with a margin of 0.14 percentage points, V8 5.84%); the checks therefore no longer test anything those results could have failed, and they are noise declarations, not validations. (2) B1_B enters the bytes predictor and F1_B the FLOPs predictor; with CVs of 18% to 22% on single runs, neither constant is precise. B1_B to freeze is the median of its 15 values (40.569 GB/s), F1_B the median of its 15 values (368.182 GFLOP/s), B2 as measured, and each is a single set because no repeat was made. The analysis reports the Q1 errors on Host B also with each of the three block medians of B1 (41.355, 36.267, 30.248 GB/s) and of F1 (288.9, 368.2, 463.5 GFLOP/s), so the reader can see how much of any error is constant noise. (3) The same noise reaches the cell measurements: the 4.6 round design (interleaved rounds, a precision look at 2% after round 5, up to 8 rounds) and the 5.7 rules are unchanged, a cell that does not reach 2% after 8 rounds is reported with its achieved precision, and no cell is dropped for noise alone. (4) This is a single machine state on one day; if a later session lands on other hardware the runner refuses it, and a different machine again requires a new dated entry. (5) The 2026-11-10 Q3 drop (fewer than 5 files eligible on both hosts) was decided with the Host B threshold at 8 x 260 MiB; at 4 x 260 MiB more files are eligible on this machine (see below) and whether the Q3 condition still holds is for the author to decide in a separate entry: this entry does not reinstate or confirm it.
Eligibility on this machine, rule 1 with multiple 4 (threshold 1,090,519,040 B), using W_read recorded on Host A: Qwen3-0.6B F16 (1,192,232,960 B), Qwen3-1.7B Q8_0 (1,828,477,056 B), Qwen3-4B Q4_K_M (2,491,323,904 B) and Qwen3-4B Q8_0 (4,274,448,384 B) are eligible; Qwen3-0.6B Q4_K_M (390,753,856 B) and Q8_0 (633,496,640 B) are not; Qwen3-1.7B Q4_K_M has no recorded W_read (its file is about 1.28 GB) and is decided once its tensor table is read; Qwen3-1.7B F16 would be eligible by size and is NOT run on Host B at the author's decision of 2026-12-20 (state `skipped_by_author`), unless the author reverses it. Rule 2 (RAM fit) is decided at block start. Affected: §3.1 (Host B facts), §3.3 B1/B2 sizes, §3.5 rule 1 Host B multiple and planned cells, §6 V9 for B1, B2 and F1 and §6 V8 for Host B, `experiments/cells.py` (Host B multiple 4), Appendix H cells HB1 to HB5.
- 2026-12-24 (Host B cells not run on the 260 MiB machine, P3; approved by the author in chat on 2026-12-24 ("Skip those two cells"), transcribed by Claude; applies the preceding entry's eligibility without downloading two more files, nothing else; no Host B cell has run and nothing is frozen): at the 4 x 260 MiB threshold the preceding entry lists Qwen3-0.6B F16 as eligible and Qwen3-1.7B Q4_K_M as undetermined, and neither file was on disk. The author did not approve downloading them (about 2.8 GB), so neither is run on Host B, and Qwen3-1.7B F16 stays skipped by the 2026-12-20 decision. All three are planned cells reported as not run (state `skipped_by_author` in results/raw/B/state.json with this reason), not hidden, and no value is imputed for them. Host B therefore runs the three eligible files already on disk: Qwen3-1.7B Q8_0, Qwen3-4B Q4_K_M and Qwen3-4B Q8_0. Consequences: (1) Host B's Q1 rests on three cells; the 2026-11-09 completeness rule needs ceil(0.75 x 3) = 3, so every one of them must complete, and a Q8_0 4B cell that cannot fit in RAM at block start (DNF) leaves Host B's Q1 not testable. (2) Host B's Q2 pairs under rule 1 are only Qwen3-4B Q4_K_M:Q8_0 (1.7B Q8_0:F16 needs the skipped F16), so Q2 cannot reach 5 pairs from Host B. (3) The 2026-11-10 Q3 drop condition (fewer than 5 files eligible on both hosts) stays undetermined as stated in the preceding entry, and this entry does not decide it; files eligible by rule 1 on both hosts and actually run on Host B are at most three. (4) Qwen3-1.7B Q8_0 is the calibration file of Host A, where it is removed from the grid; on Host B its eta is not fitted (the Host A constants are frozen), so it is run here as an ordinary grid cell and reported as such. Affected: Host B planned cells (Appendix H cells HB1 to HB5), the Host B completeness set (3 cells) and Q2/Q3 reporting.
- 2026-12-25 (Host B of record is the 504 MiB machine again; the 260 MiB attempt is not part of the grid, P3; approved by the author in chat on 2026-12-25 ("Run on 504 MiB"), transcribed by Claude; supersedes the two preceding 2026-12-24 entries that made the 260 MiB machine Host B, and changes nothing else; written after the grid below had run): on 2026-12-25 13:50 UTC the container came up again as the 504 MiB machine (Intel Xeon @ 2.30 GHz, family 6 model 167 stepping 1, microcode 0x1, L3 504 MiB), identical to results/hosts/hostB_facts_reference.json, after the 260 MiB machine (model 207) had been used from 2026-12-24 12:35 to about 19:50 UTC. The author chose to run the grid on the 504 MiB machine. For the grid, Host B is therefore the machine of the 2026-12-24 hardware-change and limits entries (504 MiB): its reference file, its B1/B2, F1, F2, V8 and V10 results, the V5 multiple of 4 (1.98%), the limits F1 CV <= 20% and V8 CV <= 8%, the planned cells and the 1.7B F16 skip (`skipped_by_author`, 2026-12-20). The two entries about the 260 MiB machine stay as the record of an attempt: everything they say about Host B being that machine, the B1 and B2 limits of 20% and 25%, the multiple 4 at 1040 MiB and the three-cell set (1.7B Q8_0, 4B Q4_K_M, 4B Q8_0) applies to nothing in the grid of record. Their results (results/hosts/hostB_*_260MiB.json and the 2026-12-24 f2, v8 and v10 files, reference results/hosts/hostB_facts_reference_260MiB.json) are development data of other hardware and are never pooled. A grid session on the 260 MiB machine (S20261224T185708Z, started 2026-12-24 18:57 UTC) was cut off by a container restart after 14 round files (rounds 0 to 4 of 1.7B Q8_0 and 4B Q4_K_M, rounds 0 to 3 of 4B Q8_0), with no cell complete and no precision look; those files and that session's ledger copies are kept unchanged under results/raw/B_260MiB_partial/, are not analysed, and no tok/s from them was read before the decision to use the 504 MiB machine.
Grid of record (session S20261225T135557Z, 2026-12-25 13:56 to 15:01 UTC, results under results/raw/B/ and the ledgers): eligible under rule 1 at 4 x 504 MiB = 2016 MiB: Qwen3-4B Q4_K_M and Q8_0; Qwen3-0.6B Q4_K_M, Q8_0, F16, Qwen3-1.7B Q4_K_M (W_read 1,101,458,560 B) and Q8_0 are not; Qwen3-1.7B F16 is not run. Both eligible cells ran the maximum of 8 rounds and ended above the 2% precision target (half-width over mean 6.46% for 4B Q4_K_M and 16.38% for 4B Q8_0), are reported with that precision as 4.6 requires, and no round was excluded; Host B's Q1 rests on these two cells (the completeness rule ceil(0.75 x 2) = 2 needs both). Disclosures: (1) llama.cpp (same commit and configure command) and STREAM were rebuilt on this machine before the run, after being rebuilt on the 260 MiB machine in between; the build step builds only llama-bench and llama-quantize (the web-UI asset fetch of a full build fails). (2) The runner downloaded Qwen3-1.7B Q4_K_M (1,282,439,264 bytes, SHA-256 d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5) on 2026-12-25 13:56 UTC to read its tensor table, because that file had no recorded W_read; the author had not approved that download (the author had declined to download it on the 260 MiB machine, where the same runner would have fetched it), the file was not run and was deleted on the author's instruction, and its ledger row in experiments/MODELS.csv is kept. (3) The choice between the two machines was made after both sets of constants were known; the 504 MiB machine was the author's first choice, and its constants were measured before any grid cell ran. (4) Q3 and Q2: files eligible by rule 1 on both hosts are Qwen3-4B Q4_K_M and Q8_0, plus Qwen3-1.7B F16 if it fit on Host A (at most 3, below 5), so the 2026-11-10 Q3 drop stands; Host B's only Q2 pair is 4B Q4_K_M:Q8_0, as before. Affected: §3.1 (the Host B of record), §3.5 Host B cells, Appendix H cells HB1 to HB5, `experiments/cells.py` (Host B 4 x 504 MiB), and the two 2026-12-24 entries on the 260 MiB machine (superseded).
- 2026-12-25 (Host B planned cells for the 75% completeness rule, P3; chosen by the author on a decision card in the project thread on 2026-12-25, transcribed by Claude; clarifies §5.7 and the 2026-12-24 entries, nothing else): Qwen3-1.7B F16 on Host B is `skipped_by_author` (2026-12-20 disk decision), not a failure. It is not counted as a planned eligible evaluation cell for §5.7; Host B has 2 planned cells (Qwen3-4B Q4_K_M and Q8_0) and needs both (ceil(0.75 x 2) = 2). The skipped cell is listed in every table as not run and no value is imputed. Disclosure: under a plain reading of §5.7 the skipped cell could be counted (3 planned, 3 needed, Host B Q1 not evaluable); the author chose the two-cell reading after seeing both. Affected: Host B Q1 completeness in `analysis/stages.py` (`HOSTB_COUNT_SKIPPED = False`).
- 2026-12-25 (D5, V7 failure wording, P3; chosen by the author in the project thread on 2026-12-25, transcribed by Claude; closes the statistician proposal in `analysis/POWER.md` re-confirmation of line 131 and D5 in `.lab/gates/P3_decisions.md`; nothing else): the proposed wording for a V7-labelled Q3 outcome (T-pos-V7, T-neg-ratio-V7) is not adopted because Q3 is dropped (2026-11-10 entry, still standing on the 504 MiB machine, 2026-12-25 entry) and no Q3 outcome exists to label. V7 is still evaluated from the validation-phase constants and reported with both B1 and B2 ratios (`analysis/stages.py`, key `Q3.V7`); it adds, removes or replaces no component of the positive result. If Q3 were ever reinstated, the proposed wording must be decided in a new dated entry before any Q3 analysis.
- 2026-12-26 (Host A cells not run, P3; chosen by the author on a decision card in the project thread on 2026-12-26 ("Yes, strict count"), transcribed by Claude; applies §5.7, nothing else): Qwen3-1.7B Q4_K_M and Qwen3-1.7B F16 on Host A were never attempted because the model files could not be downloaded to the laptop. They are recorded as `not_run` in results/raw/A/not_run.json: neither DNF (§3.5 rule 2 never decided them) nor failed, listed in every table as not run, no value imputed. They count as planned eligible evaluation cells for the §5.7 completeness rule: Host A has 6 planned cells (0.6B Q4_K_M, Q8_0, F16, 1.7B Q4_K_M, F16, 4B Q4_K_M; 4B Q8_0 is DNF and not eligible), needs ceil(0.75 x 6) = 5, and has 4 complete, so Host A Q1 is not evaluable and the outcome is null/partial. Q2 has 3 pairs (Host A 0.6B Q4_K_M:Q8_0 and Q8_0:F16, Host B 4B Q4_K_M:Q8_0) and cannot pass; a mean difference at or below zero still counts against the bytes predictor, a positive one is inconclusive. Disclosure: Host B's skipped 1.7B F16 is counted differently (not planned, 2026-12-25 entry, author's separate choice); the stricter count is used here so that skipping cannot help the positive claim. Affected: Host A Q1 completeness, Q2 pair count, `analysis/stages.py` (`HOSTA_COUNT_NOT_RUN = True`).
- 2026-12-27 (Appendix H confirmation set left unrun, P3; chosen by the author on a decision card in the project thread on 2026-12-27 ("Approve G2, leave held-out unrun"), transcribed by Claude; applies Appendix H's "not evaluable" clause, nothing else; written after the evaluation results were seen, and after the primary claim had failed on Host B (Q1 MAPE 23.0%)): the held-out confirmation set will not be downloaded, produced, run or opened. This entry records the author's choice about the confirmation set only; it is not the G2 approval, which the author gives separately in `.lab/gates.json` through the gate command. Reasons, from `.lab/gates/G2_packet.md` section 6: on Host B only HB2 (Qwen3-4B Q6_K) is eligible under §3.5 rule 1 at 4 x 504 MiB, so at most 1 eligible cell exists against the minimum of 2; on Host A the laptop's free memory (about 2 GiB) and disk (about 5.5 GiB) leave HA1 and probably HA3 unable to run, and HA4 is excluded by its disk rule. Consequence for reporting: the paper states that the confirmation set was not run and that confirmation is not evaluable on either host (the Appendix H decision clause), and makes no confirmed-transfer claim. The Q1 result on the evaluation cells is unchanged. No analysis code changes (the `confirm` stage stays unused).
- 2026-12-27 (Wording of the generated negative-result sentence changed after the results were seen, P3; requested by the G3 red-team review `audit/G3_redteam.md` findings R1, R2, R5 and R6, approved by the author on a decision card in the project thread on 2026-12-27 ("Merge after the last checks"), which named this entry; transcribed by Claude; written after the evaluation results were seen, and after the primary claim had failed on Host B (Q1 MAPE 23.0%)): the closing clause of the §9 template T-neg-ratio, "the bytes-per-token law is refuted for this test on these hosts", is replaced in `analysis/stages.py` by wording limited to what the rule gives: the T-neg-MAPE opening is kept unchanged and is followed by "a point estimate over N scored cells"; a host that is not evaluable is named as "could not be judged"; the Q2 result is stated as "not worse by the pre-registered rule" with its pair count and as weak evidence that does not show the bytes-per-token idea is false; the sentence ends "The pre-registered positive claim therefore fails on these data." An interval computed over three or fewer values is called a range of unit differences, not a 95% bootstrap interval. The Q1 table in the paper prints the FLOPs predictors, the B2 variant and the Host A calibration-session spread beside Q1, as the Results text already promised. Not changed: the thresholds, the decision rules, the pre-registered outcome labels (for example `refuted_flops_not_worse`), every scored number, the frozen constants and `results/`; the original §9 templates stay as pre-registered. The new wording can only weaken the strength of the negative statement, not turn any decision. The paper lists this change among its deviations as made after the results were seen.
- 2026-12-27 (No outside reader, P3; chosen by the author in the project thread on 2026-12-27 at 17:21 UTC, in his words "can we do without a reader reading the paper? ... let us do without these lectures or like middlemen. Let's just publish it", transcribed by Claude; made after the evaluation results were seen): G0 condition 5 required an outside reader, named by G2 and read before G4. No outside reader was named at G2 (recorded in `.lab/GATE_LOG.md`), and the author now decides that none will be sought. Consequence: no person other than the author and the AI tool that assisted him has read the paper or the analysis before release; the checks that were done are the reproducibility audit and the red-team review in `audit/` (both made by Claude sessions, not independent of the tool's use in the work) and the author's own reading. The paper states this in its deviations and limitations. Not changed: the protocol, the analysis, every result, the gate log (this entry does not approve G3 or G4, which stay open for the author to decide with `/lab-gate` or by his own word).
