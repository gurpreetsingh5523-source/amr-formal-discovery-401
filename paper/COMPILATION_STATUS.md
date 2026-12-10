# Compilation status of the manuscript

`paper/main.pdf` is built from `main.tex` and `references.bib` with Tectonic (XeTeX), with no errors, no
undefined references and no overfull boxes:

```bash
cd paper
tectonic main.tex
# or: pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

The document uses only standard packages and no external figure files.
