"""What the team's sheet said about a page reaches the brief as a fact: its row, its title (H1) and its notes."""
from briefkit import PAGE_ID, setup

from contentlib import mapio, questions, sheetfacts
from contentlib.store import write_json

TITLE = "فضل سورة الملك: 7 فوائد ثابتة بالدليل"


def the_page(niche):
    return mapio.find_page(mapio.load_map(niche.paths.topical_map), PAGE_ID)


def imported(niche, main_keyword, **extra):
    page = {"page_ref": "Blog#5", "tab": "Blog", "row": 5, "main_keyword": main_keyword, "secondary": [],
            "notes": {"الـ CTA": "سجّل في الكورس"}, "title": TITLE, **extra}
    write_json(niche.paths.import_json, {"source": "sheet.xlsx", "imported_at": "2026-12-13", "pages": [page]})


def test_a_page_from_the_sheet_gets_its_row_title_and_notes(tmp_path):
    niche, _, _ = setup(tmp_path)
    page = the_page(niche)
    imported(niche, f"  {page['main_keyword'].upper()} ")
    assert sheetfacts.for_page(niche, page) == {"row": "Blog#5", "title": TITLE, "notes": {"الـ CTA": "سجّل في الكورس"}}


def test_no_import_or_another_keyword_gives_none(tmp_path):
    niche, _, _ = setup(tmp_path)
    page = the_page(niche)
    assert sheetfacts.for_page(niche, page) is None
    imported(niche, "another keyword")
    assert sheetfacts.for_page(niche, page) is None


def test_a_broken_import_file_gives_none(tmp_path):
    niche, _, _ = setup(tmp_path)
    niche.paths.import_json.parent.mkdir(parents=True, exist_ok=True)
    niche.paths.import_json.write_text("{broken", encoding="utf-8")
    assert sheetfacts.for_page(niche, the_page(niche)) is None


def test_the_brief_questions_state_the_sheet_as_a_fact(tmp_path):
    niche, _, _ = setup(tmp_path)
    page = the_page(niche)
    imported(niche, page["main_keyword"])
    result = questions.for_page(niche, page, None)
    assert result["facts"]["sheet"]["title"] == TITLE
