from dd_lite_checks.base import Status
from dd_lite_checks.http_check import HTTPCheck


def statuses(agg):
    return {sc.name: sc.status for sc in agg.service_checks}


def test_ok(http_server):
    http_server.routes["/health"] = [(200, "all good")]
    agg = HTTPCheck({"url": http_server.base_url + "/health", "content_match": "good", "tags": ["env:test"]}).run()
    assert statuses(agg) == {"http.can_connect": Status.OK, "http.status": Status.OK}
    [m] = agg.metrics
    assert m.name == "http.response_time" and m.value >= 0
    assert "env:test" in m.tags and f"url:{http_server.base_url}/health" in m.tags


def test_unexpected_status(http_server):
    http_server.routes["/health"] = [(500, "boom")]
    agg = HTTPCheck({"url": http_server.base_url + "/health", "retries": 0}).run()
    assert statuses(agg)["http.status"] == Status.CRITICAL


def test_content_mismatch_is_warning(http_server):
    http_server.routes["/health"] = [(200, "degraded")]
    agg = HTTPCheck({"url": http_server.base_url + "/health", "content_match": "^ok$"}).run()
    assert statuses(agg)["http.status"] == Status.WARNING


def test_retries_transient_errors(http_server):
    http_server.routes["/flaky"] = [(503, "busy"), (503, "busy"), (200, "ok")]
    agg = HTTPCheck({"url": http_server.base_url + "/flaky", "retries": 3, "backoff_factor": 0}).run()
    assert statuses(agg) == {"http.can_connect": Status.OK, "http.status": Status.OK}
    assert http_server.hits["/flaky"] == 3


def test_gives_up_after_retries(http_server):
    http_server.routes["/down"] = [(503, "busy")]
    agg = HTTPCheck({"url": http_server.base_url + "/down", "retries": 2, "backoff_factor": 0}).run()
    assert statuses(agg)["http.status"] == Status.CRITICAL
    assert http_server.hits["/down"] == 3


def test_connection_refused():
    agg = HTTPCheck({"url": "http://127.0.0.1:9/", "retries": 0, "timeout": 1}).run()
    assert statuses(agg) == {"http.can_connect": Status.CRITICAL}
    assert agg.metrics == []
