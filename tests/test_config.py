import pytest

from dd_lite_checks.config import ConfigError, load_config, parse_config

GOOD = """
init_config:
  theme: dark
instances:
  - url: http://localhost:8126/healthz
    timeout: 2
    tags: ["service:collector"]
"""


def test_parse_config():
    cfg = parse_config(GOOD)
    assert cfg["init_config"] == {"theme": "dark"}
    assert cfg["instances"][0]["url"] == "http://localhost:8126/healthz"
    assert cfg["instances"][0]["tags"] == ["service:collector"]


def test_empty_init_config_defaults_to_dict():
    cfg = parse_config("init_config:\ninstances:\n  - url: http://x\n")
    assert cfg["init_config"] == {}


@pytest.mark.parametrize(
    "text",
    [
        "- a\n- b\n",
        "init_config: {}\n",
        "instances: []\n",
        "instances:\n  - timeout: 1\n",
        "instances:\n  - just-a-string\n",
    ],
)
def test_invalid_configs(text):
    with pytest.raises(ConfigError):
        parse_config(text)


def test_load_config(tmp_path):
    p = tmp_path / "conf.yaml"
    p.write_text(GOOD, encoding="utf-8")
    assert load_config(str(p))["instances"][0]["timeout"] == 2


@pytest.mark.parametrize(
    "tag",
    [
        "!!python/name:os.system",
        "!!python/object/apply:os.getcwd []",
        "!!python/object/new:subprocess.Popen [[true]]",
    ],
)
def test_rejects_python_object_tags(tag):
    with pytest.raises(ConfigError):
        parse_config(f"init_config:\n  hook: {tag}\ninstances:\n  - url: http://x\n")


def test_malformed_yaml_is_config_error():
    with pytest.raises(ConfigError):
        parse_config("instances: [unclosed\n")
