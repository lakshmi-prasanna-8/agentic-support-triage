.PHONY: install cli serve test clean

install:
	pip install -r requirements.txt

cli:
	python -m agents.cli

serve:
	uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

test:
	pytest tests/ -v --asyncio-mode=auto

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	rm -rf .pytest_cache
