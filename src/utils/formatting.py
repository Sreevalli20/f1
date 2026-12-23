"""Number and text formatting helpers for the UI."""


def fmt_int(v) -> str:
    if v is None:
        return "—"
    try:
        return f"{int(v):,}"
    except (TypeError, ValueError):
        return "—"


def fmt_float(v, digits: int = 2) -> str:
    if v is None:
        return "—"
    try:
        return f"{float(v):.{digits}f}"
    except (TypeError, ValueError):
        return "—"


def fmt_gap(v) -> str:
    """Gap to leader: seconds -> '1:23.456' style or '+N laps'."""
    if v is None:
        return "—"
    try:
        import math
        v = float(v)
        if math.isnan(v):
            return "—"
    except (TypeError, ValueError):
        return "—"
    if v >= 10000:  # OpenF1 encodes lapped cars as large offsets
        return "+LAP"
    mins = int(v // 60)
    secs = v - mins * 60
    return f"{mins}:{secs:06.3f}" if mins else f"{secs:.3f}"


def fmt_position(v) -> str:
    if v is None:
        return "—"
    try:
        return f"P{int(v)}"
    except (TypeError, ValueError):
        return "—"


def fmt_date(iso: str | None) -> str:
    if not iso:
        return "—"
    try:
        return iso[:10]
    except Exception:
        return str(iso)


def team_badge_colour(colour_hex: str | None) -> str:
    """Return a CSS-safe colour from OpenF1 team_colour (hex, no '#')."""
    if not colour_hex:
        return "#9AA7B8"
    h = str(colour_hex).strip().lstrip("#")
    if len(h) == 6:
        return f"#{h}"
    return "#9AA7B8"


TYRE_COLOURS = {
    "SOFT": "#E10600",
    "MEDIUM": "#F5C400",
    "HARD": "#E8E8E8",
    "INTERMEDIATE": "#00A651",
    "WET": "#0B5FFF",
}


def tyre_colour(compound: str | None) -> str:
    if not compound:
        return "#5A6a80"
    return TYRE_COLOURS.get(compound.upper(), "#5A6A80")


def status_label(row: dict) -> str:
    if row.get("dns"):
        return "DNS"
    if row.get("dsq"):
        return "DSQ"
    if row.get("dnf"):
        return "DNF"
    return "FIN"
