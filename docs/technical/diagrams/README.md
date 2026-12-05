# Diagrams

The infrastructure diagrams of the technical documentation, generated from code so they stay on an exact grid. Each `*.py` writes its `.drawio`, which draw.io opens and edits as usual.

```bash
python3 local_infra.py && python3 production_infra.py
for f in local_infra production_infra; do
  drawio -x -f pdf --crop -b 10 -o $f.pdf $f.drawio   # for LaTeX
  drawio -x -f png -s 2 -b 20 -o $f.png $f.drawio     # for Markdown
done
```
