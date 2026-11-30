"""Command line entry point: run the HTTP check for every configured instance."""

from __future__ import annotations

import argparse
import json
import sys

from .base import Status
from .config import load_config
from .http_check import HTTPCheck
from .report import render_report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="dd-lite-checks")
    parser.add_argument("--config", required=True, help="path to conf.yaml")
    parser.add_argument("--report", help="write an HTML report to this path")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    worst = Status.OK
    all_checks = []
    for inst in cfg["instances"]:
        agg = HTTPCheck(inst, cfg["init_config"]).run()
        all_checks.extend(agg.service_checks)
        for m in agg.metrics:
            print(json.dumps({"metric": m.name, "value": m.value, "tags": m.tags}))
        for sc in agg.service_checks:
            print(json.dumps({"service_check": sc.name, "status": sc.status.name, "message": sc.message, "tags": sc.tags}))
            worst = max(worst, sc.status)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(render_report("http_check", all_checks, cfg["init_config"].get("theme", "light")))
    return int(worst)


if __name__ == "__main__":
    sys.exit(main())
