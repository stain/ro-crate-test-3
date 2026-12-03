"""mkdocs hook: show the entity pages inside the specification.

Each version's entity pages, docs/<version>/entities/*.md, are the source of
the profile's rules (scripts/profile_tool.py). They are not published as pages
of their own: where the specification, docs/<version>/index.md, has the line
<!-- entities -->, this hook inserts them as subsections, the root data entity
first, so the specification reads as one document and its outline shows in
the menu. Links to an entity page become links to its subsection.
"""
import re
from pathlib import Path

MARKER = "<!-- entities -->"


def _entity(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta, body = (match.group(1), text[match.end():]) if match else ("", text)
    root = re.search(r"(?m)^root:\s*true\s*$", meta) is not None
    title = next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), path.stem)
    return root, title, body


def _link_to_section(text, prefix=""):
    # [Person](Person.md) on an entity page, [Person](entities/Person.md) in the specification
    return re.sub(r"\]\(" + re.escape(prefix) + r"([A-Za-z0-9_.-]+)\.md\)", r"](#\1)", text)


def on_page_markdown(markdown, page, config, files):
    if MARKER not in markdown:
        return markdown
    folder = Path(page.file.abs_src_path).parent / "entities"
    entities = sorted(((path, *_entity(path)) for path in folder.glob("*.md")),
                      key=lambda e: (not e[1], e[2].lower()))
    sections = []
    for path, _, _, body in entities:
        # one level below the specification's "## Requirements" heading
        body = re.sub(r"(?m)^(#{1,4}) ", lambda m: "#" * (len(m.group(1)) + 2) + " ", body)
        body = body.replace("\n#### Properties\n", "\n**Properties**\n", 1)
        sections.append(f'<a id="{path.stem}"></a>\n\n{_link_to_section(body).strip()}\n')
    return _link_to_section(markdown, "entities/").replace(MARKER, "\n".join(sections))
