.PHONY: setup test lint fast reproduce clean
setup:
	python -m pip install -e .[dev]
test:
	pytest -q
lint:
	ruff check src tests
fast:
	sentinel-synthid run --config configs/fast.yaml
reproduce:
	sentinel-synthid run --config configs/default.yaml
clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
