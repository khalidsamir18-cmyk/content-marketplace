"""`export PAGE --docs`: the version of a reviewed page that goes into a Google Doc for the editor."""
import hashlib

import pytest
from test_export import BOX_DRAFT, BOX_HTML, DRAFT, box_niche, save, write_draft

from contentlib import export
from contentlib.cli.main import main
from contentlib.docsformat import docs_text
from contentlib.errors import UserFixableError
from contentlib.niche import load_niche

EXPORTED = """---
page_id: fadl
title: "فضل سورة الملك | الحماية"
meta_title: "فضل سورة الملك"
meta_description: "فوائد سورة الملك
بالدليل"
---
# فضل سورة الملك

مقدمة.
"""


@pytest.fixture
def niche(tmp_path):
    (tmp_path / "niche.md").write_text(
        "---\nname: q\ndomain: www.example.com\nlanguage_code: ar\nlocation_code: 2818\n---\n# n\n",
        encoding="utf-8")
    return load_niche(tmp_path)


def test_docs_text_puts_the_editor_fields_in_a_table_above_the_article():
    text = docs_text(EXPORTED, "فضل سورة الملك")
    table, article = text.split("\n\n---\n\n", 1)
    assert table.splitlines()[:2] == ["| Field | Value |", "| --- | --- |"]
    assert "| Main keyword | فضل سورة الملك |" in table
    assert "| H1 | فضل سورة الملك \\| الحماية |" in table
    assert "| Meta description | فوائد سورة الملك بالدليل |" in table
    assert "URL" not in table and "page_id" not in text
    assert article.startswith("# فضل سورة الملك")


def test_export_docs_writes_its_own_file_next_to_the_export(niche):
    save(niche, fadl="written")
    write_draft(niche)
    path, unresolved = export.export_docs(niche, "fadl")
    assert path == niche.paths.exports / "fadl.docs.md"
    text = path.read_text(encoding="utf-8")
    assert "| H1 | فضل سورة الملك |" in text and "<!-- section" not in text
    assert unresolved == ["tafsir", "hukm"]


def test_docs_show_each_cta_box_as_html_code_to_copy(tmp_path):
    niche = box_niche(tmp_path)
    save(niche, fadl="written")
    write_draft(niche, text=BOX_DRAFT)
    text = export.export_docs(niche, "fadl")[0].read_text(encoding="utf-8")
    assert text.count("```html\n" + BOX_HTML.strip() + "\n```") == 2
    assert "[CTA box]" not in text


def test_docs_need_a_page_whose_review_passed(niche):
    save(niche, fadl="briefed")
    write_draft(niche, text=DRAFT)
    with pytest.raises(UserFixableError, match="review"):
        export.export_docs(niche, "fadl")


def test_cli_docs_flag_prints_the_drive_file_reference(niche, capsys):
    save(niche, fadl="written")
    write_draft(niche)
    assert main(["--niche", str(niche.root), "export", "fadl", "--docs"]) == 0
    out = capsys.readouterr().out
    docs = niche.paths.exports / "fadl.docs.md"
    digest = hashlib.sha256(docs.read_bytes()).hexdigest()
    assert f"sha256:{digest}:{docs.resolve().as_posix()}" in out
    assert (niche.paths.exports / "fadl.md").exists()
