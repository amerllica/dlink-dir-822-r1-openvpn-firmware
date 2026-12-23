.PHONY: test check builder tun stock test-audit profile measure

test:
	python3 -B -m unittest discover -s tests

check: test
	python3 -B tools/check_staged.py
	git diff --cached --check

builder:
	docker build --platform linux/amd64 -t dir822-tun:bookworm build-env

tun:
	python3 -B tools/build_tun.py --repeat "$${SDK:?Set SDK to the vendor archive path}"

stock:
	python3 -B tools/image.py --stock --audit "$${STOCK_IMAGE:?Set STOCK_IMAGE to the reference image path}"

test-audit:
	docker run --rm -i --platform linux/amd64 --network none --cap-drop ALL --entrypoint bash dir822-tun:bookworm < tests/audit.sh

profile:
	python3 -B tools/english_ui.py --sdk "$${SDK:?Set SDK to the vendor archive path}"

measure:
	docker run --rm --platform linux/amd64 --network none --cap-drop ALL --security-opt no-new-privileges \
		--mount "type=bind,source=$${STOCK_IMAGE:?Set STOCK_IMAGE to the reference image path},target=/image.bin,readonly" \
		--entrypoint bash dir822-tun:bookworm /usr/local/bin/measure.sh
