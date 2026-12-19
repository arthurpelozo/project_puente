"""Draw the README figures from the repository's own data.

Usage: uv run python scripts/readme_assets.py [--check]

The badges count what the code actually does (promises with tests, OECD
criteria mapped, the schema version), and the inference-chain figure is drawn
from an example record that the test suite validates. ``--check`` exits with 1
when a committed file differs from what this script would write, and
``tests/unit/test_readme_assets.py`` runs the same comparison, so the README
cannot show a number the repository no longer supports.

Everything is plain SVG with no external references: the figures load nothing
from anywhere, like the app itself (rule H2). Animations are CSS or SMIL inside
the file and stop for people who ask their system for reduced motion.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass
from html import escape
from pathlib import Path

import schema_tools as st
from puente.web.promises import ALL_RULES, TESTED_RULES

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
EXAMPLES = ROOT / "schema" / "examples" / "valid"
#: README figure name -> example record it is drawn from.
CHAIN_EXAMPLES = {
    "school": EXAMPLES / "t2-school-eye-tracking.json",
    "headband": EXAMPLES / "t3-consumer-eeg-headband.json",
}

SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"


@dataclass(frozen=True)
class Palette:
    name: str
    card: str
    surface: str
    text: str
    muted: str
    accent: str
    accent_text: str
    border: str
    amber: str
    told: str
    not_told: str
    unknown: str


LIGHT = Palette(
    name="light",
    card="#f6f8fa",
    surface="#ffffff",
    text="#1c1b19",
    muted="#57534b",
    accent="#0b5563",
    accent_text="#ffffff",
    border="#d0d7de",
    amber="#9a5b00",
    told="#1d6b3a",
    not_told="#b42318",
    unknown="#57606a",
)
DARK = Palette(
    name="dark",
    card="#161b22",
    surface="#0d1117",
    text="#e6edf3",
    muted="#9ea7b3",
    accent="#7cc4d0",
    accent_text="#0d1117",
    border="#30363d",
    amber="#e3a43a",
    told="#6fcf8a",
    not_told="#ff7b72",
    unknown="#9ea7b3",
)

# ---------------------------------------------------------------- badges

# Approximate advance widths at 11 px for Verdana-like fonts, by character
# class. ``textLength`` in the SVG absorbs the small error on each system.
_WIDTH_CLASSES = {
    3.5: "'ijlIJ,. ·",
    4.5: "/:;\\|f-()[]t!",
    5.0: 'r"',
    6.2: "*_`sz?cLFk",
    7.8: "AVXZBRCUNHD",
    8.8: "G&OQw#+<=>^~M",
    10.0: "%",
    10.8: "mW@",
}
_DEFAULT_WIDTH = 6.9


def text_width(text: str) -> float:
    total = 0.0
    for char in text:
        total += next((w for w, chars in _WIDTH_CLASSES.items() if char in chars), _DEFAULT_WIDTH)
    return total


def badge(label: str, value: str, color: str) -> str:
    label_w = round(text_width(label)) + 12
    value_w = round(text_width(value)) + 12
    width = label_w + value_w
    title = escape(f"{label}: {value}")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" '
        f'role="img" aria-label="{title}">\n'
        f"<title>{title}</title>\n"
        '<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" '
        'stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>\n'
        f'<clipPath id="r"><rect width="{width}" height="20" rx="3" fill="#fff"/></clipPath>\n'
        '<g clip-path="url(#r)">'
        f'<rect width="{label_w}" height="20" fill="#3d444d"/>'
        f'<rect x="{label_w}" width="{value_w}" height="20" fill="{color}"/>'
        f'<rect width="{width}" height="20" fill="url(#s)"/></g>\n'
        '<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,\'DejaVu Sans\','
        'sans-serif" text-rendering="geometricPrecision" font-size="11">\n'
        f'<text x="{label_w / 2:g}" y="14" textLength="{label_w - 12}">{escape(label)}</text>\n'
        f'<text x="{label_w + value_w / 2:g}" y="14" textLength="{value_w - 12}">'
        f"{escape(value)}</text>\n"
        "</g>\n</svg>\n"
    )


def oecd_status_counts() -> Counter[str]:
    mapping = st.load_yaml(ROOT / "mappings" / "oecd_crf.yaml")
    return Counter(str(c["status"]) for c in mapping["criteria"])


def badges() -> dict[str, str]:
    oecd = oecd_status_counts()
    total = sum(oecd.values())
    version = st.core_schema()["properties"]["schema_version"]["const"]
    teal, green, amber, slate = "#0b5563", "#1d6b3a", "#9a5b00", "#4b5563"
    return {
        "status": badge("status", "prototype · fictional data only", amber),
        "promises": badge("promises tested", f"{len(TESTED_RULES)} of {len(ALL_RULES)}", teal),
        "oecd": badge(
            "OECD criteria",
            f"{oecd['mapped']} mapped · {oecd['partial']} partial · of {total}",
            teal,
        ),
        "format": badge("record format", f"v{version} · JSON Schema 2020-12", teal),
        "third-parties": badge("third parties at runtime", "none", green),
        "licence": badge("licence", "MPL-2.0 · CC BY 4.0", slate),
    }


# ---------------------------------------------------------------- icons

_ICON_GLYPHS = {
    # What a person can see.
    "eye": '<path d="M10 32 Q32 12 54 32 Q32 52 10 32 Z"/><circle cx="32" cy="32" r="7"/>',
    # The reporter holds the key to their own case.
    "key": '<circle cx="23" cy="27" r="9"/><path d="M29.5 33.5 L50 50 M43 44.5 L38.5 50 '
    'M48.5 48.5 L45 52.5"/>',
    # Evidence that can be weighed.
    "scales": '<path d="M32 13 V50 M22 51 H42 M15 21 H49 M15 21 L9 36 M15 21 L21 36 '
    'M49 21 L43 36 M49 21 L55 36 M9 36 Q15 43 21 36 M43 36 Q49 43 55 36"/>',
    # A promise with a test behind it.
    "shield": '<path d="M32 11 L48 17 V31 Q48 44 32 53 Q16 44 16 31 V17 Z"/>'
    '<path d="M24 32 L30 38 L41 25"/>',
    # One format, many hands: the bridge.
    "bridge": '<path d="M9 41 Q32 13 55 41 M7 45 H57 M20 45 V31 M32 45 V25 M44 45 V31"/>',
    # People who already trust each other.
    "people": '<circle cx="24" cy="23" r="7"/><path d="M11 49 Q11 35 24 35 Q37 35 37 49"/>'
    '<circle cx="43" cy="26" r="5.5"/><path d="M39 36.5 Q42 35.5 44 35.5 Q54 35.5 54 47"/>',
}


def icon(name: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" '
        'aria-hidden="true">\n'
        '<rect width="64" height="64" rx="15" fill="#0b5563"/>\n'
        '<g fill="none" stroke="#fbfaf7" stroke-width="3.5" stroke-linecap="round" '
        f'stroke-linejoin="round">{_ICON_GLYPHS[name]}</g>\n'
        "</svg>\n"
    )


# ---------------------------------------------------------------- hero


def _quad(
    p0: tuple[float, float], c: tuple[float, float], p1: tuple[float, float], t: float
) -> tuple[float, float]:
    u = 1 - t
    return (
        u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
        u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1],
    )


def _quad_length(p0: tuple[float, float], c: tuple[float, float], p1: tuple[float, float]) -> float:
    points = [_quad(p0, c, p1, i / 200) for i in range(201)]
    return sum(math.dist(a, b) for a, b in itertools.pairwise(points))


def hero(p: Palette) -> str:
    start, control, end = (724.0, 292.0), (970.0, 40.0), (1216.0, 292.0)
    arc = f"M{start[0]:g} {start[1]:g} Q{control[0]:g} {control[1]:g} {end[0]:g} {end[1]:g}"
    length = math.ceil(_quad_length(start, control, end))
    hangers = []
    for i, t in enumerate((0.16, 0.33, 0.5, 0.67, 0.84)):
        x, y = _quad(start, control, end, t)
        hangers.append(
            f'<line class="hanger" style="animation-delay:{1.0 + 0.12 * i:.2f}s" '
            f'x1="{x:.1f}" y1="{y + 4:.1f}" x2="{x:.1f}" y2="292"/>'
        )
    dots = "\n".join(
        f'<circle r="7" fill="{p.amber}" opacity="0" class="dot">'
        f'<animateMotion path="{arc}" dur="5.4s" begin="{1.8 + 1.8 * i:.1f}s" '
        'repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.92;1" '
        f'dur="5.4s" begin="{1.8 + 1.8 * i:.1f}s" repeatCount="indefinite"/></circle>'
        for i in range(3)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 400" role="img" aria-labelledby="t d">
<title id="t">Puente</title>
<desc id="d">Puente: report harms from AI and neurotechnology, and turn them into evidence that holds up. A bridge carries what a person saw to evidence.</desc>
<style>
text {{ font-family: {SANS}; }}
.arc {{ stroke-dasharray: {length}; stroke-dashoffset: {length}; animation: draw 1.6s ease-out 0.2s forwards; }}
.hanger {{ opacity: 0; animation: show 0.5s ease-out forwards; }}
@keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes show {{ to {{ opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{
  .arc {{ stroke-dashoffset: 0; animation: none; }}
  .hanger {{ opacity: 1; animation: none; }}
  .dot {{ display: none; }}
}}
</style>
<rect x="1" y="1" width="1278" height="398" rx="18" fill="{p.card}" stroke="{p.border}" stroke-width="2"/>
<g transform="translate(72 96)">
  <rect width="64" height="64" rx="14" fill="{p.accent}"/>
  <g fill="none" stroke="{p.accent_text}" stroke-width="5" stroke-linecap="round">
    <path d="M8 40 Q32 12 56 40"/><path d="M6 44 H58"/>
    <path d="M20 44 V31 M32 44 V26 M44 44 V31" stroke-width="3"/>
  </g>
</g>
<text x="156" y="152" font-size="76" font-weight="800" fill="{p.text}">Puente</text>
<text x="74" y="74" font-size="15" font-weight="700" letter-spacing="2.4" fill="{p.amber}">PROTOTYPE · FICTIONAL DATA ONLY</text>
<text x="74" y="226" font-size="27" font-weight="600" fill="{p.text}">Report harms from AI and neurotechnology.</text>
<text x="74" y="264" font-size="27" font-weight="400" fill="{p.text}">Turn them into evidence that holds up.</text>
<text x="74" y="318" font-size="20" font-style="italic" fill="{p.muted}">Reportar daños. Convertirlos en evidencia.</text>
<g fill="none" stroke="{p.accent}" stroke-linecap="round">
  <path class="arc" d="{arc}" stroke-width="6"/>
  <g stroke-width="3">
    {chr(10).join("    " + h for h in hangers).strip()}
  </g>
  <line x1="704" y1="292" x2="1236" y2="292" stroke-width="7"/>
</g>
{dots}
<text x="724" y="334" font-size="17" font-weight="600" fill="{p.text}">what a person saw</text>
<text x="724" y="358" font-size="15" fill="{p.muted}">lo que viste</text>
<text x="1216" y="334" font-size="17" font-weight="600" fill="{p.text}" text-anchor="end">evidence</text>
<text x="1216" y="358" font-size="15" fill="{p.muted}" text-anchor="end">court · regulator · OECD</text>
</svg>
"""


