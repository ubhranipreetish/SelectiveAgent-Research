# Build the academic report

From the repository root, run `sh report/paper/build.sh` with Tectonic 0.17.0. The build uses the Tectonic v33 bundle, XeTeX and BibTeX. A first build requires network access for the bundle cache. The script pins the document build timestamp and writes `report/paper/integrated-report.pdf`.

The TeX source is `main.tex`, with sections in `sections/` and the bibliography in `references.bib`. The `figures/` directory contains vector artwork generated from the released aggregates and documented design. To rebuild the vector PDFs and web SVGs, run `python3 -B report/paper/portfolio_figures.py` with ReportLab 4.4.9 before compiling.

Run `python3 -B site/build.py` from the repository root to rebuild the HTML reader from the integrated Markdown companion. The HTML and PDF share the same data and figures. The LaTeX build adds numbered equations and a BibTeX bibliography. The portable research verification remains `sh release/verify_portable.sh`.
