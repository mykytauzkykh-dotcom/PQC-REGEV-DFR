# MATHCRYPT_PQC_RESEARCH — reproduction commands.  Educational/research code; not for production use.
PY ?= python3
.PHONY: install test coverage mutation experiments-key experiments-all analysis figures dashboard paper reproduce-check checksums all

install:            ## install dependencies
	$(PY) -m pip install -r requirements.txt
test:               ## run the test suite (~10 s)
	$(PY) -m pytest -q
coverage:           ## statement coverage report -> reports/COVERAGE_REPORT.md
	$(PY) tools/line_coverage.py
mutation:           ## mutation testing -> reports/mutation_results.json (~2 min)
	$(PY) tools/mutation_test.py
experiments-key:    ## reproduce key experiments into ./data_reproduced (~6 min) and compare with the originals
	MCPQC_DATA_DIR=data_reproduced $(PY) -m experiments.run E1 E2 E4 E5
	$(PY) tools/compare_reproduction.py data_reproduced
experiments-all:    ## reproduce ALL experiments E1-E10 into ./data_reproduced (~15-25 min on 2 cores)
	MCPQC_DATA_DIR=data_reproduced $(PY) -m experiments.run all
	$(PY) tools/compare_reproduction.py data_reproduced
analysis:           ## statistics + hypothesis verdicts from data/raw
	$(PY) -m experiments.analyze && $(PY) -m experiments.report_tables
figures:            ## all figures (PNG, SVG, PDF) from data
	$(PY) -m figures.make_figures
dashboard:          ## rebuild the interactive laboratory with embedded real results
	$(PY) dashboard/build_dashboard.py
paper:              ## LaTeX -> PDF (needs pdflatex + bibtex); DOCX/MD need pandoc
	$(PY) manuscript/make_tables.py
	cd manuscript && pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
checksums:          ## SHA-256 of every file
	find . -type f -not -path './.git/*' -not -name SHA256SUMS.txt -not -path './data_reproduced/*' | sort | xargs sha256sum > SHA256SUMS.txt
all: test analysis figures dashboard paper checksums
