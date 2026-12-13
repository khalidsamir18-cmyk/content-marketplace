"""Reference links of the fact check: every unit a citation names (a verse, a hadith) links to its exact page.

Generic: what a citation and a link look like, and how names map to keys, come from
`fact_check.reference_links` in niche.md. One link anywhere in the draft covers every mention of its unit;
a link to another unit does not count, and the issue suggests the right URL.
"""
from __future__ import annotations

import re

from contentlib.factcheck_citation import NameTable, load_names, parse_ref, resolve_key
from contentlib.factcheck_config import LINKS_KEY, ROOT_KEY, ReferenceLinkSpec
from contentlib.factcheck_rules import strip_fenced_code, strip_front_matter
from contentlib.niche import Niche

Ranges = tuple[tuple[int, int], ...]
Unit = tuple[str, Ranges]  # (key, unit ranges)
MESSAGE = "Citation has no link to its exact source page; link it once in the article"


def check_reference_links(niche: Niche, specs: tuple[ReferenceLinkSpec, ...], draft_text: str) -> list[dict]:
    """One `missing_link` issue per cited unit that no link in the draft points to."""
    text = strip_fenced_code(strip_front_matter(draft_text))
    issues: list[dict] = []
    for index, spec in enumerate(specs):
        names = load_names(niche.root / spec.names_file, f"{ROOT_KEY}.{LINKS_KEY}[{index}].names_file")
        issues.extend(_unlinked(spec, names, text))
    return issues


def _units(pattern: re.Pattern[str], names: NameTable, text: str) -> list[tuple[str, Unit]]:
    """(matched text, unit) for every match whose name is in the names file and whose reference has a number."""
    found = []
    for match in pattern.finditer(text):
        key = resolve_key(names, (match.group("name") or "").strip())
        ranges = tuple(parse_ref(match.group("ref") or ""))
        if key is not None and ranges:
            found.append((match.group(0).strip(), (key, ranges)))
    return found


def _overlaps(cited: Unit, linked: Unit) -> bool:
    if cited[0] != linked[0]:
        return False
    return any(low <= other_high and other_low <= high
               for low, high in cited[1] for other_low, other_high in linked[1])


def _ref_text(ranges: Ranges) -> str:
    low, high = ranges[0]
    return str(low) if low == high else f"{low}-{high}"


def _unlinked(spec: ReferenceLinkSpec, names: NameTable, text: str) -> list[dict]:
    linked = [unit for pattern in spec.link_patterns for _, unit in _units(pattern, names, text)]
    issues, reported = [], set()
    for quote, unit in _units(spec.citation_pattern, names, text):
        if unit in reported or any(_overlaps(unit, other) for other in linked):
            continue
        reported.add(unit)
        url = spec.link_example.format(key=unit[0], ref=_ref_text(unit[1])) if spec.link_example else ""
        issues.append({"id": spec.id, "severity": spec.severity, "kind": "missing_link", "message": MESSAGE,
                       "quote": quote, "suggestion": url})
    return issues
