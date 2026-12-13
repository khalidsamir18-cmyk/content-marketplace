"""Reference links of the fact check: every cited verse or hadith links to its exact page."""
import copy

import pytest
from fc_support import write_niche

from contentlib.errors import UserFixableError
from contentlib.factcheck import run_factcheck
from contentlib.factcheck_config import parse_fact_check

SURAHS = "name,key\n1,1\n2,2\n111,111\n112,112\nAl-Ikhlas,112\n"
COLLECTIONS = ("name,key\nSahih al-Bukhari,bukhari\nbukhari,bukhari\nSahih Muslim,muslim\nmuslim,muslim\n"
               "Sunan an-Nasa'i,nasai\nnasai,nasai\n")
QURAN_LINK = {
    "id": "quran-link",
    "citation_pattern": r"\((?:Quran|Qur.an)\s+(?P<name>\d{1,3}):(?P<ref>[0-9\-–]+)",
    "names_file": "sources/surahs.csv",
    "link_patterns": [r"quran\.com/(?P<name>\d{1,3})/(?P<ref>[0-9\-]+)",
                      r"tanzil\.net/#(?P<name>\d{1,3}):(?P<ref>[0-9\-]+)"],
    "link_example": "https://quran.com/{key}/{ref}",
}
HADITH_LINK = {
    "id": "hadith-link",
    "citation_pattern": r"(?P<name>Sahih al-Bukhari|Sahih Muslim|Sunan an-Nasa.i)\s+(?P<ref>\d+)",
    "names_file": "sources/collections.csv",
    "link_patterns": [r"sunnah\.com/(?P<name>[a-z0-9]+):(?P<ref>\d+)"],
    "link_example": "https://sunnah.com/{key}:{ref}",
}
FILES = {"sources/surahs.csv": SURAHS, "sources/collections.csv": COLLECTIONS}


def niche_with(tmp_path, *specs):
    return write_niche(tmp_path, {"reference_links": [copy.deepcopy(s) for s in specs]}, dict(FILES))


@pytest.fixture
def niche(tmp_path):
    return niche_with(tmp_path, QURAN_LINK, HADITH_LINK)


def missing(issues):
    return [(i["kind"], i["suggestion"]) for i in issues]


def test_cited_verse_with_its_link_passes(niche):
    draft = '"He will [enter to] burn" [(Quran 111:3, Sahih International)](https://quran.com/111/3).'
    assert run_factcheck(niche, draft) == []


def test_cited_verse_without_a_link_gives_the_exact_url(niche):
    [issue] = run_factcheck(niche, '"He will [enter to] burn" (Quran 111:3, Sahih International).')
    assert (issue["kind"], issue["suggestion"]) == ("missing_link", "https://quran.com/111/3")
    assert issue["id"] == "quran-link"
    assert issue["severity"] == "error"
    assert issue["quote"].startswith("(Quran 111:3")


def test_a_link_to_another_verse_does_not_count(niche):
    draft = "Text (Quran 111:3) and [here](https://quran.com/111/4)."
    assert missing(run_factcheck(niche, draft)) == [("missing_link", "https://quran.com/111/3")]


def test_one_link_covers_every_mention_of_the_verse(niche):
    draft = "﴿...﴾ (Quran 112:1)\n\nSay, He is Allah [(Quran 112:1)](https://quran.com/112/1).\n\nAgain (Quran 112:1)."
    assert run_factcheck(niche, draft) == []


def test_an_unlinked_verse_is_reported_once(niche):
    assert len(run_factcheck(niche, "One (Quran 112:1).\n\nTwo (Quran 112:1).")) == 1


def test_a_range_links_to_the_range_or_to_a_verse_inside_it(niche):
    assert run_factcheck(niche, "Text (Quran 2:255-257) [link](https://quran.com/2/255-257)") == []
    assert run_factcheck(niche, "Text (Quran 2:255–257) [link](https://quran.com/2/256)") == []
    [issue] = run_factcheck(niche, "Text (Quran 2:255-257)")
    assert issue["suggestion"] == "https://quran.com/2/255-257"


