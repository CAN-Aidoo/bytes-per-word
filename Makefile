# One command reproduces the paper. Each stage writes only its own outputs.
PY ?= python3
.PHONY: all validate experiments analysis figures paper clean cells-report freeze-hostB after-last-cell confirm
# validate and experiments run on the hosts (results are committed); they are placeholders here and are not part of `all`.
all: analysis figures paper
validate:    ; $(PY) experiments/validate.py
experiments: ; $(PY) experiments/run.py
analysis:    ; $(PY) analysis/analyse.py      # writes tables and paper/numbers.tex
figures:     ; $(PY) analysis/figures.py
paper:       ; cd paper && latexmk -pdf -interaction=nonstopmode main.tex
clean:       ; cd paper && latexmk -C
# After the last Host A cell: `make freeze-hostB` once (explicit, never repeated), then `make after-last-cell`.
cells-report: ; $(PY) experiments/cells.py --use-recorded   # eligibility and Q2 pair count from metadata only
freeze-hostB: ; $(PY) analysis/analyse.py hostB           # one-shot; refuses to overwrite results/hostB_constants.json
after-last-cell: cells-report all                          # guard, Q1, Q2, Q3 descriptive, V7, numbers.tex, figures, paper
confirm: ; $(PY) analysis/analyse.py confirm               # Appendix H cells; refuses unless G2 is approved in .lab/gates.json
