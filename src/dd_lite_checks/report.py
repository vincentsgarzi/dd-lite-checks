"""Render an HTML status report for a check run."""

from __future__ import annotations

from typing import Any, Dict, Iterable

from jinja2 import (
    Environment,
    Markup,
    PackageLoader,
    contextfilter,
    escape,
    evalcontextfilter,
    select_autoescape,
)

from .base import ServiceCheck, Status

BADGE_COLORS = {
    "light": {Status.OK: "#2e7d32", Status.WARNING: "#ed6c02", Status.CRITICAL: "#d32f2f", Status.UNKNOWN: "#757575"},
    "dark": {Status.OK: "#66bb6a", Status.WARNING: "#ffa726", Status.CRITICAL: "#f44336", Status.UNKNOWN: "#bdbdbd"},
}


@evalcontextfilter
def nl2br(eval_ctx, value: str):
    """Escape value and turn newlines into <br>, respecting autoescape."""
    escaped = escape(value) if eval_ctx.autoescape else value
    result = "<br>\n".join(str(escaped).split("\n"))
    return Markup(result) if eval_ctx.autoescape else result


@contextfilter
def status_badge(ctx, status: Status):
    """Render a colored badge using the report's theme from the template context."""
    colors = BADGE_COLORS.get(ctx.get("theme", "light"), BADGE_COLORS["light"])
    return Markup('<span class="badge" style="background:{}">{}</span>').format(
        colors[Status(status)], Status(status).name
    )


def make_env() -> Environment:
    env = Environment(
        loader=PackageLoader("dd_lite_checks", "templates"),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["nl2br"] = nl2br
    env.filters["status_badge"] = status_badge
    return env


def render_report(check_name: str, service_checks: Iterable[ServiceCheck], theme: str = "light",
                  extra: Dict[str, Any] = None) -> str:
    template = make_env().get_template("report.html.j2")
    return template.render(check_name=check_name, service_checks=list(service_checks), theme=theme,
                           **(extra or {}))
