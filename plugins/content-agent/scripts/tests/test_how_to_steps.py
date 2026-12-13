"""The plugin's seo-acuity how-to template and a draft written to it pass every deterministic check together."""
import pytest
from support import make_niche

from contentlib import answer_first, checks, formats, mdparse, standards_checks
from contentlib import writing_standards as ws

KEYWORD = "how to teach quran to toddlers"
BUTTON = "[Book a Free First Class](https://example.com/free-trial/)"
HOW_TO = formats.PLUGIN_FORMATS / "seo-acuity" / "how-to.md"
STEPS = [
    ("Prepare What You Need Before You Teach Quran to Toddlers",
     "To teach Quran to toddlers you need a quiet corner, a short recitation you can play, and ten calm minutes "
     "a day. Gather them first so every session starts the same way and your child knows what comes next."),
    ("Start With Listening Before Repeating",
     "Toddlers learn sounds by hearing them many times before they try to say them. Play one short surah while "
     "your child plays nearby, and let the rhythm become familiar for a week before you ask for any repeating."),
    ("Pick Short Surahs to Start With",
     "Short surahs such as Al-Ikhlas and An-Nas have few verses and clear sounds. Choose one, stay with it until "
     "your child can echo the first verse, and only then add the next verse or a second short surah."),
    ("Build a Daily Quran Routine",
     "A routine works better than long sessions. Tie the practice to something that already happens every day, "
     "such as after breakfast, so the habit holds even on busy days and your child expects it."),
    ("Keep Each Session Short",
     "A toddler's attention lasts only a few minutes. Stop while your child is still enjoying it, and come back "
     "the next day, so the Quran stays linked with a happy moment instead of pressure or tired crying."),
    ("Praise Effort, Not Perfection",
     "Correcting every sound teaches a young child to fear mistakes. Praise the attempt, model the right sound "
     "once in a calm voice, and move on, because the pronunciation improves with listening over many weeks."),
]


def step_text(number: int, heading: str, body: str) -> str:
    marker = "<!-- section: steps -->\n" if number == 1 else ""
    return f"{marker}## {number}. {heading}\n{body}\n"


DRAFT = f"""---
page_id: toddlers
title: "How to Teach Quran to Toddlers"
meta_title: "How to Teach Quran to Toddlers Step by Step"
meta_description: "How to teach Quran to toddlers aged 2 to 4 with short daily sessions."
---
# How to Teach Quran to Toddlers Aged 2 to 4 Step by Step

Learning how to teach Quran to toddlers starts with listening, not reading: play short surahs every day, let
your child echo one phrase at a time, keep sessions to a few minutes, and praise every attempt so the habit
grows with joy and without pressure.

**What you'll learn in this article**
- The six steps of a calm daily practice
- Which short surahs to start with
- The mistakes that turn practice into a chore

{"".join(step_text(n, h, b) + chr(10) for n, (h, b) in enumerate(STEPS, start=1))}
<!-- section: common_mistakes -->
## Common Mistakes When Teaching Quran to Toddlers
The most common mistakes are sessions that run too long, correcting every sound and pushing reading too
early. Each one links the Quran with pressure for a young child, and each has a simple fix in the steps.

<!-- section: hard_cta -->
## Book Your Child's Free First Class Today
A patient teacher can guide your toddler's first steps with short, playful lessons that fit your family's
evenings and weekends.

{BUTTON}

[image: marketing visual]

<!-- section: conclusion -->
## Conclusion
The way to teach Quran to toddlers is a few joyful minutes of listening every day. Keep it short, keep it
warm, and let the habit grow before you ask for reading.

<!-- section: faq -->
## Frequently Asked Questions About Teaching Quran to Toddlers
### How Long Should a Toddler Practice Each Day?
A toddler should practice for about five to ten minutes a day, stopping while the child still enjoys it.

### Can I Teach Quran Without Speaking Arabic?
Yes, you can teach Quran to your toddler without speaking Arabic by playing recitations and echoing them.

### When Should My Child Start Noorani Qaida?
Your child can start Noorani Qaida once they recognize shapes and can sit for a few minutes, often around four.
"""


def brief() -> dict:
    return {"main_keyword": KEYWORD, "format_id": "how_to", "article_type": ws.HOW_TO, "sources_section": False,
            "featured_snippet_target": "list", "conversion": {"offer": "classes", "cta_button": BUTTON}}


@pytest.fixture()
def niche(tmp_path):
    return make_niche(tmp_path, writing_standards="seo-acuity", internal_links=False, language_code="en")


@pytest.fixture()
def draft():
    return mdparse.parse_draft(DRAFT)


def test_the_real_how_to_template_reads_the_numbered_steps(draft):
    spec = formats._parse(HOW_TO)
    result = checks.format_structure(draft, brief(), spec)
    assert result["status"] == "pass", result["missing"]


def test_the_steps_are_the_featured_snippet_list(draft):
    assert checks.featured_snippet(draft, brief())["status"] == "pass"


def test_every_standards_check_passes_on_a_numbered_steps_draft(niche, draft):
    results = {r["id"]: r for r in standards_checks.run(niche, draft, brief())}
    for check_id in ("standards_structure", "standards_style", "standards_headings"):
        assert results[check_id]["status"] == "pass", (check_id, results[check_id]["missing"])


def test_the_first_step_carries_the_main_keyword_and_the_intro_answers_first(draft):
    assert checks.main_keyword_placement(draft, brief())["status"] == "pass"
    assert answer_first.check(draft, brief())["status"] == "pass"
