"""What the team's sheet said about a page: the row it came from, its title (the H1 the team chose) and its other
columns (CTA text, brand, notes). The brief states them as facts, so the team's choices reach the article."""
from __future__ import annotations

from contentlib.niche import Niche
from contentlib.store import read_json
from contentlib.textutils import normalize_text


def _imported_pages(niche: Niche) -> list[dict]:
    try:
        stored = read_json(niche.paths.import_json, default=None)
    except ValueError:
        return []  # a broken import file says nothing about the page
    pages = stored.get("pages") if isinstance(stored, dict) else None
    return [p for p in pages if isinstance(p, dict)] if isinstance(pages, list) else []


def for_page(niche: Niche, page: dict) -> dict | None:
    """The sheet row of the map page (matched by its main keyword), or None when the page did not come from it."""
    key = normalize_text(page.get("main_keyword") or "")
    found = next((p for p in _imported_pages(niche) if key and normalize_text(p.get("main_keyword") or "") == key),
                 None)
    if found is None:
        return None
    return {"row": f"{found.get('tab', '')}#{found.get('row', '')}", "title": found.get("title") or "",
            "notes": dict(found.get("notes") or {})}
