# Building the documentation

Use the documentation branch and Python 3.12. The site uses Sphinx, MyST and Furo. It requires no model weights or robot runtime.

```bash
git switch documentation
python3.12 -m venv .venv-docs
. .venv-docs/bin/activate
python -m pip install -r docs/requirements.txt
sphinx-build -W -b html docs docs/_build/html
python -m http.server 8000 --bind 127.0.0.1 --directory docs/_build/html
```

Open [the local site](http://127.0.0.1:8000/). The overview diagrams are local SVG files. The original M0 Mermaid diagram uses a browser script from a CDN.

## Maintenance

Add new Markdown guides to the table of contents in index.md. Use relative paths to images and guides. Keep measured results linked to a specific commit. Preserve the original M0 protocol when adding follow-up experiments.

The Documentation workflow builds on pushes and pull requests targeting this branch. It uploads the HTML as a **cmcr-docs** Actions artifact with read-only repository permissions. Public Pages deployment is separate. No generated HTML belongs in the source branch.
