.PHONY: dev test lint build

dev:
	pip install -e ".[dev]"

test:
	python -m pytest tests/ -v

lint:
	ruff check .

build:
	pip install build
	python -m build
