"""Generate the GitHub Pages overview and complete report from tracked Markdown."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TITLE = "SelectiveAgent: Investigating Autonomous Agent Reliability Under Evidence Shift"
SUBTITLE = "An Empirical Study of Selective Decision-Making, Action Generation and Inference-Time Repair"
REPO = "https://github.com/ubhranipreetish/SelectiveAgent-Research"
TAG = "v1.3-research-portfolio"
PORTFOLIO = "https://preetish-ubhrani-portfolio.vercel.app/"
PDF = "report/paper/integrated-report.pdf"
REPORT = ROOT / "report/paper/integrated-report.md"


def page(content, description):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{escape(description)}"><title>{TITLE}</title>
<link rel="stylesheet" href="site/style.css"></head><body>{content}
<footer><div class="wrap">Preetish Ubhrani · Independent Undergraduate Research · December 2026</div></footer></body></html>
"""


def hero():
    links = (("Read report", "research-report.html"), ("Download PDF", PDF),
             ("GitHub", REPO), ("Research artifacts", f"{REPO}/releases/tag/{TAG}"),
             ("Reproduce results", "index.html#reproduce"), ("Personal portfolio", PORTFOLIO))
    nav = "".join(f'<a href="{url}"{" download" if url == PDF else ""}>{label}</a>' for label,url in links)
    return f"""<header><div class="wrap hero">
<p class="meta">Independent technical report · December 2026</p>
<h1>{TITLE}</h1><p class="subtitle">{SUBTITLE}</p>
<p><a href="https://github.com/ubhranipreetish"><strong>Preetish Ubhrani</strong></a><br>
<span class="meta">Independent Undergraduate Research<br>Newton School of Technology, Rishihood University, India</span></p><nav aria-label="Research links">{nav}</nav>
</div></header>"""


def url(target):
    if target.startswith("https://"):
        return target
    path = (REPORT.parent / target).resolve().relative_to(ROOT).as_posix()
    if path.startswith("analysis/figures/portfolio/"):
        return path
    return f"{REPO}/blob/{TAG}/{path}"


def inline(text):
    pieces = []
    for i, part in enumerate(re.split(r"(\[[^\]]+\]\([^)]+\))", text)):
        if i % 2:
            label, target = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            pieces.append(f'<a href="{escape(url(target), quote=True)}">{escape(label)}</a>')
        else:
            value = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escape(part))
            pieces.append(re.sub(r"`([^`]+)`", r"<code>\1</code>", value))
    return "".join(pieces)


def figure(src, caption):
    return f'<figure><div class="plot"><img src="{src}" alt="{escape(caption)}" loading="lazy"></div><figcaption>{escape(caption)}</figcaption></figure>'


def render_report():
    lines = iter(REPORT.read_text().split("\n## 1. Abstract",1)[1].splitlines())
    rendered = ["<h2>1. Abstract</h2>"]
    table = []
    for line in lines:
        if line.startswith("|"):
            if not re.fullmatch(r"[|: -]+", line):
                table.append([part.strip() for part in line.strip("|").split("|")])
            continue
        if table:
            rows = []
            for index, row in enumerate(table):
                tag = "th" if index == 0 else "td"
                rows.append("<tr>" + "".join(f"<{tag}>{inline(cell)}</{tag}>" for cell in row) + "</tr>")
            rendered.append('<div class="table-scroll"><table>'+"".join(rows)+"</table></div>")
            table.clear()
        if line.startswith("```"):
            code = []
            for entry in lines:
                if entry.startswith("```"):
                    break
                code.append(entry)
            rendered.append("<pre><code>"+escape("\n".join(code))+"</code></pre>")
        elif line.startswith("!["):
            caption, target = re.fullmatch(r"!\[([^\]]+)\]\(([^)]+)\)",line).groups()
            rendered.append(figure(url(target), caption))
        elif line.startswith("## "):
            rendered.append("<h2>"+inline(line[3:])+"</h2>")
        elif line.strip():
            rendered.append("<p>"+inline(line.removeprefix("- "))+"</p>")
    return page(hero() + '<main class="wrap body">' + "\n".join(rendered) + "</main>",
                "Complete browser-readable SelectiveAgent technical report")


