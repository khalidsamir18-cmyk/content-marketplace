"""Heading rules from the team's review of real articles (2026-12-12), for every `seo-acuity` niche.

Text rules hold for every heading, and `brief check` applies them to the brief's title, outline and hard
CTA heading too: no colon, no dash that splits the heading, no Step/Lesson label, a number written `1.`.
English adds Title Case and real questions; a niche whose language is not Arabic names Arabic letters.
Draft rules: no heading over a video or a CTA box, the conclusion and FAQ headings by name, 6 to 9 body
H2s, and a warning for an H2 crowded with H3s. Messages are Arabic for the review and English for the
brief, like the rest of the checks they sit next to.
"""
from __future__ import annotations

import re

from contentlib import mdparse, textutils
from contentlib import writing_standards as ws
from contentlib.checkresult import PASS, make_result, rules_result
from contentlib.mdparse import Block, Draft, Section
from contentlib.niche import Niche

CHECK_ID = "standards_headings"
ENGLISH, ARABIC = "en", "ar"
BODY_H2_MIN, BODY_H2_MAX = 6, 9
CROWDED_H3 = 5  # more H3s than this under one H2 means a major point was demoted
MIN_STEP_RUN = 3  # numbered H2s that make an article a steps article
VIDEO_PART_MAX_BLOCKS = 2  # a video's own bold label and its description
VIDEO_PART_MAX_WORDS = 50  # the label and a 25-45 word description; a real subsection is longer
UNCOUNTED_FORMATS = ("hub",)  # a hub is a navigation page with its own minimum
CONCLUSION_NAMES = {ENGLISH: "Conclusion", ARABIC: "الخاتمة"}
FAQ_PREFIXES = {ENGLISH: ("Frequently Asked Questions About",), ARABIC: ("الأسئلة الشائعة حول", "الأسئلة الشائعة عن")}
SMALL_WORDS = frozenset({
    "a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet", "as", "at", "by", "in", "of", "off", "on",
    "onto", "per", "to", "up", "via", "vs", "with", "from", "into", "over", "than", "upon", "ibn", "bin", "bint",
    "al", "wa",  # transliterated names: Surah al Fatiha, Sahih al-Bukhari wa Muslim
})
NAME_PARTICLES = frozenset({"al", "an", "ad", "ar", "as", "at", "ash", "adh", "ath", "az"})  # al-Ikhlas

_REFERENCE_COLON = re.compile(r"\d\s*:\s*\d")  # Quran 56:79 is a reference, not a split
_COLON = re.compile(r"[:：]")
_NUMBER_DASH = re.compile(r"^\s*\d+\s*[-–—]\s+\S")
_SPLIT_DASH = re.compile(r"\s[-–—]\s|[–—]|\d\s*-\s*\d")
_ARABIC_ORDINAL = r"ال(?:أول|ثاني|ثالث|رابع|خامس|سادس|سابع|ثامن|تاسع|عاشر)[ةى]?"
_STEP_LABEL = re.compile(rf"^\s*(?:(?:step|lesson)\s+\d+\b|(?:الخطوة|الدرس)\s+(?:\d+|{_ARABIC_ORDINAL})(?!\w))", re.I)
_QUESTION_START = re.compile(r"^(?:how|what|why|when|where|which|who)\b(?!\s+to\b|-to\b)", re.I)
# Arabic question words a heading may start with (normalized); "من" (from) and "أي" (any) are left out on purpose.
ARABIC_QUESTION_WORDS = frozenset({"كيف", "ما", "ماذا", "لماذا", "متي", "اين", "هل", "كم"})
QUESTION_MARKS = ("?", "؟")
_ARABIC_LETTER = re.compile(r"[؀-ۿݐ-ݿࢠ-ࣿ]")
_NUMBER_PREFIX = re.compile(r"^\s*\d+[.)]\s+")
_WORD_EDGE = "\"'“”‘’()[]{},.;:!?…"
_VIDEO = re.compile(r"(?:youtube\.com/watch|youtu\.be/|vimeo\.com/)", re.I)
_URL = re.compile(r"<?https?://\S+>?")
_APOSTROPHES = re.compile(r"['’ʼ]")
_LINK_ONLY = re.compile(r"^<?https?://\S+>?$")
_MARKER_ONLY = re.compile(r"^\[[^\]\n]+\]$")  # [CTA button placeholder], [image: …]

