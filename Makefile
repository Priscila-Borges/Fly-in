install: requirements.txt
	pip install -r src/requirements.txt
run:
	python3 src/main.py
debug:
	python3 -m pdb src/main.py
clean:
	rm -rf src/__pycache__ .mypy_cache
lint:
	flake8 
	mypy .
lint-strict:
	flake8 
	mypy --strict . 
.PHONY: install run debug clean lint lint-strict