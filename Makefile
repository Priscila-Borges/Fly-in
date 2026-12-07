install: src/requirements.txt
	pip install -r src/requirements.txt
run:
	python3 src/main.py
debug:
	python3 -m pdb src/main.py
clean:
	rm -rf src/__pycache__ .mypy_cache
lint:
	flake8 src/
	mypy src/
lint-strict:
	flake8 src/
	mypy --strict src/
.PHONY: install run debug clean lint lint-strict