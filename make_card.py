"""Render a terminal-style profile card with the current rain at Copenhagen Airport."""

import json
import sys
from datetime import UTC, datetime, timedelta
from html import escape
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

URL = "https://opendataapi.dmi.dk/v2/metObs/collections/observation/items"
THEMES = {
    "dark": {"bg": "#0d1117", "fg": "#c9d1d9", "accent": "#3fb950", "line": "#30363d"},
    "light": {"bg": "#ffffff", "fg": "#24292f", "accent": "#1a7f37", "line": "#d0d7de"},
}


def rain_line(values: list[float]) -> str:
    """Describe the last hour. DMI reports trace amounts as -0.1."""
    if not values:
        return "no data from DMI right now"
    total = sum(max(v, 0) for v in values)
    if total > 0:
        return f"{total:.1f} mm in the last hour. bring a jacket"
    if any(v < 0 for v in values):
        return "a few drops in the last hour"
    return "dry in the last hour"


def fetch_last_hour() -> list[float]:
    now = datetime.now(UTC)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    params = {
        "stationId": "06180",
        "parameterId": "precip_past10min",
        "datetime": f"{now - timedelta(hours=1):{fmt}}/{now:{fmt}}",
    }
    with urlopen(f"{URL}?{urlencode(params)}", timeout=30) as response:
        features = json.load(response)["features"]
    return [f["properties"]["value"] for f in features]


def render(rain: str, theme: dict[str, str]) -> str:
    rows = [
        ("$", "whoami"),
        ("", "Andreas - BSc Machine Learning & Data Science, UCPH"),
        ("$", "cat goal.txt"),
        ("", "ML/AI engineer in Denmark or Northern Europe"),
        ("$", "ls stack/"),
        ("", "python  sql  git  linux"),
        ("$", "weather --cph"),
        ("", rain),
    ]
    text = []
    for i, (prompt, body) in enumerate(rows):
        color = theme["accent"] if prompt else theme["fg"]
        line = f"{prompt} {body}" if prompt else body
        text.append(
            f'<text x="24" y="{66 + i * 26}" fill="{color}">{escape(line)}</text>'
        )
    label = escape("Andreas's terminal card. " + " ".join(body for _, body in rows))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="292" viewBox="0 0 640 292" role="img" aria-label="{label}">
<rect x="1" y="1" width="638" height="290" rx="10" fill="{theme["bg"]}" stroke="{theme["line"]}"/>
<circle cx="24" cy="22" r="6" fill="#ff5f56"/><circle cx="44" cy="22" r="6" fill="#ffbd2e"/><circle cx="64" cy="22" r="6" fill="#27c93f"/>
<line x1="1" y1="40" x2="639" y2="40" stroke="{theme["line"]}"/>
<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="15" xml:space="preserve">
{chr(10).join(text)}
</g>
<text x="616" y="276" text-anchor="end" font-family="monospace" font-size="10" fill="{theme["fg"]}" opacity="0.6">rain data: DMI (CC BY 4.0)</text>
</svg>
"""


def selfcheck() -> None:
    assert rain_line([]).startswith("no data")
    assert rain_line([0, 0]) == "dry in the last hour"
    assert rain_line([0, -0.1]) == "a few drops in the last hour"
    assert rain_line([0.2, 0.3, -0.1]).startswith("0.5 mm")
    assert "&lt;x&gt;" in render("<x>", THEMES["dark"])


if __name__ == "__main__":
    selfcheck()
    if "--check" not in sys.argv:
        rain = rain_line(fetch_last_hour())
        for name, theme in THEMES.items():
            path = Path(__file__).with_name(f"card-{name}.svg")
            path.write_text(render(rain, theme), encoding="utf-8")
            print(path)
