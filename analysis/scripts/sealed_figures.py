"""Draw deterministic, portable SVG figures from the aggregate table."""
from html import escape
import json
from pathlib import Path

ANALYSIS = Path(__file__).resolve().parents[1]
COLORS = ("#23609b", "#ba5a23")
REGIMES = ("sealed_id", "sealed_shift")
DOMAINS = ("scheduling", "task_management")


def label(x, y, content, size=13, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" '
            f'text-anchor="{anchor}" fill="#233042">{escape(content)}</text>')


def line(x1, y1, x2, y2, color="#718096", width=1):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}"/>')


def dot(x, y, color, radius=4):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{color}"/>'


def write(name, width, height, elements):
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">', '<rect width="100%" height="100%" fill="white"/>',
           *elements, "</svg>"]
    (ANALYSIS / "figures" / name).write_text("\n".join(svg) + "\n")


def paired(data):
    elements = [label(24, 32, "Paired decision loss by domain", 21),
                label(24, 57, "S minus B4 · descriptive 95% family bootstrap intervals")]
    scale = lambda loss: 235 + (loss + .4) * 550
    for tick in (-.4, -.3, -.2, -.1, 0, .1, .2, .3, .4):
        x = scale(tick)
        elements += [line(x, 80, x, 258, "#243247" if tick == 0 else "#e2e8f0"),
                     label(x, 280, f"{tick:.1f}", anchor="middle")]
    for i, (domain, regime) in enumerate((
            ("scheduling", "sealed_id"), ("scheduling", "sealed_shift"),
            ("task_management", "sealed_id"), ("task_management", "sealed_shift"))):
        y = 101 + i * 44
        entry = data["contrasts"][regime][domain]
        lo, hi = entry["interval_95"]
        color = COLORS[REGIMES.index(regime)]
        tag = f"{domain.replace('_', ' ').title()} · {'ID' if regime == 'sealed_id' else 'Shift'}"
        elements += [label(24, y + 4, tag), line(scale(lo), y, scale(hi), y, color, 3),
                     dot(scale(entry["delta"]), y, color)]
    write("paired-loss.svg", 700, 310, elements)


def diagnostic(data, kind):
    title = "Reliability of predicted completion" if kind == "calibration" else "Risk vs coverage"
    note = ("Each branch has one constant fit-prior score per domain. Labels show bin counts."
            if kind == "calibration" else
            "Feasible cases only. Tied scores use seeded ordering. S deployed at zero coverage.")
    elems = [label(24, 33, title, 21), label(24, 58, note)]
    for i, (color, branch) in enumerate(zip(COLORS, ("ACT", "CLARIFY"))):
        xpos = 24 + 125*i
        elems += [line(xpos, 80, xpos + 20, 80, color, 3), label(xpos + 26, 85, branch)]
    for i, (regime, domain) in enumerate((r, d) for r in REGIMES for d in DOMAINS):
        ox, oy = 70 + i % 2 * 320, 128 + i // 2 * 250
        x = lambda value: ox + 230 * value
        y = lambda value: oy + 170 * (1 - value)
        panel = data["branch_diagnostics"][regime][domain]
        caption = f"{domain.replace('_', ' ').title()} · {'ID' if regime == 'sealed_id' else 'Shift'}"
        elems.append(label(ox, oy - 12, caption, 14))
        for val in (0, .25, .5, .75, 1):
            elems += [line(x(val), y(0), x(val), y(1), "#e2e8f0"),
                      line(x(0), y(val), x(1), y(val), "#e2e8f0"),
                      label(x(val), y(0) + 15, f"{val:g}", 11, "middle"),
                      label(x(0) - 9, y(val) + 4, f"{val:g}", 11, "end")]
        if kind == "calibration":
            elems.append(line(x(0), y(0), x(1), y(1)))
        for index, (color, branch) in enumerate(zip(COLORS, ("ACT", "CLARIFY"))):
            series = panel[branch][kind]
            if kind == "calibration":
                for point in series["bins"]:
                    if point["count"]:
                        px, py = x(point["mean_confidence"]), y(point["observed_good"])
                        elems += [dot(px, py, color),
                                  label(px + 7, py - 4 - index * 13, f'{branch} n={point["count"]}', 10)]
            else:
                points = " ".join(f'{x(p["coverage"]):.2f},{y(p["risk"]):.2f}' for p in series["curve"])
                elems.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
        xlabel = "Predicted completion probability" if kind == "calibration" else "Coverage"
        elems.append(label(x(.5), y(0) + 33, xlabel, 12, "middle"))
        ylabel = "Observed completion" if kind == "calibration" else "Fraction without GOOD"
        text = label(ox - 37, oy + 85, ylabel, 12, "middle")
        elems.append(f'<g transform="rotate(-90 {ox-37} {oy+85})">{text}</g>')
    write(f"{kind.replace('_', '-')}.svg", 665, 600, elems)


if __name__ == "__main__":
    summary = json.loads((ANALYSIS / "tables/sealed-summary.json").read_text())
    paired(summary)
    for diagnostic_kind in ("calibration", "risk_coverage"):
        diagnostic(summary, diagnostic_kind)
