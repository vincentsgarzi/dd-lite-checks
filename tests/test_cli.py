from dd_lite_checks.cli import main


def test_cli_writes_report(http_server, tmp_path, capsys):
    http_server.routes["/healthz"] = [(200, "ok")]
    conf = tmp_path / "conf.yaml"
    conf.write_text(f"init_config:\ninstances:\n  - url: {http_server.base_url}/healthz\n", encoding="utf-8")
    report = tmp_path / "report.html"
    assert main(["--config", str(conf), "--report", str(report)]) == 0
    assert "http.response_time" in capsys.readouterr().out
    assert "http.can_connect" in report.read_text(encoding="utf-8")


def test_cli_exit_code_reflects_worst_status(http_server, tmp_path):
    http_server.routes["/healthz"] = [(500, "no")]
    conf = tmp_path / "conf.yaml"
    conf.write_text(f"instances:\n  - url: {http_server.base_url}/healthz\n    retries: 0\n", encoding="utf-8")
    assert main(["--config", str(conf)]) == 2