MESSAGES_AR = {
    "colon": "شيل النقطتين (:) واكتب العنوان جملة واحدة طبيعية",
    "number_dash": "رقّم العنوان «1.» مش «1-»",
    "dash": "شيل الشرطة اللي بتقسم العنوان، والمدى زي «1-2» اكتبه بالكلام («1 and 2» أو «من 1 إلى 2»)",
    "step_label": "شيل «Step» أو «Lesson» أو «الخطوة» قبل الرقم واكتب العنوان «1. …»",
    "question": "العنوان بيبدأ بكلمة سؤال (How أو What أو كيف أو ما …): خلّيه سؤال بعلامة استفهام، أو جملة عادية "
                "مابتبدأش بالكلمة دي (زي «كيفية …» أو «طريقة …»)",
    "title_case": "اكتب العنوان Title Case، الكلمات دي تبدأ بحرف كبير: {detail}",
    "arabic_letters": "اكتب أسماء الحروف العربي بالحروف اللاتيني (مثل Dal Ba Ra) بدل الحروف نفسها",
}
MESSAGES_EN = {
    "colon": "drop the colon and write the heading as one natural sentence",
    "number_dash": "number the heading '1.', not '1-'",
    "dash": "drop the dash that splits the heading; write a range in words ('1 and 2')",
    "step_label": "drop 'Step', 'Lesson' or 'الخطوة' before the number and write '1. …'",
    "question": "a heading that starts with a question word (How, What, كيف, ما …) is a real question with '?', "
                "or a plain statement that does not start with that word",
    "title_case": "write it in Title Case; capitalize: {detail}",
    "arabic_letters": "write the Arabic letters by their names (Dal Ba Ra), not the letters",
}


def language_of(language_code: str) -> str:
    """'en' for 'en-US' or 'EN': the rules depend on the language, not the region."""
    return str(language_code or "").split("-")[0].strip().lower()


# ------------------------------------------------------------------ text rules

def _needs_capital(part: str, first: bool, particle: bool) -> bool:
    if not part or not part[0].isascii() or not part[0].isalpha() or part[0].isupper():
        return False
    if any(char.isupper() for char in part[1:]):  # iOS, eBook
        return False
    lower = part.lower()
    if particle and lower in NAME_PARTICLES:
        return False
    return first or lower not in SMALL_WORDS


def title_case_misses(text: str) -> list[str]:
    """The words of an English heading that should start with a capital letter."""
    misses = []
    for position, raw in enumerate(_NUMBER_PREFIX.sub("", text).split()):
        word = raw.strip(_WORD_EDGE)
        parts = word.split("-")
        if any(_needs_capital(part, position == 0 and index == 0, index == 0 and len(parts) > 1)
               for index, part in enumerate(parts)):
            misses.append(word)
    return misses


def _punctuation_issues(text: str) -> list[tuple[str, str]]:
    issues = []
    if _COLON.search(_REFERENCE_COLON.sub(" ", text)):
        issues.append(("colon", ""))
    if _NUMBER_DASH.match(text):
        issues.append(("number_dash", ""))
    elif _SPLIT_DASH.search(text):
        issues.append(("dash", ""))
    if _STEP_LABEL.match(text):
        issues.append(("step_label", ""))
    return issues


def _starts_with_question_word(bare: str, language: str) -> bool:
    if language == ENGLISH:
        return bool(_QUESTION_START.match(bare))
    if language == ARABIC:
        words = textutils.normalize_text(bare).split()
        return bool(words) and words[0] in ARABIC_QUESTION_WORDS
    return False


def _question_issues(text: str, language: str) -> list[tuple[str, str]]:
    """A heading that opens with a question word is a real question ('?' or '؟'), or a statement worded otherwise."""
    bare = _NUMBER_PREFIX.sub("", text).strip()
    if _starts_with_question_word(bare, language) and not bare.endswith(QUESTION_MARKS):
        return [("question", "")]
    return []


def heading_issues(text: str, language: str) -> list[tuple[str, str]]:
    """(rule, detail) for every text rule the heading breaks."""
    issues = _punctuation_issues(text) + _question_issues(text, language)
    if language == ENGLISH:
        misses = title_case_misses(_NUMBER_PREFIX.sub("", text).strip())
        issues += [("title_case", ", ".join(misses))] if misses else []
    if language != ARABIC and _ARABIC_LETTER.search(text):
        issues.append(("arabic_letters", ""))
    return issues


def _message(table: dict[str, str], code: str, detail: str) -> str:
    return table[code].format(detail=detail)


# ------------------------------------------------------------------ draft rules

def _heading_texts(draft: Draft, language: str) -> list[str]:
    return [f"«{heading.text}»: {_message(MESSAGES_AR, code, detail)}"
            for heading in draft.headings for code, detail in heading_issues(heading.text, language)]


Part = tuple[int, str, list[Block]]  # (heading level, heading, the blocks under it up to the next heading)


