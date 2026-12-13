import pytest
from review_fixtures import filler
from support import make_niche

from contentlib import checkresult, mdparse, standards_headings

KEYWORD = "how to teach quran to toddlers"


def codes(text: str, language: str = "en") -> list[str]:
    return [code for code, _ in standards_headings.heading_issues(text, language)]


# ------------------------------------------------------------------ text rules, every language

@pytest.mark.parametrize("text", [
    "How to Teach Quran to Toddlers (Ages 2 to 4): A Gentle Step-by-Step Guide",
    "Conclusion: Make Ikhfa Fun and Simple", "الوضوء: أحكامه وشروطه", "Rules：Is a Phone a Mushaf?",
])
def test_a_colon_splits_a_heading(text):
    assert "colon" in codes(text, "ar" if "الوضوء" in text else "en")


@pytest.mark.parametrize("text", ["Quran 56:79 and How Scholars Read It", "What Surah 2:255 Teaches Us"])
def test_a_verse_reference_is_not_a_splitting_colon(text):
    assert "colon" not in codes(text)


@pytest.mark.parametrize("text", [
    "Weeks 1-2 Focus on Sounds", "Ikhfa Rules - Simple Examples", "Ikhfa – the Hidden Sound", "Ages 2–4",
    "الوضوء - أحكامه",
])
def test_a_dash_or_a_range_splits_a_heading(text):
    assert "dash" in codes(text, "ar" if "الوضوء" in text else "en")


@pytest.mark.parametrize("text", [
    "A Gentle Step-by-Step Guide", "See a Live 1-to-1 Class in Action", "A 5-Day Ikhfa Practice Plan",
    "Surah Al-Ikhlas in Transliteration", "Learn With a Self-Paced Plan",
])
def test_compound_words_keep_their_hyphen(text):
    assert "dash" not in codes(text)


@pytest.mark.parametrize("text", ["1- ابدأ بالاستماع", "2 - Start With Listening"])
def test_a_numbered_heading_uses_a_dot_not_a_dash(text):
    found = codes(text, "ar" if "ابدأ" in text else "en")
    assert "number_dash" in found and "dash" not in found


@pytest.mark.parametrize("text", [
    "Step 1 Start With Listening", "Step 2: Pick Short Surahs", "Lesson 3 Teach the Harakat",
    "الخطوة الأولى ابدأ بالاستماع", "الخطوة 2 اختر السور القصيرة", "الدرس الثالث الحركات",
])
def test_a_step_label_before_the_number_is_dropped(text):
    assert "step_label" in codes(text, "ar" if "ال" in text else "en")


@pytest.mark.parametrize("text", ["Weeks 1 and 2 Focus on Sounds", "1. Start With Listening",
                                  "الخطوات الأساسية لتعليم الطفل", "الخطوة الأهم في الحفظ"])
def test_other_numbers_and_words_are_not_step_labels(text):
    assert "step_label" not in codes(text, "ar" if "ال" in text else "en")


# ------------------------------------------------------------------ English only

@pytest.mark.parametrize("text", [
    "What Scholars Caution About Relying on Transliteration", "How the Quran Was Compiled and Copied",
    "Why Kids Struggle With Ikhfa",
])
def test_an_english_wh_heading_is_a_real_question(text):
    assert "question" in codes(text)


@pytest.mark.parametrize("text", [
    "Why Do Scholars Caution Against Relying on Transliteration?", "How to Teach Ikhfa for Kids in 5 Steps",
    "What to Expect at Ages 2, 3 and 4", "1. How to Hold the Mushaf", "Whatever Your Age, Start Today",
])
def test_questions_how_to_forms_and_other_words_pass(text):
    assert "question" not in codes(text)


@pytest.mark.parametrize("text", [
    "How to use it without the risk", "What is the Uthmani script?", "A lesson-by-lesson plan",
    "the Madinah Mushaf", "Learning Through play for Young Muslims",
])
def test_english_headings_are_in_title_case(text):
    assert "title_case" in codes(text)


