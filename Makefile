PYTHON ?= python3
PY = $(if $(wildcard .venv/bin/python),.venv/bin/python,$(PYTHON))
PROJECT = design/RESOWares-Fulmar.kicad_pro

.PHONY: setup open check previews pcbway
setup:
	$(PYTHON) -m venv .venv
	.venv/bin/python -m pip install -r scripts/requirements.txt
	kicad-cli version

open:
	@if [ "$$(uname)" = Darwin ]; then open "$(PROJECT)"; else kicad "$(PROJECT)"; fi

check previews pcbway:
	$(PY) scripts/fulmar.py $@
