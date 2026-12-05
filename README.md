# Korikath Knowledge website

The website of Korikath Knowledge and the projects it supports. Built to the brand's design system (`Korikath-Knowledge-Design-System.pdf`).

All content is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## How it works

Pages are written in Markdown in `content/` and turned into plain HTML by one Python script. The output is static HTML and CSS with no JavaScript, ready for GitHub Pages (served from the repository root).

| Path | What it holds |
|---|---|
| `content/` | The page text, one Markdown file per page. Conventions are in `content/README.md`. |
| `templates/base.html` | The shared page: head, header, footer and licence notice. |
| `templates/hero-ribbon.svg` | The home-page brand pattern. |
| `assets/css/site.css` | Design tokens (colour, type, spacing) and every component style. |
| `assets/img/` | Logos, icons, graphics and characters, copied from `deliverables/`. |
| `tools/build.py` | Builds the site. |
| `index.html`, `projects/`, `licence/`, `sitemap.xml`, `robots.txt` | Built output. Don't edit these by hand. |
| `deliverables/` | The original brand files from the designer. |

## Build

Needs Python 3 with PyYAML.

```
python tools/build.py
```

After changing `assets/css/site.css`, raise `ASSET_VERSION` in `tools/build.py` so browsers fetch the new file.

## Preview locally

```
python -m http.server 8090
```

Then open http://localhost:8090. Links are root-relative, so open the site through a server, not as a file.

## Publishing

GitHub Pages serves the `main` branch of this repository at https://korikath.org (set by `CNAME`). `.nojekyll` stops Pages from running Jekyll. Build, then commit and push the built files with your changes.

The original brand files (`deliverables/`) are not in the repository; the web-ready copies are in `assets/img/`.
