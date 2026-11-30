"""Render real RuleProof command output as terminal-style SVG images for the documentation.

Usage: python scripts/render_terminal.py   (runs the commands below, writes docs/assets/term-*.svg)"""
import html
import os
import subprocess
import sys
import textwrap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COMMANDS = {
    "term-check.svg": (["check", "examples/comparison/inert_alternatives.yml"], 6),
    "term-overlap.svg": (["overlap", "examples/overlap"], 8),
    "term-exclusions.svg": (["exclusions", "examples/rule_vss.yml"], 16),
    "term-diff.svg": (["diff", "examples/rule_v1.yml", "examples/rule_v2.yml"], 10),
    "term-repair.svg": (["repair", "examples/repair/raw_disk.yml", "--benign", "examples/repair/benign.jsonl"], 22),
}
WIDTH_CHARS, CHAR_W, LINE_H = 104, 7.6, 18
COLORS = {"bg": "#ffffff", "bar": "#f3f5f8", "edge": "#dde3ea", "fg": "#1b2b40", "dim": "#7a8899", "prompt": "#0f766e",
          "warn": "#a15c07", "bad": "#b42318", "good": "#0f766e"}


def colour(line):
    if any(word in line for word in ("EVADABLE_FREE", "NARROWED", "lost detections", "CHANGED")):
        return COLORS["warn"]
    if any(word in line for word in ("RECOMMEND", "UNSAT", "cannot suppress", "EQUIVALENT", "redundant identifier",
                                     "DUPLICATE", "REDUNDANT")):
        return COLORS["good"]
    if line.startswith(("      e.g.", "      bound witness", "  benign split", "  benefit/alert")):
        return COLORS["dim"]
    return COLORS["fg"]


def render(args, max_lines):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, "src"), COLUMNS="120")
    result = subprocess.run([sys.executable, "-m", "ruleproof", *args], cwd=ROOT, env=env,
                            capture_output=True, text=True, timeout=300)
    lines = []
    for raw in result.stdout.rstrip().splitlines():
        indent = len(raw) - len(raw.lstrip())
        lines.extend(textwrap.wrap(raw, WIDTH_CHARS, subsequent_indent=" " * (indent + 2)) or [""])
    shown = lines[:max_lines] + (["…"] if len(lines) > max_lines else [])
    rows = [("$ ruleproof " + " ".join(args), COLORS["prompt"])] + [(l, colour(l)) for l in shown]
    width = int(WIDTH_CHARS * CHAR_W + 40)
    height = 44 + len(rows) * LINE_H + 16
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
           f'role="img" aria-label="Output of ruleproof {html.escape(args[0])}">',
           f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="{COLORS["bg"]}" stroke="{COLORS["edge"]}"/>',
           f'<path d="M0.5 30 V12.5 a12 12 0 0 1 12 -12 H{width - 12.5} a12 12 0 0 1 12 12 V30 Z" fill="{COLORS["bar"]}" stroke="{COLORS["edge"]}"/>']
    for i in range(3):
        out.append(f'<circle cx="{22 + i * 16}" cy="15.5" r="4.5" fill="#d3dae3"/>')
    out.append(f'<text x="{width / 2}" y="19.5" text-anchor="middle" fill="{COLORS["dim"]}" '
               f'font-family="Inter, -apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="11">ruleproof</text>')
    for i, (line, fill) in enumerate(rows):
        y = 52 + i * LINE_H
        out.append(f'<text x="20" y="{y}" fill="{fill}" xml:space="preserve" '
                   f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="12.5">'
                   f'{html.escape(line)}</text>')
    out.append("</svg>\n")
    return "".join(out), result.returncode


def main():
    for name, (args, max_lines) in COMMANDS.items():
        svg, code = render(args, max_lines)
        with open(os.path.join(ROOT, "docs", "assets", name), "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"wrote {name} (exit {code})")


if __name__ == "__main__":
    main()
