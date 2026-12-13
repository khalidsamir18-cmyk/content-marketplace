"""A realistic how-to with the full CTA map (two boxes, two videos) and linked verse and hadith citations
passes the format template, every standards check and the fact check together."""
import pytest
from fc_support import write_niche
from test_how_to_steps import DRAFT, HOW_TO, brief

from contentlib import checks, formats, mdparse, standards_checks
from contentlib import writing_standards as ws
from contentlib.factcheck import run_factcheck
from contentlib.niche import load_niche

V1 = "https://www.youtube.com/watch?v=yl8Fuv4Va2o"
V2 = "https://www.youtube.com/watch?v=ntcmLML1e8k"
LIBRARY = f"# Videos\n\n## Learning Made Fun at the Academy!\n{V1}\n\n## From Struggling to Read!\n{V2}\n"
MID = (f"\n**Learning Made Fun at the Academy!**\n\nSee how a short, playful class keeps a young child "
       f"curious, the same calm mood these steps build at home.\n\n{V1}\n\n{ws.CTA_BOX}\n")
SALES = ("A patient teacher can guide your toddler's first steps with short, playful lessons that fit your "
         "family's evenings and weekends.\n\nEvery child gets a plan built around how they learn, and the first "
         "class shows you how gently a teacher corrects and how much a few minutes a day can do. Book it now "
         "and see the difference a calm routine makes for your child and for your whole family.")
TAIL = (f"\n{ws.CTA_BOX}\n\n**From Struggling to Read to Reading Independently!**\n\nHear how one learner moved "
        f"from struggling with every letter to reading alone, the path a gentle start opens for a child.\n\n{V2}\n")
VERSE = ("\n\nAllah describes the Quran as made easy to remember: \"And We have certainly made the Quran easy "
         "for remembrance\" [(Quran 54:17, Sahih International)](https://quran.com/54/17). The best of you are "
         "those who learn the Quran and teach it (Sahih al-Bukhari 5027, "
         "[sunnah.com](https://sunnah.com/bukhari:5027)).\n")
REFERENCE_LINKS = [
    {"id": "quran-link", "citation_pattern": r"\((?:Quran|Qur.an)\s+(?P<name>\d{1,3}):(?P<ref>[0-9\-–]+)",
     "names_file": "sources/surahs.csv", "link_patterns": [r"quran\.com/(?P<name>\d{1,3})/(?P<ref>[0-9\-]+)"],
     "link_example": "https://quran.com/{key}/{ref}"},
    {"id": "hadith-link", "citation_pattern": r"(?P<name>Sahih al-Bukhari|Sahih Muslim)\s+(?P<ref>\d+)",
     "names_file": "sources/collections.csv", "link_patterns": [r"sunnah\.com/(?P<name>[a-z]+):(?P<ref>\d+)"],
     "link_example": "https://sunnah.com/{key}:{ref}"},
]


def mapped_draft() -> str:
    old_sales = ("A patient teacher can guide your toddler's first steps with short, playful lessons that fit "
                 "your family's\nevenings and weekends.")
    text = DRAFT.replace(old_sales, SALES).replace("[image: marketing visual]\n", f"[image: marketing visual]\n{TAIL}")
    text = text.replace("## 5. Keep Each Session Short", f"{MID}\n## 5. Keep Each Session Short".lstrip("\n"))
    return text.replace("before you ask for any repeating.", "before you ask for any repeating." + VERSE)


@pytest.fixture()
def niche(tmp_path):
    files = {"sources/videos.md": LIBRARY, "sources/cta-box.html": "<div>Book</div>\n",
             "sources/surahs.csv": "name,key\n54,54\n", "sources/collections.csv": "name,key\nbukhari,bukhari\n"
             "Sahih al-Bukhari,bukhari\n"}
    write_niche(tmp_path, {"reference_links": REFERENCE_LINKS}, files)
    text = (tmp_path / "niche.md").read_text(encoding="utf-8")
    extra = ("writing_standards: seo-acuity\nlanguage_code: en\n"
             "cta_box: sources/cta-box.html\nvideos: sources/videos.md\n")
    (tmp_path / "niche.md").write_text(text.replace("language_code: ar\n", extra), encoding="utf-8")
    return load_niche(tmp_path)


def test_the_mapped_draft_keeps_the_numbers_it_needs():
    text = mapped_draft()
    assert text.count(ws.CTA_BOX) == 2 and V1 in text and V2 in text and "quran.com/54/17" in text


def test_the_hard_cta_cap_counts_the_sales_text_only():
    result = checks.format_structure(mdparse.parse_draft(mapped_draft()), brief(), formats._parse(HOW_TO))
    assert result["status"] == "pass", result["missing"]


def test_every_standards_check_passes_with_the_full_map(niche):
    results = {r["id"]: r for r in standards_checks.run(niche, mdparse.parse_draft(mapped_draft()), brief())}
    for check_id in ("standards_structure", "standards_style", "standards_headings", "standards_media"):
        assert results[check_id]["status"] == "pass", (check_id, results[check_id]["missing"])


def test_the_fact_check_finds_every_citation_linked(niche):
    assert run_factcheck(niche, mapped_draft()) == []


def test_an_unlinked_verse_fails_the_fact_check(niche):
    text = mapped_draft().replace("[(Quran 54:17, Sahih International)](https://quran.com/54/17)",
                                  "(Quran 54:17, Sahih International)")
    [issue] = run_factcheck(niche, text)
    assert issue["suggestion"] == "https://quran.com/54/17"
