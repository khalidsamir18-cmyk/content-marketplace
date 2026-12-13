"""The Google Docs version of an export: what the editor reads in the doc the page is delivered in.

The front matter becomes a small table (H1, meta title, meta description, main keyword, live URL) above the
article, so nothing the editor needs hides in YAML. The CTA boxes come as HTML code blocks (see export.py)."""
from __future__ import annotations

from contentlib.store import split_front_matter

DOCS_SUFFIX = ".docs.md"
FIELDS = (("H1", "title"), ("Meta title", "meta_title"), ("Meta description", "meta_description"), ("URL", "url"))
HEADER = ("| Field | Value |", "| --- | --- |")
SEPARATOR = "\n\n---\n\n"


def _cell(value: object) -> str:
    """A value as one table cell: one line, its pipes escaped."""
    return " ".join(str(value).split()).replace("|", "\\|")


def docs_text(export_text: str, main_keyword: str) -> str:
    """The exported page with its front matter turned into the editor's table."""
    meta, body = split_front_matter(export_text, "export")
    rows = [("Main keyword", main_keyword)] + [(label, meta.get(key)) for label, key in FIELDS]
    lines = [*HEADER, *(f"| {label} | {_cell(value)} |" for label, value in rows if value)]
    return "\n".join(lines) + SEPARATOR + body.lstrip()