def _parts(section: Section) -> list[Part]:
    """The H2 and each heading inside it, with the blocks under it up to the next heading."""
    parts: list[Part] = [(2, section.heading.text, [])]
    for block in mdparse.parse_blocks(section.body):
        if block.kind == "heading":
            parts.append((block.level, block.text, []))
        else:
            parts[-1][2].append(block)
    return parts


def _has_media(blocks: list[Block]) -> bool:
    return any(_VIDEO.search(block.text) or ws.CTA_PLACEHOLDER in block.text for block in blocks)


def _media_only(blocks: list[Block]) -> bool:
    """The heading holds nothing but a CTA box, or a video with at most its label and description."""
    texts = [block.text.strip() for block in blocks if block.text.strip()]
    rest = [text for text in texts if not _LINK_ONLY.match(text) and not _MARKER_ONLY.match(text)]
    words = sum(mdparse.count_words(_URL.sub(" ", text)) for text in rest)
    if ws.CTA_PLACEHOLDER in texts and not rest:
        return True
    video = any(_VIDEO.search(text) for text in texts)
    return video and len(rest) <= VIDEO_PART_MAX_BLOCKS and words <= VIDEO_PART_MAX_WORDS


def _real_h2(section: Section) -> bool:
    """A format section, a step or an H2 with H3s is a real section even when it ends with a video."""
    return bool(section.marker or section.subheadings or mdparse.step_number(section.heading.text) is not None)


def _media_headings(draft: Draft) -> list[str]:
    found = []
    for section in draft.sections:
        if section.marker == ws.HARD_CTA_SECTION:
            continue
        parts = _parts(section)
        candidates = parts[1:] if _real_h2(section) else parts
        found += [f"«{heading}»: الفيديو وبوكس الـ CTA بيتحطوا من غير عنوان، شيل العنوان ده"
                  for _, heading, blocks in candidates if _media_only(blocks)]
    return found


def _next_h3_step(current: Part, following: Part) -> bool:
    number = mdparse.step_number(current[1])
    return current[0] == following[0] == 3 and number is not None and mdparse.step_number(following[1]) == number + 1


def _media_between_h3_steps(draft: Draft) -> list[str]:
    """Steps written as H3s stay together: the CTA box and the video go after the last one. Between step H2s
    they sit where they sit in every article."""
    found = []
    for section in draft.sections:
        parts = _parts(section)
        found += [f"«{current[1]}»: بوكس الـ CTA والفيديو مايجوش بين خطوتين H3، انقلهم بعد آخر خطوة"
                  for current, following in zip(parts[:-1], parts[1:], strict=True)
                  if _next_h3_step(current, following) and _has_media(current[2])]
    return found


def _same(left: str, right: str) -> bool:
    return textutils.normalize_text(left).strip() == textutils.normalize_text(right).strip()


def _names_topic(words: list[str], brief: dict) -> bool:
    keyword = textutils.tokens(_APOSTROPHES.sub("", str(brief.get("main_keyword") or "")))
    meaningful = [token for token in keyword if token not in textutils.STOPWORDS] or keyword
    if not meaningful:
        return bool(words)
    return any(textutils.token_matches(token, word) for token in meaningful for word in words)


def faq_heading_ok(text: str, brief: dict, language: str) -> bool:
    """The FAQ heading starts with the language's label and names the article's topic."""
    found = textutils.normalize_text(_APOSTROPHES.sub("", text)).split()
    for prefix in FAQ_PREFIXES.get(language, ()):
        label = textutils.normalize_text(prefix).split()
        if found[:len(label)] == label and len(found) > len(label):
            return _names_topic(found[len(label):], brief)
    return False


def conclusion_heading_ok(text: str, language: str) -> bool:
    name = CONCLUSION_NAMES.get(language)
    return name is None or _same(text, name)


def _marked(draft: Draft, marker: str) -> Section | None:
    return next((s for s in draft.sections if s.marker == marker), None)


def _closing_names(draft: Draft, brief: dict, language: str) -> list[str]:
    problems = []
    conclusion = _marked(draft, ws.CONCLUSION_SECTION)
    if conclusion and not conclusion_heading_ok(conclusion.heading.text, language):
        problems.append(f"«{conclusion.heading.text}»: عنوان الخاتمة يكون «{CONCLUSION_NAMES[language]}» بس")
    faq = _marked(draft, ws.FAQ_SECTION)
    if faq and language in FAQ_PREFIXES and not faq_heading_ok(faq.heading.text, brief, language):
        problems.append(f"«{faq.heading.text}»: عنوان الأسئلة يكون «{FAQ_PREFIXES[language][0]} …» "
                        "وبعدها موضوع المقال")
    return problems


