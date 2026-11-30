# dd-lite-checks

Integration checks for the dd-lite collector, written as a stand-in for agent
integrations in a Factory demo. It is not Datadog code.

- `HTTPCheck` (`src/dd_lite_checks/http_check.py`): GETs a URL with retries,
  reports `http.response_time`, and the `http.can_connect` and `http.status`
  service checks.
- `load_config` (`src/dd_lite_checks/config.py`): reads a `conf.yaml` with
  `init_config` and `instances`.
- `render_report` (`src/dd_lite_checks/report.py`): renders an HTML status
  report with Jinja2 and two custom filters.

## Known findings (intentional)

The `main` branch is deliberately out of date so it can be remediated live.

| Package | Pinned on `main` | Why it matters |
| --- | --- | --- |
| `requests` | 2.25.1 | CVE-2023-32681 and later advisories. |
| `urllib3` (transitive) | 1.26.5 | Several advisories; current fixes are in 2.x. `http_check.py` passes `method_whitelist` to `Retry`, which urllib3 2.0 removed (renamed `allowed_methods`). |
| `idna`, `certifi` (transitive) | 2.10, 2020.12.5 | Advisories fixed in later releases. `requests` 2.25.1 caps `idna<3`. |
| `Jinja2` | 3.0.3 | CVE-2024-22195, CVE-2024-34064, and later sandbox advisories; fixes are in 3.1.x. `report.py` imports `Markup`, `escape`, `contextfilter`, and `evalcontextfilter` from `jinja2`, all removed in 3.1, so the upgrade needs code changes. |
| `PyYAML` usage (code finding) | 6.0.1 | `config.py` calls `yaml.load(..., Loader=yaml.FullLoader)`. FullLoader still constructs some Python objects, for example `!!python/name:os.system`. Config files should use `yaml.safe_load`. |

`urllib3` 1.26.5 is the oldest 1.26.x release that imports on Python 3.12
(1.26.4 and older vendor a `six` that fails there).

## Setup and test

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pip install --no-deps -e .
.venv/bin/python -m pytest -q
```

Audit dependencies with pip-audit, installed in its own virtual environment
because pip-audit itself needs a newer `requests` than this package pins:

```bash
python3 -m venv .venv-tools && .venv-tools/bin/pip install pip-audit
.venv-tools/bin/pip-audit -r requirements.txt
```

Run the check against the collector:

```bash
.venv/bin/python -m dd_lite_checks --config conf.example.yaml --report report.html
```

The exit code is the worst service check status (0 OK, 1 WARNING, 2 CRITICAL).

## Working with Droid

See `AGENTS.md` for the conventions Droid follows in this repository, and
`.factory/` for the permission rules and hook that enforce them.
