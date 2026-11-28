#!/usr/bin/env python3
"""Build index.html from template.html, style.css, site.js and papers.bib.

    python build.py            # writes index.html (what GitHub Pages serves)
    python build.py --inline   # writes preview.html with every asset embedded

Standard library only.
"""
import base64
import datetime
import html
import mimetypes
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ME = "Yu-Hsiang Wang"
# Switches: set to True to show a section, False to hide it. The items are in template.html.
SHOW_NEWS = False
SHOW_HONORS = False
LINKS = ("arxiv", "biorxiv", "url", "project", "code", "video", "slides", "poster")
LINK_LABELS = {"arxiv": "arXiv", "biorxiv": "bioRxiv", "url": "Paper", "project": "Project page",
               "code": "Code", "video": "Video", "slides": "Slides", "poster": "Poster"}


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


def parse_bib(text):
    """Small BibTeX reader: @type{key, field = {value}, ...}. Braces may nest."""
    text = re.sub(r"(?m)^\s*%.*$", "", text)
    entries, i = [], 0
    while True:
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").search(text, i)
        if not m:
            return entries
        entry, i = {"type": m.group(1).lower(), "key": m.group(2)}, m.end()
        while True:
            f = re.compile(r"\s*([\w-]+)\s*=\s*").match(text, i)
            if not f:
                break
            i = f.end()
            if text[i] == "{":
                depth, j = 0, i
                while True:
                    depth += {"{": 1, "}": -1}.get(text[j], 0)
                    if depth == 0:
                        break
                    j += 1
                value, i = text[i + 1:j], j + 1
            elif text[i] == '"':
                j = text.index('"', i + 1)
                value, i = text[i + 1:j], j + 1
            else:
                j = re.compile(r"[,\s}]").search(text, i).start()
                value, i = text[i:j], j
            entry[f.group(1).lower()] = re.sub(r"\s+", " ", value.replace("{", "").replace("}", "")).strip()
            i = re.compile(r"\s*,?").match(text, i).end()
        i = text.index("}", i) + 1
        entries.append(entry)


def esc(s):
    return html.escape(s, quote=True)


def link_href(kind, value):
    if kind == "arxiv" and not value.startswith("http"):
        return "https://arxiv.org/abs/" + value
    if kind == "biorxiv" and not value.startswith("http"):
        return "https://doi.org/" + value
    return value


def figure_html(e, href):
    name = e.get("figure")
    if not name:  # empty frame until a figure is added to assets/pubs/
        return '<div class="pub-fig" aria-hidden="true"></div>'
    src = "assets/pubs/" + name
    alt = esc("Figure from " + e["title"].split(":")[0])
    if name.lower().endswith((".mp4", ".webm")):
        media = f'<video src="{src}" autoplay muted loop playsinline aria-label="{alt}"></video>'
    else:
        media = f'<img src="{src}" alt="{alt}" loading="lazy">'
    if not href:
        return f'<div class="pub-fig pub-fig-filled">{media}</div>'
    return f'<a class="pub-fig pub-fig-filled" href="{esc(href)}" tabindex="-1" aria-hidden="true">{media}</a>'


def bibtex(e):
    """Clean citation for the BibTeX button, or "" when there is nothing to cite yet."""
    where = None
    for field in ("journal", "booktitle"):
        if e.get(field):
            where = (field, e[field])
    if not where and e.get("arxiv"):
        where = ("journal", "arXiv preprint arXiv:" + e["arxiv"].rsplit("/", 1)[-1])
    if not where and e.get("biorxiv"):
        where = ("journal", "bioRxiv")
    if not where:
        return ""
    kind = "inproceedings" if where[0] == "booktitle" else "article"
    rows = [("title", e["title"]), ("author", e["author"].replace("*", "")), where, ("year", e["year"])]
    width = max(len(k) for k, _ in rows)
    body = ",\n".join(f"  {k.ljust(width)} = {{{v}}}" for k, v in rows)
    return f"@{kind}{{{e['key']},\n{body}\n}}"