@pytest.mark.parametrize("text", [
    "How to Use Transliteration Without the Risk", "Seven Arabic Letters With No English Match",
    "Is a Phone a Mushaf Under the Rules for Reading Quran on Phone?",
    "From Week 5 Fade Out the English Letters",
    "The Arabic Root Dal Ba Ra and What It Means", "Surah al-Ikhlas Explained", "Uthman ibn Affan and the Mushaf",
    "iOS Apps for Quran Practice", "1. Prepare What You Need Before You Teach Quran to Toddlers",
    "How Long Does Each Stage of Noorani Qaida With English Take?", "A Lesson-by-Lesson Plan (Ages 2 to 4)",
    "See a Live 1-to-1 Class in Action",
])
def test_title_case_allows_small_words_compounds_and_names(text):
    assert "title_case" not in codes(text)


def test_title_case_names_the_words_to_capitalize():
    detail = dict(standards_headings.heading_issues("How to use it without the risk", "en"))["title_case"]
    assert detail == "use, it, without, risk"
    assert dict(standards_headings.heading_issues("Khatm dua: what to say", "en"))["title_case"] == "dua, what, say"


def test_arabic_niches_skip_title_case():
    assert codes("ما هو التدبر وكيف نمارسه؟", "ar") == []


@pytest.mark.parametrize("text", ["كيف تحفظ سورة يس", "ما هو التدبر", "هل يجوز قراءة القرآن بدون وضوء",
                                  "لماذا نتعلم التجويد", "متى يبدأ الطفل الحفظ", "كم يستغرق حفظ جزء عم",
                                  "أين تقرأ سورة الكهف", "ماذا تفعل بعد الختم"])
def test_an_arabic_heading_that_starts_with_a_question_word_is_a_real_question(text):
    assert "question" in codes(text, "ar")


@pytest.mark.parametrize("text", ["كيف تحفظ سورة يس؟", "كيفية حفظ سورة يس", "طريقة حفظ سورة يس",
                                  "من الحفظ إلى الإتقان", "أي طفل يقدر يتعلم التجويد", "1. ابدأ بالاستماع",
                                  "ما هو التدبر?"])
def test_arabic_statements_and_real_questions_pass(text):
    assert "question" not in codes(text, "ar")


@pytest.mark.parametrize("language", ["en", "fr"])
def test_arabic_letters_in_a_non_arabic_heading_are_named(language):
    assert "arabic_letters" in codes("The Root د ب ر and What It Means", language)


def test_arabic_letters_are_fine_in_an_arabic_niche_and_the_salutation_is_not_a_letter():
    assert "arabic_letters" not in codes("جذر د ب ر ومعناه", "ar")
    assert "arabic_letters" not in codes("The Prophet ﷺ and the Quran")


def test_a_language_with_a_region_counts_as_its_language():
    assert standards_headings.language_of("en-US") == "en"
    assert standards_headings.language_of("AR") == "ar"


# ------------------------------------------------------------------ the review's own table

@pytest.mark.parametrize("text", [
    "How to Teach Quran to Toddlers: What You Need Before You Start", "Teaching Quran to a 3 Year Old: A Plan",
    "Letters with no English match: ع ح ق ص ض ط ظ", "Weeks 3-4: short words in Arabic letters",
    "Uthmani vs IndoPak: what is the difference?", "Noorani Qaida teaching FAQ",
    "Throat letters: ء and ه, ع and ح", "Reading Quran on Your Phone: Final Thoughts",
    "Tadabbur Meaning: The Arabic Root and the Verses Behind It", "Ikhfa vs Idgham: What Is the Difference?",
])
def test_every_written_heading_the_review_flagged_is_caught(text):
    assert codes(text)


@pytest.mark.parametrize("text", [
    "How to Teach Quran to Toddlers Aged 2 to 4 Step by Step",
    "Does Transliteration or Noorani Qaida Build Real Reading?",
    "Surah Al-Ikhlas in Transliteration Compared With the Arabic Script",
    "Weeks 1 and 2 Focus on Sounds Before Spelling",
    "What Is the Difference Between Uthmani and IndoPak Script?",
    "Mixing Up the Throat Letters Ayn and Hamzah or Haa and Ha",
    "Common English Noorani Qaida Mistakes and How to Fix Them",
    "Tadabbur Meaning From Its Arabic Root and Quranic Verses",
    "The Four Noon Sakinah Rules of Izhar, Idgham, Iqlab and Ikhfa",
    "Ikhfa for Kids With the 15 Letters and Easy Examples",
    "Frequently Asked Questions About Teaching Noorani Qaida in English",
    "2. Start With Listening Before Repeating",
])
def test_every_correction_the_review_wrote_passes(text):
    assert codes(text) == []


