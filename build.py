"""Build a source-linked UX reference using only the Python standard library."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
KINDS = {"source": "Source synthesis", "application": "Our application"}


def text(value):
    return escape(str(value), quote=True)


def require_string(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")


def require_strings(value, label):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a nonempty list")
    for item in value:
        require_string(item, label)


def load_notes(folder):
    notes = []
    for path in sorted(folder.glob("*.json")):
        note = json.loads(path.read_text(encoding="utf-8"))
        for field in ("slug", "title", "summary", "added", "reviewed"):
            require_string(note.get(field), f"{path.name}: {field}")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", note["slug"]):
            raise ValueError(f"{path.name}: unsafe slug")
        for field in ("added", "reviewed"):
            date.fromisoformat(note[field])
        require_strings(note.get("tags"), f"{path.name}: tags")
        source = note.get("source")
        if not isinstance(source, dict):
            raise ValueError(f"{path.name}: source must be an object")
        for field in ("title", "publisher", "url", "published"):
            require_string(source.get(field), f"{path.name}: source.{field}")
        require_strings(source.get("authors"), f"{path.name}: source.authors")
        date.fromisoformat(source["published"])
        url = urlsplit(source["url"])
        if url.scheme != "https" or not url.netloc:
            raise ValueError(f"{path.name}: source URL must use HTTPS")
        sections = note.get("sections")
        if not isinstance(sections, list) or not sections:
            raise ValueError(f"{path.name}: sections must be a nonempty list")
        for section in sections:
            require_string(section.get("heading"), f"{path.name}: section heading")
            if section.get("kind") not in KINDS:
                raise ValueError(f"{path.name}: label each section source or application")
            if not any(section.get(key) for key in ("paragraphs", "items", "table")):
                raise ValueError(f"{path.name}: empty section")
            for key in ("paragraphs", "items"):
                if key in section:
                    require_strings(section[key], f"{path.name}: {key}")
            if "table" in section:
                table = section["table"]
                require_strings(table.get("headers"), f"{path.name}: table headers")
                if not isinstance(table.get("rows"), list) or not table["rows"]:
                    raise ValueError(f"{path.name}: table rows are required")
                for row in table["rows"]:
                    require_strings(row, f"{path.name}: table row")
                    if len(row) != len(table["headers"]):
                        raise ValueError(f"{path.name}: table row width differs")
        notes.append(note)
    if not notes:
        raise ValueError("Add at least one note before publishing")
    if len({note["slug"] for note in notes}) != len(notes):
        raise ValueError("Note slugs must be unique")
    return sorted(notes, key=lambda note: (note["added"], note["slug"]), reverse=True)


def page(title, description, body, prefix=""):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{text(description)}">
  <meta name="color-scheme" content="light">
  <title>{text(title)} | UX Fieldnotes</title>
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/style.css">
  <script src="{prefix}assets/search.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header wrap">
    <a class="brand" href="{prefix or './'}" aria-label="UX Fieldnotes home"><span class="brand-mark" aria-hidden="true">ux.</span> FIELDNOTES</a>
    <nav aria-label="Main"><a href="{prefix or './'}#library">The library</a><a href="{prefix or './'}#approach">Our approach</a></nav>
  </header>
  <main id="main" class="wrap">{body}</main>
  <footer class="wrap site-footer"><span>UX Fieldnotes / A living reference</span><span>Original notes. Credited sources. Continuous learning.</span></footer>
</body>
</html>
"""


def render_section(section):
    result = f'<section class="note-section"><p class="eyebrow">{KINDS[section["kind"]]}</p><h2>{text(section["heading"])}</h2>'
    for paragraph in section.get("paragraphs", []):
        result += f"<p>{text(paragraph)}</p>"
    if "items" in section:
        result += "<ul>" + "".join(f"<li>{text(item)}</li>" for item in section["items"]) + "</ul>"
    if "table" in section:
        table = section["table"]
        result += f'<div class="table-scroll" role="region" aria-label="{text(section["heading"])}" tabindex="0"><table>'
        result += f'<caption>{text(section["heading"])}</caption><thead><tr>'
        result += "".join(f'<th scope="col">{text(cell)}</th>' for cell in table["headers"])
        result += "</tr></thead><tbody>"
        for row in table["rows"]:
            result += "<tr>" + "".join(
                f'<th scope="row">{text(cell)}</th>' if index == 0 else f"<td>{text(cell)}</td>"
                for index, cell in enumerate(row)
            ) + "</tr>"
        result += "</tbody></table></div>"
    return result + "</section>"


def render_note(note):
    source = note["source"]
    tags = "".join(f'<span class="tag">{text(tag)}</span>' for tag in note["tags"])
    body = f"""
    <article class="note">
      <a class="back-link" href="../../#library">&larr; Back to the library</a>
      <header class="note-header">
        <p class="eyebrow">Reading note / {text(note["added"])}</p>
        <h1>{text(note["title"])}</h1>
        <p class="lede">{text(note["summary"])}</p>
        <div class="tags">{tags}</div>
      </header>
      <aside class="source-box" aria-label="Original source">
        <p class="eyebrow">Start with the source</p>
        <a class="source-title" href="{text(source["url"])}">{text(source["title"])} &nearr;</a>
        <p>{text(", ".join(source["authors"]))} / {text(source["publisher"])}</p>
        <p class="small">Source page dated <time datetime="{source["published"]}">{source["published"]}</time>.
        Reviewed <time datetime="{note["reviewed"]}">{note["reviewed"]}</time>.</p>
        <p class="small">An independent, original synthesis. Not a reproduction, endorsement, or substitute for the article.
        Application sections are our interpretation, not the authors' research findings.</p>
      </aside>
      {"".join(render_section(section) for section in note["sections"])}
      <a class="back-link" href="../../#library">&larr; Explore the library</a>
    </article>"""
    return page(note["title"], note["summary"], body, "../../")