def has_steps(draft: Draft) -> bool:
    return any(len(run) >= MIN_STEP_RUN for run in mdparse.numbered_runs(draft.sections))


def _body_h2_count(draft: Draft, brief: dict) -> list[str]:
    if str(brief.get("format_id") or "") in UNCOUNTED_FORMATS:
        return []
    body = sum(1 for s in draft.sections if s.marker not in ws.CLOSING_SECTIONS)
    span = f"من {BODY_H2_MIN} إلى {BODY_H2_MAX} (غير الـ CTA والخاتمة والأسئلة والمصادر)"
    if body < BODY_H2_MIN:
        return [f"جسم المقال فيه {body} عناوين H2 والمطلوب {span}: كل نقطة كبيرة تاخد H2"]
    if body > BODY_H2_MAX and not has_steps(draft):
        return [f"جسم المقال فيه {body} عناوين H2 والمطلوب {span}: اجمع الأقسام القريبة تحت H2 واحد"]
    return []


def _crowded(draft: Draft) -> list[str]:
    found = []
    for section in draft.sections:
        count = sum(1 for heading in section.subheadings if heading.level == 3)
        if section.marker != ws.FAQ_SECTION and count > CROWDED_H3:
            found.append(f"«{section.heading.text}»: تحته {count} عناوين H3، المحاور الكبيرة تطلع H2 لوحدها")
    return found


def check(niche: Niche, draft: Draft, brief: dict, strict: bool = False) -> dict:
    if strict:
        return make_result(CHECK_ID, PASS, details=["قالب العميل الثابت: عناوينه من العميل، فقواعد العناوين مش بتتطبق"])
    language = language_of(niche.language_code)
    fatal = [_heading_texts(draft, language), _media_headings(draft), _media_between_h3_steps(draft),
             _closing_names(draft, brief, language), _body_h2_count(draft, brief)]
    return rules_result(CHECK_ID, fatal, [_crowded(draft)])


# ------------------------------------------------------------------ the brief

def _brief_headings(brief: dict) -> list[tuple[str, str, str]]:
    """(where, text, section) of every heading the brief proposes; the section only on H2s, where a closing
    section's name applies (its H3s, such as the FAQ questions, carry the same section id)."""
    found = [("title", str(brief.get("title") or ""), "")]
    for number, item in enumerate(brief.get("outline") or [], start=1):
        if isinstance(item, dict):
            section = str(item.get("section") or "") if item.get("level") == 2 else ""
            found.append((f"outline item {number}", str(item.get("text") or ""), section))
    conversion = brief.get("conversion") if isinstance(brief.get("conversion"), dict) else {}
    found.append(("conversion.hard_cta_heading", str(conversion.get("hard_cta_heading") or ""), ""))
    return [entry for entry in found if entry[1].strip()]


def _closing_name_problem(where: str, text: str, section: str, brief: dict, language: str) -> str | None:
    if section == ws.CONCLUSION_SECTION and not conclusion_heading_ok(text, language):
        return f"{where}: the conclusion heading is '{CONCLUSION_NAMES[language]}' only."
    if section == ws.FAQ_SECTION and language in FAQ_PREFIXES and not faq_heading_ok(text, brief, language):
        return f"{where}: the FAQ heading is '{FAQ_PREFIXES[language][0]} …' followed by the article's topic."
    return None


def _outline_count_problem(brief: dict) -> str | None:
    """6 to 9 body H2s in the outline too: the writer adds no H2 the brief does not list."""
    if str(brief.get("format_id") or "") in UNCOUNTED_FORMATS:
        return None
    body = [str(i.get("text") or "") for i in brief.get("outline") or []
            if isinstance(i, dict) and i.get("level") == 2 and i.get("section") not in ws.CLOSING_SECTIONS]
    steps = sum(1 for text in body if mdparse.step_number(text) is not None)
    if BODY_H2_MIN <= len(body) <= BODY_H2_MAX or (len(body) > BODY_H2_MAX and steps >= MIN_STEP_RUN):
        return None
    return (f"outline has {len(body)} body H2 items (hard_cta, conclusion, faq and sources not counted); the "
            f"article needs {BODY_H2_MIN} to {BODY_H2_MAX}: give every major point its own H2, or merge close ones.")


def brief_problems(brief: dict, language: str) -> list[str]:
    """The heading rules on the headings a brief proposes, so the writer is never told to break them."""
    problems = []
    for where, text, section in _brief_headings(brief):
        problems += [f"{where} «{text}»: {_message(MESSAGES_EN, code, detail)}."
                     for code, detail in heading_issues(text, language)]
        named = _closing_name_problem(where, text, section, brief, language)
        if named:
            problems.append(named)
    count = _outline_count_problem(brief)
    return problems + ([count] if count else [])
