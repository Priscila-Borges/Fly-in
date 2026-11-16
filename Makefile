install: requirements.txt
	pip install -r requirements.txt
run:
	python3 main.py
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