# ---------------------------------------------------------------- inference chain

_LAYERS = (
    ("L1", "signal", "signal_modality", "signal"),
    ("L2", "derived features", "derived_features", "derived_features"),
    ("L3", "inferred state", "inferred_states", "inferred_states"),
    ("L4", "use", "downstream_uses", "downstream_uses"),
)


def _english_labels(layer: str) -> dict[str, str]:
    return {
        str(t["code"]): str(t["label"]["en"]) for t in st.taxonomy_terms(f"neuro_layers/{layer}")
    }


def _wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for word in text.split():
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def _squeeze(line: str, size: int, room: int) -> str:
    # One long word ("Electroencephalography") cannot wrap. Rather than guess
    # the reader's font, tell the renderer to fit the line into the box.
    return (
        f' textLength="{room}" lengthAdjust="spacingAndGlyphs"'
        if len(line) * size * 0.6 > room
        else ""
    )


def chain(p: Palette, example: Path) -> str:
    record = json.loads(example.read_text(encoding="utf-8"))
    flow = record["x-puente-neuro"]["data_flows"][0]
    told = flow["disclosed_to_person"]
    rel = example.relative_to(ROOT).as_posix()

    box_w, box_h, gap, left, top = 226, 132, 32, 32, 112
    text_room = box_w - 32
    width = left * 2 + 4 * box_w + 3 * gap
    states = {
        "yes": (p.told, "✓ person was told"),
        "no": (p.not_told, "✗ person not told"),
        "unknown": (p.unknown, "? not known if told"),
    }
    parts: list[str] = []
    for i, (layer, name, field, disclosure) in enumerate(_LAYERS):
        x = left + i * (box_w + gap)
        values = flow[field] if isinstance(flow[field], list) else [flow[field]]
        labels = _english_labels(layer)
        color, verdict = states[told[disclosure]]
        stroke = p.not_told if told[disclosure] == "no" else p.border
        lines: list[str] = []
        for value in values:
            lines.extend(_wrap(labels[value], 20))
        body = "".join(
            f'<text x="{x + 16}" y="{top + 62 + 22 * n}" font-size="16" font-weight="600" '
            f'fill="{p.text}"{_squeeze(line, 16, text_room)}>{escape(line)}</text>'
            for n, line in enumerate(lines)
        )
        parts.append(
            f'<rect x="{x}" y="{top}" width="{box_w}" height="{box_h}" rx="10" '
            f'fill="{p.surface}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x + 16}" y="{top + 30}" font-size="13" font-weight="700" '
            f'letter-spacing="1.4" fill="{p.muted}">{layer} · {name.upper()}</text>'
            f"{body}"
            f'<text x="{x + 2}" y="{top + box_h + 30}" font-size="15" font-weight="600" '
            f'fill="{color}">{escape(verdict)}</text>'
        )
        if i < 3:
            ax = x + box_w + 4
            parts.append(
                f'<line class="flow" x1="{ax}" y1="{top + box_h / 2:g}" x2="{ax + gap - 12}" '
                f'y2="{top + box_h / 2:g}"/>'
                f'<path d="M{ax + gap - 14} {top + box_h / 2 - 6:g} L{ax + gap - 6} '
                f'{top + box_h / 2:g} L{ax + gap - 14} {top + box_h / 2 + 6:g}" fill="none" '
                f'stroke="{p.accent}" stroke-width="2.5" stroke-linecap="round" '
                'stroke-linejoin="round"/>'
            )

    claim = flow.get("consent_basis_claimed_by_vendor")
    recipients = flow.get("third_party_recipients")
    facts = [
        f"vendor claims consent: {claim['stated'] if claim else 'not recorded'}",
        f"retention period known: {'yes' if flow['retention_known'] else 'no'}",
        f"third-party recipients: {len(recipients) if recipients is not None else 'not recorded'}",
    ]
    if "minor" in record.get("affected_groups", []):
        facts.insert(0, "affected person is a minor")
    if flow.get("inference_validity_concern"):
        facts.append("validity concern recorded")
    footer_y = top + box_h + 74
    height = footer_y + 34
    title = record["title_public"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">One data flow from a fictional example record, layer by layer</title>
<desc id="d">{escape(title)}. {escape(". ".join(f"{layer} {name}: {told[disclosure]}" for layer, name, _f, disclosure in _LAYERS))}.</desc>
<style>
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
.flow {{ stroke: {p.accent}; stroke-width: 2.5; stroke-dasharray: 5 5; animation: flow 1.2s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -10; }} }}
@media (prefers-reduced-motion: reduce) {{ .flow {{ animation: none; }} }}
</style>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{p.card}" stroke="{p.border}" stroke-width="2"/>
<text x="{left}" y="40" font-size="13" class="mono" fill="{p.muted}">{escape(rel)} · tier {escape(record["evidence_tier"])} · fictional</text>
<text x="{left}" y="74" font-size="21" font-weight="700" fill="{p.text}" font-style="italic">“{escape(title)}”</text>
{"".join(parts)}
<text x="{left}" y="{footer_y}" font-size="15" fill="{p.muted}">{escape("   ·   ".join(facts))}</text>
</svg>
"""


# ---------------------------------------------------------------- output


def render() -> dict[Path, str]:
    files: dict[Path, str] = {}
    for palette in (LIGHT, DARK):
        files[ASSETS / f"hero-{palette.name}.svg"] = hero(palette)
        for name, example in CHAIN_EXAMPLES.items():
            files[ASSETS / f"chain-{name}-{palette.name}.svg"] = chain(palette, example)
    for name, svg in badges().items():
        files[ASSETS / "badges" / f"{name}.svg"] = svg
    for name in _ICON_GLYPHS:
        files[ASSETS / "icons" / f"{name}.svg"] = icon(name)
    return files


def stale(files: dict[Path, str]) -> list[Path]:
    return [
        path
        for path, text in files.items()
        if not path.exists() or path.read_text(encoding="utf-8") != text
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--check", action="store_true", help="fail if a committed asset is stale")
    args = parser.parse_args(argv)
    files = render()
    if args.check:
        outdated = stale(files)
        for path in outdated:
            print(f"stale: {path.relative_to(ROOT)}", file=sys.stderr)
        return 1 if outdated else 0
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files under {ASSETS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
