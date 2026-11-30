from dd_lite_checks.base import ServiceCheck, Status
from dd_lite_checks.report import make_env, render_report


def test_render_report_escapes_and_breaks_lines():
    html = render_report(
        "http_check",
        [ServiceCheck("http.status", Status.CRITICAL, "line one\n<script>alert(1)</script>", ["url:x"])],
    )
    assert "<script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "line one<br>" in html
    assert ">CRITICAL</span>" in html
    assert "#d32f2f" in html


def test_badge_uses_theme_from_context():
    html = render_report("http_check", [ServiceCheck("http.can_connect", Status.OK)], theme="dark")
    assert "#66bb6a" in html
    assert "theme-dark" in html


def test_nl2br_without_autoescape():
    env = make_env()
    env.autoescape = False
    out = env.from_string("{{ msg | nl2br }}").render(msg="a\n<b>")
    assert out == "a<br>\n<b>"
