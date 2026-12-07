"""Build the Korikath Knowledge website from content/*.md.

Usage (from the repository root):
    python tools/build.py

Writes index.html, projects/..., licence/..., sitemap.xml and robots.txt
at the repository root, ready for GitHub Pages. See content/README.md for
the Markdown conventions this script understands.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
TEMPLATE = ROOT / "templates" / "base.html"
SITE_URL = "https://korikath.org"
LICENCE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"
ASSET_VERSION = "7"

NAV = [("Home", "/"), ("Projects", "/projects/"), ("Licence", "/licence/")]
TYPE_LABEL = {"flagship": "flagship project", "special": "special project"}
STAT_RE = re.compile(r"^\*\*([~\d][^*]*)\*\*\s*(.*)$")


# ---------- inline ----------

def inline(text: str, heading: bool = False) -> str:
    """Escape text and render links, bold, italics and (in headings) the script keyword."""
    links: list[str] = []

    def keep_link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        ext = url.startswith("http")
        attrs = f' href="{html.escape(url)}"' + (' rel="noopener"' if ext else "")
        links.append(f"<a{attrs}>{inline(label)}</a>")
        return f"\x00{len(links) - 1}\x00"

    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", keep_link, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    if heading:
        text = re.sub(r"_(.+?)_", r'<span class="kw">\1</span>', text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], text)


# ---------- blocks ----------

def parse_blocks(md: str) -> list[dict]:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.splitlines()
    blocks: list[dict] = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if m := re.match(r"^(#{1,3})\s+(.*?)(?:\s+\{\.([\w-]+)\})?$", line):
            blocks.append({"t": f"h{len(m.group(1))}", "text": m.group(2), "cls": m.group(3)})
            i += 1
        elif line.startswith("::"):
            blocks.append({"t": "directive", "name": line[2:].strip()})
            i += 1
        elif line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").strip())
                i += 1
            text = " ".join(buf)
            text = re.sub(r"^\*\*Callout:\*\*\s*", "", text)
            blocks.append({"t": "callout", "text": text})
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-*:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append({"t": "table", "rows": [r for r in rows if any(r)]})
        elif re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                items.append(re.sub(r"^[-*]\s+", "", lines[i]).strip())
                i += 1
            blocks.append({"t": "list", "items": items})
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#|>|\||[-*]\s|::)", lines[i]):
                buf.append(lines[i].strip())
                i += 1
            for part in split_actions(buf):
                blocks.append(part)
    return blocks


def split_actions(buf: list[str]) -> list[dict]:
    """Lines that are only a [[button]](url) or a [script link →](url) become actions."""
    out: list[dict] = []
    para: list[str] = []
    for ln in buf:
        b = re.fullmatch(r"\[\[(.+?)\]\]\((\S+?)\)", ln)
        s = re.fullmatch(r"\[(.+?)\s*→\]\((\S+?)\)", ln)
        if b or s:
            if para:
                out.append({"t": "p", "text": " ".join(para)})
                para = []
            kind = "button" if b else "script"
            out.append({"t": "action", "kind": kind, "text": (b or s).group(1), "url": (b or s).group(2)})
        else:
            para.append(ln)
    if para:
        out.append({"t": "p", "text": " ".join(para)})
    return out


# ---------- rendering ----------

def is_eyebrow(b: dict) -> bool:
    """An eyebrow is a short, lowercase, italic-only line (script words are lowercase)."""
    return b["t"] == "p" and bool(re.fullmatch(r"\*[a-z][^*]*\*", b["text"]))


def slug(text: str) -> str:
    plain = re.sub(r"[_*]", "", text).lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def heading(level: int, text: str, cls: str | None = None) -> str:
    c = f' class="{cls}"' if cls else ""
    anchor = f' id="{slug(text)}"' if level == 2 else ""
    return f"<h{level}{anchor}{c}>{inline(text, heading=True)}</h{level}>"


def stat_items(pairs: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="stat{" stat-wide" if re.search(r"[a-z]", n) else ""}"><dt>{html.escape(n)}</dt><dd>{inline(label)}</dd></div>'
        for n, label in pairs
    )
    return f'<dl class="stats">{items}</dl>'


def render_action(b: dict) -> str:
    url = html.escape(b["url"])
    ext = ' rel="noopener"' if b["url"].startswith("http") else ""
    if b["kind"] == "button":
        return f'<a class="btn btn-primary" href="{url}"{ext}>{inline(b["text"])}</a>'
    return f'<a class="script-link" href="{url}"{ext}>{inline(b["text"])}<span class="arrow" aria-hidden="true"></span></a>'


def render_blocks(blocks: list[dict], ctx: dict) -> str:
    out: list[str] = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        t = b["t"]
        nxt = blocks[i + 1]["t"] if i + 1 < len(blocks) else None
        if t == "p" and re.fullmatch(r"\*[^*]+\*", b["text"]):
            # italic-only paragraph: an eyebrow before a heading, otherwise a note
            prev = blocks[i - 1]["t"] if i > 0 else None
            if nxt in ("h1", "h2", "h3") and prev not in ("h1", "h2", "h3") and is_eyebrow(b):
                out.append(f'<p class="eyebrow">{html.escape(b["text"].strip("*"))}</p>')
            else:
                out.append(f'<p class="note">{html.escape(b["text"].strip("*"))}</p>')
        elif t == "p":
            out.append(f"<p>{inline(b['text'])}</p>")
        elif t in ("h1", "h2", "h3"):
            out.append(heading(int(t[1]), b["text"]))
        elif t == "action":
            group = []
            while i < len(blocks) and blocks[i]["t"] == "action":
                group.append(render_action(blocks[i]))
                i += 1
            out.append(f'<div class="actions">{"".join(group)}</div>')
            continue
        elif t == "callout":
            out.append(
                '<div class="callout-wrap"><img class="callout-star" src="/assets/img/graphics/star.svg" alt="" width="56" height="56">'
                f'<p class="callout">{inline(b["text"])}</p></div>'
            )
        elif t == "table":
            rows = b["rows"]
            if rows and all(len(r) == 2 and STAT_RE.match(r[0] + " ") for r in rows):
                out.append(stat_items([(STAT_RE.match(r[0]).group(1), r[1]) for r in rows]))
            else:
                body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
                out.append(f"<table>{body}</table>")
        elif t == "list":
            items = b["items"]
            if all(STAT_RE.match(it) for it in items):
                out.append(stat_items([STAT_RE.match(it).groups() for it in items]))
            else:
                out.append("<ul>" + "".join(f"<li>{inline(it)}</li>" for it in items) + "</ul>")
        elif t == "directive" and b["name"] == "projects":
            out.append(project_cards(ctx["projects"]))
        i += 1
    return "\n".join(out)


def render_section_body(blocks: list[dict], ctx: dict) -> str:
    """Inside a section, two or more h3 groups become a grid of frame cards."""
    h3s = [k for k, b in enumerate(blocks) if b["t"] == "h3"]
    if len(h3s) < 2:
        return render_blocks(blocks, ctx)
    head = render_blocks(blocks[: h3s[0]], ctx)
    cards = []
    for n, start in enumerate(h3s):
        end = h3s[n + 1] if n + 1 < len(h3s) else len(blocks)
        cards.append(
            '<article class="frame-card"><header class="frame-card-head">'
            f"{heading(3, blocks[start]['text'])}</header>"
            f'<div class="frame-card-body">{render_blocks(blocks[start + 1:end], ctx)}</div></article>'
        )
    return f'{head}<div class="card-grid">{"".join(cards)}</div>'


def project_cards(projects: list[dict]) -> str:
    cards = []
    for p in projects:
        fm = p["fm"]
        stats = fm.get("card_stats") or []
        stat_html = stat_items([(str(s[0]), str(s[1])) for s in stats]) if stats else ""
        feature = " is-feature" if fm.get("type") == "flagship" else ""
        eyebrow = f'<p class="eyebrow">{TYPE_LABEL[fm["type"]]}</p>' if fm.get("type") in TYPE_LABEL else ""
        cards.append(
            f'<article class="frame-card project-card{feature}">'
            f'<header class="frame-card-head">{eyebrow}'
            f'<h3><a href="{p["url"]}">{html.escape(fm["title"])}</a></h3></header>'
            f'<div class="frame-card-body"><img class="card-art" src="/assets/img/{fm.get("art", "characters/volunteer_group")}.svg" alt="" loading="lazy">'
            f'<p>{inline(fm.get("summary", fm.get("description", "")))}</p>{stat_html}</div>'
            f'<footer class="frame-card-foot"><a class="script-link" href="{p["url"]}" aria-label="View more about {html.escape(fm["title"])}">view more<span class="arrow" aria-hidden="true"></span></a></footer>'
            "</article>"
        )
    return f'<div class="card-grid project-grid">{"".join(cards)}</div>'


def hero_art(fm: dict) -> str:
    art = fm.get("art")
    if art == "ribbon":
        return (ROOT / "templates" / "hero-ribbon.svg").read_text(encoding="utf-8")
    if not art:
        return ""
    return (
        f'<div class="hero-art-tile"><img src="/assets/img/{art}.svg" alt="" width="420" height="420">'
        '<img class="pop" src="/assets/img/graphics/pop_one_sided.svg" alt="" width="64" height="64"></div>'
    )


def render_page(fm: dict, md: str, ctx: dict) -> str:
    blocks = parse_blocks(md)
    first_h2 = next((k for k, b in enumerate(blocks) if b["t"] == "h2"), len(blocks))
    hero_blocks, rest = blocks[:first_h2], blocks[first_h2:]
    home = fm.get("art") == "ribbon"
    parts = [
        f'<section class="hero{" hero-home" if home else ""}"><div class="container hero-grid">'
        f'<div class="hero-text">{render_blocks(hero_blocks, ctx)}</div>'
        f'<div class="hero-art">{hero_art(fm)}</div></div></section>'
    ]
    # split the rest into sections at each h2 (an eyebrow paragraph just before an h2 belongs to it)
    sections: list[list[dict]] = []
    for b in rest:
        if b["t"] == "h2" or not sections:
            if sections and sections[-1] and is_eyebrow(sections[-1][-1]):
                carry = sections[-1].pop()
                sections.append([carry, b])
            else:
                sections.append([b])
        else:
            sections[-1].append(b)
    for sec in sections:
        h2 = next((b for b in sec if b["t"] == "h2"), None)
        cls = f" section-{h2['cls']}" if h2 and h2.get("cls") else ""
        parts.append(f'<section class="section{cls}"><div class="container">{render_section_body(sec, ctx)}</div></section>')
    return "\n".join(parts)


# ---------- site ----------

def read(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, flags=re.S)
    return (yaml.safe_load(m.group(1)) or {}, m.group(2)) if m else ({}, text)


def url_for(path: Path) -> str:
    rel = path.relative_to(CONTENT).with_suffix("")
    parts = [p for p in rel.parts if p != "index"]
    return "/" + "".join(f"{p}/" for p in parts)


def out_path(url: str) -> Path:
    return ROOT / url.strip("/") / "index.html" if url != "/" else ROOT / "index.html"


def nav_html(url: str) -> str:
    items = []
    for label, href in NAV:
        current = url == href or (href != "/" and url.startswith(href))
        aria = ' aria-current="page"' if current else ""
        items.append(f'<li><a href="{href}"{aria}>{label}</a></li>')
    return "".join(items)


def main() -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    pages = []
    for path in sorted(CONTENT.rglob("*.md")):
        if path.name == "README.md":
            continue
        fm, md = read(path)
        pages.append({"path": path, "fm": fm, "md": md, "url": url_for(path)})
    projects = sorted(
        (p for p in pages if p["url"].startswith("/projects/") and p["url"] != "/projects/"),
        key=lambda p: p["fm"].get("order", 99),
    )
    ctx = {"projects": projects}
    for p in pages:
        fm = p["fm"]
        title = fm["title"] if p["url"] == "/" else f'{fm["title"]} · Korikath Knowledge'
        page = (
            template.replace("{{title}}", html.escape(title))
            .replace("{{description}}", html.escape(fm.get("description", "")))
            .replace("{{canonical}}", SITE_URL + p["url"])
            .replace("{{licence}}", LICENCE_URL)
            .replace("{{v}}", ASSET_VERSION)
            .replace("{{nav}}", nav_html(p["url"]))
            .replace("{{body}}", render_page(fm, p["md"], ctx))
            # hidden pages (e.g. /docs/) stay out of search engines and the sitemap
            .replace("{{robots}}", '<meta name="robots" content="noindex, nofollow, noarchive">' + chr(10) if fm.get("hidden") else "")
        )
        dest = out_path(p["url"])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8", newline="\n")
        print("wrote", dest.relative_to(ROOT))
    urls = "".join(f"<url><loc>{SITE_URL}{p['url']}</loc></url>" for p in pages if not p["fm"].get("hidden"))
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print("wrote sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