# ------------------------------------------------------------------ the whole draft

def step(number: int) -> str:
    return f"## {number}. Step Number {number} for Toddlers\n{filler(25, number)}\n"


EN_HOW_TO = f"""---
page_id: toddlers
title: "How to Teach Quran to Toddlers"
---
# How to Teach Quran to Toddlers Aged 2 to 4 Step by Step

{filler(40)}

{filler(30, 1)}

<!-- section: steps -->
## 1. Prepare What You Need Before You Teach Quran to Toddlers
{filler(25)}

{step(2)}
{step(3)}
{step(4)}
{step(5)}
<!-- section: common_mistakes -->
## Common Mistakes When Teaching Quran to Toddlers
{filler(30, 2)}

<!-- section: hard_cta -->
## Book Your Child's Free Class at Scholar Institute
{filler(25, 3)}

[CTA button placeholder]

[image: marketing visual]

<!-- section: conclusion -->
## Conclusion
{filler(20, 4)}

<!-- section: faq -->
## Frequently Asked Questions About Teaching Quran to Toddlers
### How Long Should a Toddler Practice Each Day?
{filler(20)}

### Can I Teach Quran Without Speaking Arabic?
{filler(20, 1)}

### When Should My Child Start Noorani Qaida?
{filler(20, 2)}
"""


@pytest.fixture()
def en_niche(tmp_path):
    return make_niche(tmp_path, writing_standards="seo-acuity", internal_links=False, language_code="en")


def run(niche, text: str = EN_HOW_TO, *, format_id: str = "how_to", strict: bool = False) -> dict:
    brief = {"main_keyword": KEYWORD, "format_id": format_id}
    return standards_headings.check(niche, mdparse.parse_draft(text), brief, strict=strict)


def swap(old: str, new: str, text: str = EN_HOW_TO) -> str:
    assert old in text
    return text.replace(old, new, 1)


def missing(result: dict) -> str:
    return " | ".join(result["missing"])


def test_a_compliant_english_how_to_passes(en_niche):
    result = run(en_niche)
    assert result["status"] == checkresult.PASS, result["missing"]
    assert result["id"] == "standards_headings"


def test_a_broken_heading_is_quoted_with_its_fix(en_niche):
    result = run(en_niche, swap("# How to Teach Quran to Toddlers Aged 2 to 4 Step by Step",
                                "# How to Teach Quran to Toddlers: A Gentle Guide"))
    assert result["status"] == checkresult.FAIL
    assert "«How to Teach Quran to Toddlers: A Gentle Guide»" in missing(result)


def test_a_heading_over_a_video_fails(en_niche):
    video = "\n### See a Live 1-to-1 Class in Action\n**Watch:** a short look at a class.\n\n" \
            "https://www.youtube.com/watch?v=ntcmLML1e8k\n"
    result = run(en_niche, swap(step(3), step(3) + video))
    assert "«See a Live 1-to-1 Class in Action»" in missing(result)


@pytest.mark.parametrize("box", ["[CTA button placeholder]", "[CTA box]"])
def test_a_heading_over_a_cta_box_fails(en_niche, box):
    result = run(en_niche, swap(step(3), step(3) + f"\n### Ready to Start Today\n{box}\n"))
    assert "«Ready to Start Today»" in missing(result)


def test_a_video_at_the_end_of_a_full_section_needs_no_heading_of_its_own(en_niche):
    video = "\n**Watch:** a short look at a class.\n\nhttps://youtu.be/ntcmLML1e8k\n"
    assert run(en_niche, swap(step(3), step(3) + video))["status"] == checkresult.PASS


def test_a_real_subsection_that_ends_with_the_cta_box_keeps_its_heading(en_niche):
    sub = (f"\n### Other Widely Used Translations and How to Compare Them\n{filler(20)}\n\n{filler(25, 1)}\n\n"
           "[CTA button placeholder]\n")
    assert run(en_niche, swap(step(3), step(3) + sub))["status"] == checkresult.PASS


def test_a_real_subsection_that_ends_with_a_labelled_video_keeps_its_heading(en_niche):
    sub = (f"\n### Practice With a Teacher\n{filler(30)}\n\n**Watch a Class:**\n\n{filler(30, 1)}\n\n"
           "https://www.youtube.com/watch?v=ntcmLML1e8k\n")
    assert run(en_niche, swap(step(3), step(3) + sub))["status"] == checkresult.PASS


