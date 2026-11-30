"""Load check configuration files (the conf.yaml format)."""

from __future__ import annotations

from typing import Any, Dict

import yaml


class ConfigError(ValueError):
    pass


def load_config(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return parse_config(f.read())


def parse_config(text: str) -> Dict[str, Any]:
    data = yaml.load(text, Loader=yaml.FullLoader)
    if not isinstance(data, dict):
        raise ConfigError("config must be a mapping")
    instances = data.get("instances")
    if not isinstance(instances, list) or not instances:
        raise ConfigError("config must define a non-empty 'instances' list")
    for i, inst in enumerate(instances):
        if not isinstance(inst, dict):
            raise ConfigError(f"instances[{i}] must be a mapping")
        if not inst.get("url"):
            raise ConfigError(f"instances[{i}].url is required")
    data.setdefault("init_config", {})
    if data["init_config"] is None:
        data["init_config"] = {}
    return data