def index():
    abstract = REPORT.read_text().split("## 1. Abstract\n\n",1)[1].split("\n\n",1)[0]
    f = "analysis/figures/portfolio/"
    return page(hero() + f"""<main class="wrap body">
<div class="metrics">
<div><b>448</b>sealed cases</div><div><b>128</b>shifted cases in diagnosis</div><div><b>64</b>matched repair cases</div><div><b>68</b>passing portable tests</div>
</div>
<h2>Abstract</h2><p>{inline(abstract)}</p>
<h2>Controlled evaluation</h2>
<p>Public evidence feeds the local proposer and verifier. The simulator enforces permissions, and an evaluator checks supported completion using private truth. Family-level pairing keeps sibling observations and proposals fixed.</p>
{figure(f+"architecture.svg","Public decision pipeline and separate private evaluation.")}
{figure(f+"progression.svg","Study progression ending in an external feasibility review.")}
<h2>Experimental findings</h2>
<h3>Sealed evaluation</h3><p>The prior fallback abstained throughout the sealed evaluation. On 64 shifted cases per domain, the scheduling loss tied B4 and the task-management difference was −0.0078, with a descriptive interval including zero.</p>
{figure(f+"sealed-loss.svg","Fallback and B4 mean loss, plus paired 95% descriptive intervals.")}
<h3>Oracle diagnosis</h3><p>Among 128 shifted cases, hindsight using frozen proposals completed <strong>1</strong>. Full-menu hindsight completed <strong>10</strong>, and retrospective replay with a public proposer and B4 completed <strong>8</strong>. All ten menu-reachable cases came from conflict plus staleness.</p>
{figure(f+"oracle-opportunity.svg","Blue represents evaluator-side hindsight. Teal represents retrospective method replay.")}
<h3>Matched retries</h3><p>Specific defect labels and count-aware retry produced identical paired outcomes on the 64-case pilot. Both improved completion. Two additional incorrect scheduling outcomes raised mean loss, while task-management loss fell.</p>
<div class="grid">{figure(f+"retry-outcomes.svg","Supported completions and incorrect outcomes per 32 cases.")}{figure(f+"retry-loss.svg","Mean realized loss by domain and method.")}</div>
{figure(f+"retry-budget.svg","Actual token counts over 28 retries per arm.")}
<h2>Read the report</h2><p><a href="research-report.html">Open the complete HTML report</a> · <a href="{PDF}" download>Download the academic PDF</a></p>
<iframe src="{PDF}" title="Academic report PDF" loading="lazy"></iframe>
<h2>Scope and external feasibility</h2><p>The learned-policy question remains unresolved. Findings are descriptive for one local model and the tested synthetic environments. Phase IV reviewed AgentAbstain compatibility and stopped before external task execution. Full inference and private oracle replay require restricted owner-side inputs.</p>
<h2 id="reproduce">Reproduce and cite</h2><p>Download and extract the release ZIP. From its SelectiveAgent directory run:</p><pre><code>sh release/verify_portable.sh</code></pre>
<p>AI assisted implementation, documentation and independent artifact review. Preetish Ubhrani directed the research and oversaw the project.</p>
<p><a href="{REPO}/blob/{TAG}/LICENSE">MIT license</a> · <a href="{REPO}/blob/{TAG}/CITATION.cff">Citation metadata</a> · <a href="{REPO}/blob/{TAG}/release/README.md">Reproduction guide</a></p>
<pre><code>@techreport{{ubhrani2026selectiveagent,
  author = {{Ubhrani, Preetish}},
  title = {{{TITLE}}},
  year = {{2026}},
  month = dec,
  type = {{Independent technical report}},
  note = {{Version 1.3}},
  url = {{https://ubhranipreetish.github.io/SelectiveAgent-Research/research-report.html}}
}}</code></pre></main>""", "Academic research portfolio and browser-readable report for SelectiveAgent")


if __name__ == "__main__":
    (ROOT / "index.html").write_text(index())
    (ROOT / "research-report.html").write_text(render_report())
