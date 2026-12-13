"""The SEO Acuity CTA map: two CTA boxes and two videos, one of each mid-article and one at the end of the
hard CTA block, switched on by `cta_box` and `videos` in niche.md."""
import pytest
from support import make_niche

from contentlib import mdparse, standards_media
from contentlib import writing_standards as ws
from contentlib.errors import UserFixableError
from contentlib.niche import load_niche

V1 = "https://www.youtube.com/watch?v=yl8Fuv4Va2o"
V2 = "https://www.youtube.com/watch?v=ntcmLML1e8k"
V3 = "https://www.youtube.com/watch?v=voqr_CtOV8o"
LIBRARY = (f"# Videos\n\n## Learning Made Fun at the Academy!\n{V1}\n\n"
           f"## From Struggling to Read to Reading Independently!\n{V2}\n")
BOX_HTML = '<div style="border: 2px solid #C2410C;"><a href="https://example.com/free-trial/">Book</a></div>\n'
BRIEF = {"main_keyword": "teach quran to toddlers", "format_id": "how_to", "article_type": ws.HOW_TO}


def video(url: str, label: str = "Learning Made Fun at the Academy!") -> str:
    return f"**{label}**\n\nSee how a playful class keeps a young child curious about the next lesson.\n\n{url}\n"


MID = video(V1) + f"\n{ws.CTA_BOX}\n"
TAIL = f"{ws.CTA_BOX}\n\n" + video(V2, "From Struggling to Read to Reading Independently!")


def build(body: dict[int, str] | None = None, tail: str = TAIL, sections: int = 6, intro: str = "",
          closing: str = "") -> mdparse.Draft:
    media = {3: MID} if body is None else body
    parts = [f"---\npage_id: p\ntitle: t\n---\n# Title\n\nIntro paragraph.\n\n{intro}"]
    for number in range(1, sections + 1):
        marker = "<!-- section: body -->\n" if number == 1 else ""
        parts.append(f"{marker}## Section {number}\nText of section {number}.\n\n{media.get(number, '')}")
    parts.append("<!-- section: hard_cta -->\n## Start Today\nSales text.\n\n[Book](https://example.com/free-trial/)"
                 f"\n\n[image: marketing visual]\n\n{tail}")
    parts.append(f"<!-- section: conclusion -->\n## Conclusion\nRecap.\n\n{closing}")
    parts.append("<!-- section: faq -->\n## Frequently Asked Questions About Toddlers\n### Why?\nBecause.\n")
    return mdparse.parse_draft("\n".join(parts))


@pytest.fixture()
def niche(tmp_path):
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources" / "videos.md").write_text(LIBRARY, encoding="utf-8")
    (tmp_path / "sources" / "cta-box.html").write_text(BOX_HTML, encoding="utf-8")
    return make_niche(tmp_path, writing_standards="seo-acuity", language_code="en",
                      cta_box="sources/cta-box.html", videos="sources/videos.md")


def run(niche, draft, brief=None, strict=False):
    return standards_media.check(niche, draft, brief or BRIEF, strict)


def problems(niche, draft, brief=None):
    return run(niche, draft, brief)["missing"]


# ------------------------------------------------------------------ niche.md settings

def test_the_settings_are_read_from_niche_md(niche):
    assert (niche.cta_box, niche.videos) == ("sources/cta-box.html", "sources/videos.md")


def test_a_niche_without_the_settings_has_them_empty(tmp_path):
    loaded = make_niche(tmp_path)
    assert (loaded.cta_box, loaded.videos) == ("", "")


@pytest.mark.parametrize("value", [["a"], "/etc/box.html", "../other/box.html", 3])
def test_a_setting_must_be_a_path_inside_the_niche_folder(tmp_path, value):
    with pytest.raises(UserFixableError, match="cta_box must be a file path inside the niche folder"):
        make_niche(tmp_path, cta_box=value)


def test_the_new_keys_are_known(niche):
    from contentlib.niche import unknown_key_warnings
    assert unknown_key_warnings(niche.root) == []


# ------------------------------------------------------------------ the map

def test_the_full_map_passes(niche):
    result = run(niche, build())
    assert result["status"] == "pass", result["missing"]


def test_a_niche_without_box_or_library_is_not_checked(tmp_path):
    plain = make_niche(tmp_path, writing_standards="seo-acuity", language_code="en")
    result = run(plain, build(body={}, tail=""))
    assert result["status"] == "pass"
    assert "cta_box" in result["details"][0]


