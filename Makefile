PY ?= .venv/bin/python
AUDIT ?= .venv-tools/bin/pip-audit

.PHONY: venv test audit deprecations clean

venv:
	python3 -m venv .venv
	.venv/bin/pip install -q -r requirements-dev.txt
	.venv/bin/pip install -q --no-deps -e .

test:
	$(PY) -m pytest -q

deprecations:
	$(PY) -m pytest -q -W error::DeprecationWarning

# pip-audit lives in its own venv: it depends on a newer requests than we pin.
$(AUDIT):
	python3 -m venv .venv-tools
	.venv-tools/bin/pip install -q pip-audit

audit: $(AUDIT)
	$(AUDIT) -r requirements.txt

clean:
	rm -rf .venv .venv-tools build dist src/*.egg-info .pytest_cache
