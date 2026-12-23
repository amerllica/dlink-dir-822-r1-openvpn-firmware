.PHONY: test check

test:
	python3 -B -m unittest discover -s tests

check: test
	python3 -B tools/check_staged.py
	git diff --cached --check
