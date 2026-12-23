PYTHON ?= python3

.PHONY: test validate generate lint

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

validate:
	PYTHONPATH=src $(PYTHON) -m pahang_personas validate

generate:
	PYTHONPATH=src $(PYTHON) -m pahang_personas generate --n 3000 --seed 20261223

lint:
	black --check src tests
	ruff check src tests
