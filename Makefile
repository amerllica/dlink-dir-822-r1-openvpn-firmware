.PHONY: test check builder tun

test:
	python3 -B -m unittest discover -s tests

check: test
	python3 -B tools/check_staged.py
	git diff --cached --check

builder:
	docker build --platform linux/amd64 -t dir822-tun:bookworm build-env

tun:
	python3 -B tools/build_tun.py --repeat "$${SDK:?Set SDK to the vendor archive path}"
