"""A team's content plan read as a mastersheet: a title (H1) per row, the keywords in one cell, a language column."""
from sheetkit import DOC, DOMAIN, write_workbook
from support import make_niche

from contentlib import importer
from contentlib.mastersheet import read_mastersheet
from contentlib.store import read_json

HEADERS = ["Title>>H1", "Kws", "الماركة", "Link draft docs ", "الـ CTA", "اللغة"]
PLAN = [
    HEADERS,
    ["اسعار ساعات لاكوست في مصر 2026", "اسعار ساعات لاكوست", "Lacoste", None, "تصفح ساعات لاكوست", "عربي"],
    ["Are CK Watches Really Swiss?",
     "calvin klein swiss made watch\ncalvin klein swiss watch (20) | ck swiss price (10)",
     "Calvin Klein", DOC, "Shop CK watches", "English"],
    ["ضبط ساعة naviforce خطوة بخطوة", "ضبط ساعة naviforce\nكيفية ضبط ساعة naviforce (20)", "Naviforce", None, None,
     "عربي"],
    ["مجموعات مايكل كورس", "— مفيش كلمات في شيت Michael Kors", "Michael Kors", DOC, None, "عربي"],
    ["ساعات ارماني", "سعر ساعة armani exchange (1,200)", "Armani Exchange", None, None, None],
]


def read(tmp_path, tabs, **kwargs):
    return read_mastersheet(write_workbook(tmp_path / "plan.xlsx", tabs), DOMAIN, **kwargs)


def by_keyword(rows):
    return {r.main_keyword: r for r in rows}


def test_keywords_cell_gives_the_main_keyword_first_and_the_secondaries_after(tmp_path):
    rows, _ = read(tmp_path, {"Dec": PLAN})
    found = by_keyword(rows)
    assert found["calvin klein swiss made watch"].secondary == ("calvin klein swiss watch", "ck swiss price")
    assert found["ضبط ساعة naviforce"].secondary == ("كيفية ضبط ساعة naviforce",)
    assert found["اسعار ساعات لاكوست"].secondary == ()


def test_search_volumes_written_after_a_keyword_are_dropped(tmp_path):
    rows, _ = read(tmp_path, {"Dec": PLAN})
    assert "سعر ساعة armani exchange" in by_keyword(rows)


def test_title_column_is_kept_as_the_rows_title_not_a_note(tmp_path):
    rows, _ = read(tmp_path, {"Dec": PLAN})
    lacoste = by_keyword(rows)["اسعار ساعات لاكوست"]
    assert lacoste.title == "اسعار ساعات لاكوست في مصر 2026"
    assert "Title>>H1" not in lacoste.notes
    assert lacoste.notes["الـ CTA"] == "تصفح ساعات لاكوست"


def test_a_keyword_cell_that_starts_with_a_dash_is_no_keyword(tmp_path):
    rows, report = read(tmp_path, {"Dec": PLAN})
    assert not any(r.main_keyword.startswith("—") for r in rows)
    assert any(line.startswith("Dec#5") for line in report)


def test_rows_in_another_language_are_skipped_and_reported(tmp_path):
    rows, report = read(tmp_path, {"Dec": PLAN}, language="ar")
    assert "calvin klein swiss made watch" not in by_keyword(rows)
    assert {"اسعار ساعات لاكوست", "ضبط ساعة naviforce", "سعر ساعة armani exchange"} <= set(by_keyword(rows))
    assert any(line.startswith("Dec#3") and "English" in line for line in report)


def test_english_niche_keeps_the_english_rows_only(tmp_path):
    rows, _ = read(tmp_path, {"Dec": PLAN}, language="en")
    assert set(by_keyword(rows)) == {"calvin klein swiss made watch", "سعر ساعة armani exchange"}


def test_without_a_language_every_row_is_kept(tmp_path):
    rows, _ = read(tmp_path, {"Dec": PLAN})
    assert len(rows) == 4


def test_a_sheet_with_a_main_keyword_column_reads_exactly_as_before(tmp_path):
    tabs = {"T": [["Topic", "KW", "H1", "Language"],
                  ["best phones (2024)", "a (2025) | b", "My Title", "English"],
                  ["- dash first kw", "c", None, None]]}
    rows, report = read(tmp_path, tabs, language="ar")
    first, second = rows
    assert (first.main_keyword, first.secondary, first.title) == ("best phones (2024)", ("a (2025)", "b"), "")
    assert first.notes == {"H1": "My Title", "Language": "English"}
    assert second.main_keyword == "- dash first kw" and report == []


def test_import_keeps_the_title_and_leaves_other_language_rows_out(tmp_path):
    niche = make_niche(tmp_path / "niche", domain=DOMAIN, language_code="ar")
    source = write_workbook(tmp_path / "plan.xlsx", {"Dec": PLAN})
    summary = importer.run(niche, source, now="2026-12-13T10:00:00+00:00")
    pages = {p["main_keyword"]: p for p in read_json(niche.paths.import_json)["pages"]}
    assert summary["pages"] == 3 and "calvin klein swiss made watch" not in pages
    assert pages["اسعار ساعات لاكوست"]["title"] == "اسعار ساعات لاكوست في مصر 2026"
    assert any("English" in line for line in summary["notes"])