@pytest.mark.parametrize("brief", [
    {**BRIEF, "format_id": "hub", "article_type": ws.INFORMATIONAL},
    {**BRIEF, "format_id": "service_page", "article_type": ws.COMMERCIAL},
])
def test_hubs_and_service_pages_are_left_out(niche, brief):
    assert run(niche, build(body={}, tail=""), brief)["status"] == "pass"


def test_a_strict_client_template_is_left_out(niche):
    assert run(niche, build(body={}, tail=""), strict=True)["status"] == "pass"


def test_one_box_and_one_video_fail(niche):
    found = problems(niche, build(tail=""))
    assert any("بوكس الـ CTA التاني" in p for p in found)
    assert any("الفيديو التاني" in p for p in found)


def test_a_missing_mid_article_box_and_video_fail(niche):
    found = problems(niche, build(body={}))
    assert any("بوكس الـ CTA الأول" in p for p in found)
    assert any("الفيديو الأول" in p for p in found)


def test_a_box_or_video_outside_the_body_and_the_hard_cta_fails(niche):
    found = problems(niche, build(intro=f"{ws.CTA_BOX}\n\n", closing=video(V3)))
    assert any("المقدمة" in p and "[CTA box]" in p for p in found)
    assert any("الخاتمة" in p and "فيديو" in p for p in found)


def test_two_boxes_in_the_body_fail(niche):
    found = problems(niche, build(body={3: MID, 5: f"{ws.CTA_BOX}\n"}))
    assert any("بوكس الـ CTA الأول" in p and "2" in p for p in found)


def test_the_same_video_twice_fails(niche):
    tail = f"{ws.CTA_BOX}\n\n" + video(V1)
    assert any("فيديوهين مختلفين" in p for p in problems(niche, build(tail=tail)))


def test_a_video_outside_the_library_fails(niche):
    tail = f"{ws.CTA_BOX}\n\n" + video(V3)
    assert any("voqr_CtOV8o" in p and "videos.md" in p for p in problems(niche, build(tail=tail)))


def test_a_missing_library_file_fails_with_its_path(niche):
    (niche.root / "sources" / "videos.md").unlink()
    assert any("sources/videos.md" in p and "مش موجود" in p for p in problems(niche, build()))


@pytest.mark.parametrize("line", [f"<{V2}>", f"[Watch]({V2})", f"Watch it here: {V2}"])
def test_a_video_link_stands_alone_on_its_line(niche, line):
    tail = f"{ws.CTA_BOX}\n\n**From Struggling to Read**\n\nA short description of the video.\n\n{line}\n"
    assert any("لوحده في سطر" in p for p in problems(niche, build(tail=tail)))


def test_a_youtu_be_link_alone_is_accepted(niche):
    tail = f"{ws.CTA_BOX}\n\n" + video("https://youtu.be/ntcmLML1e8k")
    assert run(niche, build(tail=tail))["status"] == "pass"


def test_box_one_far_from_the_middle_is_a_warning(niche):
    result = run(niche, build(body={6: MID}))
    assert result["status"] == "warn"
    assert any("H2 رقم 6 من 6" in p and "رقم 3" in p for p in result["missing"])


def test_box_one_next_to_the_middle_is_fine(niche):
    assert run(niche, build(body={4: MID}))["status"] == "pass"


def test_video_one_and_box_one_in_different_sections_is_a_warning(niche):
    result = run(niche, build(body={3: video(V1), 4: f"{ws.CTA_BOX}\n"}))
    assert result["status"] == "warn"
    assert any("مع بعض" in p for p in result["missing"])


def test_only_boxes_are_counted_when_the_niche_has_no_video_library(tmp_path):
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources" / "cta-box.html").write_text(BOX_HTML, encoding="utf-8")
    boxes_only = make_niche(tmp_path, writing_standards="seo-acuity", language_code="en",
                            cta_box="sources/cta-box.html")
    draft = build(body={3: f"{ws.CTA_BOX}\n"}, tail=f"{ws.CTA_BOX}\n")
    assert run(boxes_only, draft)["status"] == "pass"


def test_settings_survive_a_reload(niche):
    assert load_niche(niche.root).videos == "sources/videos.md"