def render_index(notes):
    topics = sorted({tag for note in notes for tag in note["tags"]})
    options = "".join(f'<option value="{text(tag)}">{text(tag)}</option>' for tag in topics)
    cards = []
    for index, note in enumerate(notes, 1):
        search_text = " ".join(
            [note["title"], note["summary"], *note["tags"], note["source"]["title"], note["source"]["publisher"]]
            + [str(value) for section in note["sections"] for value in section.values()]
        )
        tags = "".join(f'<span class="tag">{text(tag)}</span>' for tag in note["tags"])
        cards.append(f"""
        <article class="note-card" data-note data-search="{text(search_text)}" data-tags="{text(json.dumps(note["tags"]))}">
          <div class="card-top"><span class="eyebrow">Reading note {index:02d}</span><time datetime="{note["added"]}">{note["added"]}</time></div>
          <h3><a href="notes/{note["slug"]}/">{text(note["title"])}</a></h3>
          <p>{text(note["summary"])}</p>
          <div class="tags">{tags}</div>
          <div class="card-bottom"><span>Source: {text(note["source"]["publisher"])}</span><a href="notes/{note["slug"]}/" aria-label="Read {text(note["title"])}">Read note &rarr;</a></div>
        </article>""")
    count = len(notes)
    body = f"""
    <section class="hero" aria-labelledby="hero-title">
      <div>
        <p class="eyebrow"><span class="status-dot" aria-hidden="true"></span> A growing UX knowledge base</p>
        <h1 id="hero-title">Better questions.<br><em>Better experiences.</em></h1>
        <p class="lede">Ideas worth keeping. Research worth applying.<br>A working library of UX lessons, one thoughtful read at a time.</p>
        <a class="button" href="#library">Explore the fieldnotes <span aria-hidden="true">&darr;</span></a>
      </div>
      <aside class="hero-aside" aria-label="Library snapshot">
        <span class="aside-index">THE COLLECTION / ALWAYS GROWING &rarr;</span>
        <p class="aside-quote">Read.<br>Connect.<br><span>Put it to work.</span></p>
        <div class="stats"><div><strong>{count:02d}</strong><span>{"reference" if count == 1 else "references"}</span></div><div><strong>{len(topics):02d}</strong><span>topics</span></div></div>
        <p class="small">Built to grow with every article and every better question.</p>
      </aside>
    </section>
    <section id="library" class="library" aria-labelledby="library-title">
      <div class="section-heading"><div><p class="eyebrow">The library</p><h2 id="library-title">From reading to practice.</h2></div><p>Less collecting. More understanding.</p></div>
      <div class="filters" data-filters hidden>
        <div><label for="search">Search the notes</label><input id="search" type="search" placeholder="Try research, prototypes, accessibility..." autocomplete="off"></div>
        <div><label for="topic">Explore a topic</label><select id="topic"><option value="">All topics</option>{options}</select></div>
      </div>
      <noscript><p>Search needs JavaScript. All notes are listed below.</p></noscript>
      <p id="result-count" class="small" role="status">{count} {"note" if count == 1 else "notes"} in the library</p>
      <div class="note-grid">{"".join(cards)}</div>
      <div id="empty-state" class="empty-state" hidden><h3>No matching notes yet.</h3><p>Try a broader term or another topic.</p><button id="clear-filters" type="button">Clear filters</button></div>
    </section>
    <section id="approach" class="approach" aria-labelledby="approach-title">
      <div><p class="eyebrow">How we learn</p><h2 id="approach-title">A reference.<br>Not a scrapbook.</h2></div>
      <div class="approach-steps">
        <div><span class="eyebrow">01 / Understand</span><h3>Keep the source in view.</h3><p>Every note credits the original article and records when it was reviewed.</p></div>
        <div><span class="eyebrow">02 / Distill</span><h3>Make the lesson useful.</h3><p>Original synthesis, decision aids, and explicit limits. No copied articles or borrowed certainty.</p></div>
        <div><span class="eyebrow">03 / Apply</span><h3>Separate ideas from evidence.</h3><p>Practical examples are labeled as our interpretation. Real project findings need real research.</p></div>
      </div>
    </section>"""
    return page("A living UX knowledge base", "Original, source-linked UX learning notes with practical applications and clear limits.", body)


def build(output):
    notes = load_notes(ROOT / "content" / "notes")
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
    (output / "index.html").write_text(render_index(notes), encoding="utf-8")
    for note in notes:
        folder = output / "notes" / note["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render_note(note), encoding="utf-8")
    (output / ".nojekyll").touch()
    print(f"Built {len(notes)} note(s) into {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    build(parser.parse_args().output)