@pytest.mark.parametrize("heading", ["Start Small and Keep It Joyful", "Conclusion and Next Steps"])
def test_the_conclusion_is_named_conclusion(en_niche, heading):
    result = run(en_niche, swap("## Conclusion\n", f"## {heading}\n"))
    assert "«Conclusion»" in missing(result)


@pytest.mark.parametrize("heading", ["Frequently Asked Questions", "Toddler Quran FAQ",
                                     "Frequently Asked Questions About Our Classes"])
def test_the_faq_heading_names_the_topic(en_niche, heading):
    result = run(en_niche, swap("## Frequently Asked Questions About Teaching Quran to Toddlers", f"## {heading}"))
    assert "Frequently Asked Questions About" in missing(result)


def test_arabic_closing_headings(tmp_path):
    niche = make_niche(tmp_path, writing_standards="seo-acuity", internal_links=False)
    text = swap("## Conclusion\n", "## خلاصة\n")
    text = swap("## Frequently Asked Questions About Teaching Quran to Toddlers", "## الأسئلة الشائعة", text)
    found = missing(run(niche, text))
    assert "«الخاتمة»" in found and "الأسئلة الشائعة حول" in found
    text = swap("## خلاصة\n", "## الخاتمة\n", text)
    text = swap("## الأسئلة الشائعة", "## الأسئلة الشائعة حول تعليم القرآن للأطفال toddlers", text)
    assert "الخاتمة" not in missing(run(niche, text)) and "الأسئلة الشائعة" not in missing(run(niche, text))


def test_too_few_body_h2s_fail(en_niche):
    text = swap(step(5), "").replace(step(4), "")
    assert "6" in missing(run(en_niche, text)) and run(en_niche, text)["status"] == checkresult.FAIL


def test_more_than_nine_body_h2s_fail_unless_they_are_steps(en_niche):
    many_steps = swap(step(5), "".join(step(n) for n in range(5, 11)))
    assert run(en_niche, many_steps)["status"] == checkresult.PASS
    extra = "".join(f"## Extra Topic Number {n}\n{filler(20, n)}\n\n" for n in range(1, 6))
    unnumbered = swap("<!-- section: common_mistakes -->", extra + "<!-- section: common_mistakes -->")
    unnumbered = unnumbered.replace("## 2. Step", "## Step").replace("## 3. Step", "## Third Step")
    assert "9" in missing(run(en_niche, unnumbered))


def test_a_hub_keeps_its_own_count(en_niche):
    text = swap(step(5), "").replace(step(4), "")
    assert run(en_niche, text, format_id="hub")["status"] == checkresult.PASS


def test_an_h2_crowded_with_h3s_only_warns(en_niche):
    subs = "".join(f"### Point Number {n}\n{filler(10, n)}\n\n" for n in range(1, 7))
    result = run(en_niche, swap(step(3), step(3) + f"{filler(10)}\n\n" + subs))
    assert result["status"] == checkresult.WARN
    assert "H3" in missing(result)


def test_a_strict_client_template_is_skipped(en_niche):
    text = swap("## Conclusion\n", "## Final Words: Done\n")
    assert run(en_niche, text, strict=True)["status"] == checkresult.PASS


# ------------------------------------------------------------------ the brief

def brief_codes(brief: dict, language: str = "en") -> str:
    return " | ".join(standards_headings.brief_problems(brief, language))


def test_brief_headings_follow_the_same_text_rules():
    brief = {"main_keyword": KEYWORD, "title": "How to Teach Quran to Toddlers: A Guide",
             "outline": [{"level": 2, "text": "Step 1: Prepare", "section": "steps"},
                         {"level": 2, "text": "1. Prepare What You Need", "section": "steps"}],
             "conversion": {"hard_cta_heading": "Book a Free Class - Today"}}
    found = brief_codes(brief)
    assert "title" in found and "outline item 1" in found and "conversion.hard_cta_heading" in found
    assert "outline item 2" not in found


def test_brief_closing_headings_are_named():
    brief = {"main_keyword": KEYWORD,
             "outline": [{"level": 2, "text": "Wrapping Up", "section": "conclusion"},
                         {"level": 2, "text": "Toddler FAQ", "section": "faq"}]}
    found = brief_codes(brief)
    assert "'Conclusion'" in found and "Frequently Asked Questions About" in found


