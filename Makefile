PYTHON  := uv run python3
MAIN    := pac-man.py
CONFIG  := config.json

FLAKE8_FLAGS := --extend-exclude .venv
MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
              --ignore-missing-imports --disallow-untyped-defs \
              --check-untyped-defs

.PHONY: install run debug clean fclean lint lint-strict test

install:
	uv sync

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -type d -name "__pycache__" -not -path "./.venv/*" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist

fclean: clean
	rm -rf .venv

lint:
	$(PYTHON) -m flake8 . $(FLAKE8_FLAGS)
	$(PYTHON) -m mypy . $(MYPY_FLAGS)

lint-strict:
	$(PYTHON) -m flake8 . $(FLAKE8_FLAGS)
	$(PYTHON) -m mypy . --strict