def test_tanzil_is_accepted_as_well(niche):
    assert run_factcheck(niche, "Text (Quran 1:2) [Tanzil](https://tanzil.net/#1:2)") == []


def test_hadith_links_by_collection_and_number(niche):
    linked = "Narrated in Sahih al-Bukhari 5027 ([sunnah.com](https://sunnah.com/bukhari:5027))."
    assert run_factcheck(niche, linked) == []
    assert run_factcheck(niche, "Sahih Muslim 2699 https://sunnah.com/muslim:2699a") == []
    [issue] = run_factcheck(niche, "Sunan an-Nasa'i 4853 says so.")
    assert issue["suggestion"] == "https://sunnah.com/nasai:4853"


def test_a_hadith_link_with_another_number_or_collection_does_not_count(niche):
    assert len(run_factcheck(niche, "Sahih al-Bukhari 5027 https://sunnah.com/bukhari:5028")) == 1
    assert len(run_factcheck(niche, "Sahih al-Bukhari 5027 https://sunnah.com/muslim:5027")) == 1


def test_a_citation_whose_name_is_not_in_the_names_file_is_left_to_the_other_checks(niche):
    assert run_factcheck(niche, "Text (Quran 999:1).") == []


def test_citations_inside_code_blocks_and_front_matter_are_ignored(niche):
    draft = "---\nmeta_description: \"(Quran 1:2)\"\n---\n# T\n\n```\n(Quran 112:1)\n```\n"
    assert run_factcheck(niche, draft) == []


def test_severity_warning_is_kept(tmp_path):
    niche = niche_with(tmp_path, {**QURAN_LINK, "severity": "warning"})
    [issue] = run_factcheck(niche, "Text (Quran 1:2).")
    assert issue["severity"] == "warning"


def test_without_link_example_the_suggestion_is_empty(tmp_path):
    spec = {k: v for k, v in QURAN_LINK.items() if k != "link_example"}
    [issue] = run_factcheck(niche_with(tmp_path, spec), "Text (Quran 1:2).")
    assert issue["suggestion"] == ""


def test_reference_links_alone_make_the_config_non_empty():
    assert not parse_fact_check({"reference_links": [QURAN_LINK]}).is_empty


@pytest.mark.parametrize(("change", "match"), [
    ({"id": ""}, r"reference_links\[0\]\.id is required"),
    ({"citation_pattern": r"\(Quran (?P<name>\d+)"}, r"citation_pattern needs a named group \(\?P<ref>"),
    ({"names_file": None}, r"reference_links\[0\]\.names_file is required"),
    ({"link_patterns": []}, r"link_patterns must be a non-empty list"),
    ({"link_patterns": [r"quran\.com/(?P<name>\d+)"]}, r"link_patterns\[0\] needs a named group \(\?P<ref>"),
    ({"link_example": "https://quran.com/{surah}"}, r"link_example may use only \{key\} and \{ref\}"),
    ({"severity": "fatal"}, r"severity must be one of error, warning"),
])
def test_invalid_entries_say_what_to_fix(change, match):
    spec = {k: v for k, v in {**QURAN_LINK, **change}.items() if v is not None}
    with pytest.raises(UserFixableError, match=match):
        parse_fact_check({"reference_links": [spec]})


def test_reference_link_ids_are_unique():
    with pytest.raises(UserFixableError, match="duplicate id 'quran-link'"):
        parse_fact_check({"reference_links": [QURAN_LINK, QURAN_LINK]})


def test_reference_links_must_be_a_list():
    with pytest.raises(UserFixableError, match=r"fact_check\.reference_links must be a list"):
        parse_fact_check({"reference_links": QURAN_LINK})


def test_missing_names_file_is_reported(tmp_path):
    niche = write_niche(tmp_path, {"reference_links": [QURAN_LINK]}, {})
    with pytest.raises(UserFixableError, match=r"reference_links\[0\]\.names_file"):
        run_factcheck(niche, "Text (Quran 1:2).")