def body_items(count: int, numbered: bool = False) -> list[dict]:
    return [{"level": 2, "text": f"{n}. Step Number {n}" if numbered else f"Topic Number {n}", "section": "steps"}
            for n in range(1, count + 1)]


def test_a_clean_brief_has_no_heading_problems():
    brief = {"main_keyword": KEYWORD, "title": "How to Teach Quran to Toddlers Step by Step",
             "outline": [*body_items(6, numbered=True),
                         {"level": 3, "text": "Tools You Need at Home", "section": "steps"},
                         {"level": 2, "text": "Conclusion", "section": "conclusion"},
                         {"level": 2, "text": "Frequently Asked Questions About Toddlers", "section": "faq"}],
             "conversion": {"hard_cta_heading": "Book Your Free Class at Scholar Institute"}}
    assert standards_headings.brief_problems(brief, "en") == []


def test_a_brief_outline_needs_six_to_nine_body_h2s():
    closing = [{"level": 2, "text": "Conclusion", "section": "conclusion"}]
    assert "6 to 9" in brief_codes({"main_keyword": KEYWORD, "outline": [*body_items(5), *closing]})
    assert "6 to 9" in brief_codes({"main_keyword": KEYWORD, "outline": [*body_items(10), *closing]})
    assert "6 to 9" not in brief_codes({"main_keyword": KEYWORD, "outline": [*body_items(12, True), *closing]})
    hub = {"main_keyword": KEYWORD, "format_id": "hub", "outline": [*body_items(3), *closing]}
    assert "6 to 9" not in brief_codes(hub)


# ------------------------------------------------------------------ fixes from the branch review

def test_faq_questions_tagged_faq_in_the_outline_are_not_named_like_the_faq_heading():
    brief = {"main_keyword": KEYWORD,
             "outline": [*body_items(6, numbered=True),
                         {"level": 2, "text": "Frequently Asked Questions About Toddlers", "section": "faq"},
                         {"level": 3, "text": "Can a 3 Year Old Learn Quran?", "section": "faq"},
                         {"level": 2, "text": "Conclusion", "section": "conclusion"}]}
    assert standards_headings.brief_problems(brief, "en") == []


@pytest.mark.parametrize("text", ["How-To Checklist for New Parents", "Surah al Fatiha for Beginners",
                                  "Sahih al-Bukhari wa Muslim Compared"])
def test_hyphenated_how_to_and_spaced_name_particles_pass(text):
    assert codes(text) == []


def test_the_question_message_says_a_statement_must_not_start_with_the_question_word():
    assert "plain statement that does not start" in standards_headings.MESSAGES_EN["question"]


def test_the_faq_topic_ignores_apostrophes(en_niche):
    brief = {"main_keyword": "quran for kids"}
    assert standards_headings.faq_heading_ok("Frequently Asked Questions About the Qur'an", brief, "en")


# ------------------------------------------------------------------ the CTA box and the video between steps

def test_h2_steps_may_be_separated_by_the_cta_box_and_a_video(en_niche):
    media = (f"\n{filler(10, 5)}\n\n[CTA button placeholder]\n\n**See a Class:**\n\n{filler(20, 2)}\n\n"
             "https://www.youtube.com/watch?v=ntcmLML1e8k\n")
    assert run(en_niche, swap(step(3), step(3) + media))["status"] == checkresult.PASS


H3_STEPS = f"""## How to Reflect Each Day
{filler(20)}

### 1. Read a Short Passage
{filler(20, 1)}

### 2. Ask Three Questions
{filler(20, 2)}

### 3. Write One Action
{filler(20, 3)}
"""


@pytest.mark.parametrize("media", ["[CTA button placeholder]", "[CTA box]",
                                   "**See a Class:**\n\nA short look.\n\nhttps://youtu.be/ntcmLML1e8k"])
def test_nothing_comes_between_two_h3_steps(en_niche, media):
    between = H3_STEPS.replace("### 2. Ask", f"{media}\n\n### 2. Ask")
    found = missing(run(en_niche, swap(step(5), step(5) + between)))
    assert "«1. Read a Short Passage»" in found and "H3" in found


def test_the_cta_box_after_the_last_h3_step_is_fine(en_niche):
    after = H3_STEPS + "\n[CTA button placeholder]\n"
    assert run(en_niche, swap(step(5), step(5) + after))["status"] == checkresult.PASS