def render_pub(e, selected):
    links = [(k, link_href(k, e[k])) for k in LINKS if e.get(k)]
    href = links[0][1] if links else ""
    title = f'<a href="{esc(href)}">{esc(e["title"])}</a>' if href else esc(e["title"])
    authors, star = [], False
    for a in re.split(r"\s+and\s+", e["author"]):
        eq = a.endswith("*")
        star |= eq
        name = a.rstrip("*").strip()
        label = f"<strong>{esc(name)}</strong>" if name == ME else esc(name)
        authors.append(label + ('<span class="eq">*</span>' if eq else ""))
    badge = ""
    if e.get("venue"):
        # the year is appended unless the venue text already contains it
        label = e["venue"] if e["year"] in e["venue"] else e["venue"] + " " + e["year"]
        badge += f'<span class="venue">{esc(label)}</span>'
    if e.get("status") or not e.get("venue"):
        badge += f'<span class="venue venue-pending">{esc(e.get("status", "Preprint"))}</span>'
    link_html = "".join(f'<a href="{esc(h)}">{LINK_LABELS[k]}</a>' for k, h in links)
    cite = bibtex(e)
    cite_html = ""
    if cite:
        link_html += '<button type="button" class="bib-btn" aria-expanded="false">BibTeX</button>'
        cite_html = f'\n    <pre class="bib" hidden>{esc(cite)}</pre>'
    summary = f'\n    <p class="pub-sum">{esc(e["summary"])}</p>' if selected and e.get("summary") else ""
    figure = f"\n  {figure_html(e, href)}" if selected else ""
    card = (f'<article class="pub{"" if selected else " pub-plain"}" id="{esc(e["key"])}">{figure}\n'
            f'  <div class="pub-body">\n'
            f'    <h3>{title}</h3>\n'
            f'    <p class="pub-authors">{", ".join(authors)}</p>\n'
            f'    <p class="pub-meta">{badge}<span class="pub-links">{link_html}</span></p>{cite_html}{summary}\n'
            f'  </div>\n'
            f'</article>')
    return card, star


def render_list(entries, selected):
    cards = [render_pub(e, selected) for e in entries]
    note = '<p class="pub-note"><span class="eq">*</span> Equal contribution</p>' if any(s for _, s in cards) else ""
    return '<div class="pubs">\n' + "\n".join(c for c, _ in cards) + "\n</div>\n" + note


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    if path.endswith(".woff2"):
        mime = "font/woff2"
    with open(os.path.join(ROOT, path), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def main():
    inline = "--inline" in sys.argv
    page = read("template.html")
    page = page.replace("{{style}}", read("style.css"))
    page = page.replace("{{script}}", read("site.js"))
    entries = parse_bib(read("papers.bib"))
    chosen = [e for e in entries if e.get("selected") == "true"]
    others = [e for e in entries if e.get("selected") != "true"]
    page = page.replace("{{selected_publications}}", render_list(chosen, True))
    page = page.replace("{{other_publications}}", render_list(others, False))
    if not others:
        page = re.sub(r"(?s)[ \t]*<!-- other:start -->.*?<!-- other:end -->\n?", "", page)
    for name, show in (("news", SHOW_NEWS), ("honors", SHOW_HONORS)):
        if not show:
            page = re.sub(rf"(?s)[ \t]*<!-- {name}:start -->.*?<!-- {name}:end -->\n?", "", page)
    page = page.replace("{{updated}}", datetime.date.today().strftime("%B %Y"))
    left = re.findall(r"\{\{\w+\}\}", page)
    if left:
        sys.exit(f"template.html: unfilled placeholders {left}")
    if inline:
        page = re.sub(r'(src=|url\()(["\']?)(assets/[^"\')]+\.(?:woff2|jpg|png|svg|gif))',
                      lambda m: m.group(1) + m.group(2) + data_uri(m.group(3)), page)
    out = "preview.html" if inline else "index.html"
    with open(os.path.join(ROOT, out), "w", encoding="utf-8") as f:
        f.write(page)
    print(f"wrote {out} ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
