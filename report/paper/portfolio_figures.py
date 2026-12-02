"""Rebuild presentation figures from released aggregates using ReportLab."""
import json
from pathlib import Path

from reportlab.graphics import renderPDF, renderSVG
from reportlab import rl_config
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[2]
INK = HexColor("#172b40")
MUTED = HexColor("#475b70")
TEAL = HexColor("#087d76")
RUST = HexColor("#a04431")
BLUE = HexColor("#2a5486")
PALE = HexColor("#edf4f9")
WIDTH = 480


def load(name):
    return json.loads((ROOT / name).read_text())


def label(drawing, x, y, value, *, size=10, color=INK, bold=False):
    drawing.add(String(x, y, str(value), fontSize=size, fillColor=color,
                       fontName="Helvetica-Bold" if bold else "Helvetica"))


def boxes(items):
    drawing = Drawing(WIDTH, 24 + 34 * len(items))
    for index, (title, detail) in enumerate(items):
        y = drawing.height - 35 - 34 * index
        drawing.add(Rect(16, y, 447, 27, fillColor=PALE, strokeColor=None))
        label(drawing, 26, y + 10, title, bold=True)
        label(drawing, 188, y + 10, detail, size=9)
        if index < len(items) - 1:
            drawing.add(Line(240, y - 6, 240, y, strokeColor=BLUE))
    return drawing


def bars(rows, maximum, unit, fmt=str):
    drawing = Drawing(WIDTH, 40 + 24 * len(rows))
    start, span = 188, 244
    label(drawing, start, drawing.height - 14, f"0 to {maximum} {unit}", color=MUTED, size=9)
    for index, (name, value, color) in enumerate(rows):
        y = drawing.height - 38 - 24 * index
        label(drawing, 5, y + 1, name, size=9)
        drawing.add(Rect(start, y - 2, span, 11, fillColor=PALE, strokeColor=None))
        drawing.add(Rect(start, y - 2, span * value / maximum, 11, fillColor=color, strokeColor=None))
        label(drawing, start + span * value / maximum + 5, y, fmt(value), size=8)
    return drawing


def contrasts(rows):
    drawing = Drawing(WIDTH, 110)
    def x(value):
        return 225 + (value + .03) * 5400
    drawing.add(Line(x(0), 25, x(0), 91, strokeColor=RUST))
    label(drawing, 225, 96, "Fallback minus B4 · descriptive 95% interval", size=9, color=MUTED)
    for i, (name, values) in enumerate(rows):
        y = 70 - i * 29
        low, high = values["interval_95"]
        label(drawing, 5, y, name, size=9)
        label(drawing, 101, y, f'{values["selective_loss"]:.4f} / {values["reference_loss"]:.4f}', size=9)
        drawing.add(Line(x(low), y+3, x(high), y+3, strokeColor=BLUE, strokeWidth=2))
        drawing.add(Polygon([x(values["delta"])-4,y+3,x(values["delta"]),y+7,x(values["delta"])+4,y+3,x(values["delta"]),y-1], fillColor=BLUE,strokeColor=None))
    for tick in (-.03, -.02, -.01, 0):
        label(drawing, x(tick)-8, 12, f"{tick:.2f}", size=8)
    return drawing


def figures():
    phase1 = load("experiments/evidence_shift/preliminary-summary.json")
    phase2 = load("analysis/tables/phase-i-diagnosis.json")["cells"]
    phase3 = load("analysis/tables/phase-iii-paired-summary.json")
    budget = load("analysis/tables/phase-iii-pilot.json")["domains"]
    domains = {"scheduling": "Scheduling", "task_management": "Task management"}
    yield "architecture", boxes([
        ("Input", "User request + public evidence, schemas and constraints"),
        ("Local proposer", "Qwen3-4B generates an action and an optional question"),
        ("Bounded repair", "Public trigger allows one retry in the repair study"),
        ("Verifier and route", "Public B4 checks precede ACT, CLARIFY or ABSTAIN"),
        ("Sandbox", "Simulated execution enforces permission and prerequisites"),
        ("Private evaluation", "Evaluator alone reads hidden truth and scores outcomes"),
    ])
    yield "progression", boxes([
        ("I. Sealed evaluation", f'{phase1["families"]} families and {phase1["siblings"]} cases'),
        ("II. Oracle diagnosis", "Retrospective replay isolates task and proposal constraints"),
        ("III. Matched retries", "Disposable repair pilot with equal call allowances"),
        ("IV. External feasibility", "Source and compatibility review before execution"),
    ])
    yield "sealed-loss", contrasts([(v, phase1["contrasts"]["sealed_shift"][k]) for k,v in domains.items()])
    shifted = [v for k,v in phase2.items() if k.startswith("sealed_shift/")]
    yield "oracle-opportunity", bars([
        ("Frozen-proposal hindsight", sum(v["O"]["outcomes"].get("GOOD",0) for v in shifted), BLUE),
        ("Full-menu hindsight", sum(v["menu_exhaustive_proposal_ceiling"]["actual_world"] for v in shifted), BLUE),
        ("Public proposer + B4 replay", sum(v["scripted_public_proposer_B4_outcomes"].get("GOOD",0) for v in shifted), TEAL),
    ], 12, "supported completions")
    series = [(f"{name} · {label}", phase3[domain]["arms"][arm])
              for domain,name in domains.items()
              for arm,label in (("G0","Initial"),("G1","Either retry"),("G2","Deterministic"))]
    drawing = bars([(name, values["outcomes"].get("GOOD",0), TEAL) for name,values in series],32,"cases per domain")
    for i, (_, values) in enumerate(series):
        bad = values["outcomes"].get("BAD",0)
        y = drawing.height-38-24*i
        label(drawing, 400, y, f"{bad} incorrect", size=8,color=RUST)
    yield "retry-outcomes", drawing
    yield "retry-loss", bars([(name, values["mean_loss"], BLUE) for name,values in series],1.25,"mean loss",lambda x:f"{x:.4f}")
    yield "retry-budget", bars([(f"{label} · {field.split('_')[0]}",sum(d["requests"][arm][field] for d in budget.values()),color)
                               for arm,label,color in (("G1","Count-aware retry",BLUE),("G3","Guided repair",TEAL))
                               for field in ("input_tokens","output_tokens")],8000,"tokens")
    yield "decomposition", boxes([
        ("Full-menu oracle", "Best loss across enumerated eligible actions and abstention"),
        ("Generation gap", "Candidate-oracle loss minus full-menu oracle loss"),
        ("Selection gap", "Deployed loss minus candidate-oracle loss"),
        ("Total regret", "Generation gap plus selection gap"),
    ])


if __name__ == "__main__":
    rl_config.invariant = 1
    for name, drawing in figures():
        renderSVG.drawToFile(drawing, str(ROOT / "analysis/figures/portfolio" / f"{name}.svg"))
        renderPDF.drawToFile(drawing, str(ROOT / "report/paper/figures" / f"{name}.pdf"))
