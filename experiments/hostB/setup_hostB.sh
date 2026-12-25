#!/usr/bin/env bash
# Host B (Linux Xeon cloud VM) setup for P2, PROTOCOL 3.2: pinned llama.cpp build, pinned Python packages, STREAM B1/B2 binaries.
# Run from the repository root:   bash experiments/hostB/setup_hostB.sh 2>&1 | tee ~/hostB_setup.log
# It downloads: llama.cpp commit 3259ab6e (git, ~100 MB), STREAM stream.c (<1 MB, SHA-256 checked), NumPy 2.5.4 and psutil 7.2.2 (pip).
# It needs: git, cmake, gcc/g++, make, python3 with venv/pip. It installs nothing system-wide and never uses sudo.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK="${HOSTB_WORK:-$HOME/hostB-work}"
COMMIT=3259ab6e5dd86fad1931962d784702cb53c7877b
STREAM_SHA=c388924eb140fda95f534cdb808ae7f1f8ebb18da41d8aec1b512a3c8d303c9b
mkdir -p "$WORK"; cd "$WORK"

echo "== tools =="; for t in git cmake gcc g++ make python3; do command -v "$t" >/dev/null || { echo "MISSING: $t"; exit 1; }; done
gcc --version | head -1; cmake --version | head -1; python3 --version

echo "== llama.cpp at the pinned commit =="
if [ ! -d llama.cpp/.git ]; then
  git init -q llama.cpp && git -C llama.cpp remote add origin https://github.com/ggml-org/llama.cpp.git
fi
git -C llama.cpp fetch --depth 1 origin "$COMMIT"
git -C llama.cpp checkout -q FETCH_HEAD
test "$(git -C llama.cpp rev-parse HEAD)" = "$COMMIT" && echo "V1 OK: HEAD = $COMMIT"

echo "== build (PROTOCOL 3.2 command) =="
cd llama.cpp
cmake -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=ON -DGGML_BLAS=OFF -DGGML_OPENMP=ON \
  -DGGML_CPU_REPACK=ON -DGGML_CUDA=OFF -DGGML_VULKAN=OFF -DGGML_HIP=OFF -DGGML_SYCL=OFF -DGGML_OPENCL=OFF -DGGML_ZENDNN=OFF \
  -DGGML_BACKEND_DL=OFF
# Only the tools the study uses are built (llama-bench, llama-quantize; llama-cli also needs the UI assets). A full build also provisions the llama-server web UI
# from a Hugging Face bucket, which failed on 2026-12-24 (the pinned "b1" asset tag cannot be downloaded and the "latest" fallback lacks
# the files this commit requires); the UI is not part of any benchmark binary and the configure command above is unchanged.
cmake --build build --config Release -j "$(nproc)" --target llama-bench llama-quantize
cd "$WORK"
echo "V14 OpenMP in cache: $(grep -E '^GGML_OPENMP(_ENABLED)?:' llama.cpp/build/CMakeCache.txt | tr '\n' ' ')"
echo "V2 devices:"; ./llama.cpp/build/bin/llama-bench --list-devices 2>&1 | head -5 || true
echo "system info line:"; ./llama.cpp/build/bin/llama-cli --version 2>&1 | head -3 || true

echo "== Python venv with pinned packages =="
python3 -m venv venv
./venv/bin/pip install --quiet -r "$REPO_ROOT/experiments/requirements.txt"
./venv/bin/python -c "import numpy,psutil;print('numpy',numpy.__version__,'psutil',psutil.__version__)"
./venv/bin/python -c "import numpy;numpy.show_config()" 2>&1 | grep -i -E "openblas|name:" | head -4

echo "== STREAM (B2) and B1 =="
mkdir -p bw
curl -fsSL -o bw/stream.c https://raw.githubusercontent.com/jeffhammond/STREAM/master/stream.c
echo "$STREAM_SHA  bw/stream.c" | sha256sum -c -
cp "$REPO_ROOT/experiments/bw/make_b2.py" "$REPO_ROOT/experiments/bw/stream_read.c" bw/
python3 bw/make_b2.py bw/stream.c bw/stream_b2.c
gcc -O3 -march=native -fopenmp bw/stream_read.c -o bw/stream_read -lm
# B2 arrays must be >= 4 x LLC (PROTOCOL 3.3), and STREAM's default 10M doubles sits inside the L3. The array size is taken from the
# LLC of THIS machine (sysfs), rounded up to a whole million doubles plus one million; three static arrays exceed 2 GiB, hence
# -mcmodel=medium. (140e6 doubles was right only for the earlier 260 MiB L3 container.)
LLC_BYTES=0
for d in /sys/devices/system/cpu/cpu0/cache/index*; do
  if [ "$(cat "$d/level")" = "3" ]; then
    sz="$(cat "$d/size")"; case "$sz" in *K) LLC_BYTES=$(( ${sz%K} * 1024 ));; *M) LLC_BYTES=$(( ${sz%M} * 1048576 ));; esac
  fi
done
[ "$LLC_BYTES" -gt 0 ] || { echo "cannot read the L3 size from sysfs"; exit 1; }
ELEMS=$(( ( (4 * LLC_BYTES / 8 + 999999) / 1000000 + 1 ) * 1000000 ))
echo "LLC $LLC_BYTES bytes -> STREAM_ARRAY_SIZE $ELEMS ($(( ELEMS * 8 / 1048576 )) MiB per array)"
gcc -O3 -march=native -fopenmp -mcmodel=medium -DSTREAM_ARRAY_SIZE=$ELEMS bw/stream_b2.c -o bw/stream_b2 -lm
ls -l bw
echo "quick smoke test (not a measurement): B1 64 MiB, 2 threads"
OMP_NUM_THREADS=2 ./bw/stream_read 64 | head -c 400; echo
echo "Setup finished. Send me ~/hostB_setup.log (and tell me the CPU model: lscpu | grep 'Model name')."
