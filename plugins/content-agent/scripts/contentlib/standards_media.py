"""The SEO Acuity CTA map (the team's review, 2026-12-13): two CTA boxes and two videos in an article.

Video 1 and then box 1 close the body H2 number k (half the body H2s, rounded up); box 2 and then video 2
close the hard CTA block. `cta_box` in niche.md turns the boxes on and `videos` the videos; a niche with
neither is not checked. Hubs, commercial-service pages and strict client templates are left out. Messages
are Arabic, like the other standards checks.
"""
from __future__ import annotations

import math
import re
from collections.abc import Callable

from contentlib import media
from contentlib import writing_standards as ws
from contentlib.checkresult import PASS, make_result, rules_result
from contentlib.mdparse import Draft
from contentlib.niche import Niche

CHECK_ID = "standards_media"
PER_REGION = 1  # one box and one video mid-article, one of each at the end of the hard CTA block
MIDDLE_TOLERANCE = 1  # H2s box 1 may sit away from H2 number k before the review warns
EXEMPT_FORMATS = ("hub",)
EXEMPT_TYPES = (ws.COMMERCIAL,)
INTRO, BODY = "intro", "body"
OUTSIDE_NAMES = {INTRO: "المقدمة", ws.CONCLUSION_SECTION: "الخاتمة", ws.FAQ_SECTION: "الأسئلة الشائعة",
                 ws.SOURCES_SECTION: "المصادر"}
_LINK_LINE = re.compile(r"^https?://\S+$")
QUOTE_CHARS = 70

Region = tuple[str, str, int]  # (intro | body | a closing section id, its text, body H2 number or 0)


def _regions(draft: Draft) -> list[Region]:
    found: list[Region] = [(INTRO, draft.intro, 0)]
    number = 0
    for section in draft.sections:
        if section.marker in ws.CLOSING_SECTIONS:
            found.append((section.marker, section.body, 0))
        else:
            number += 1
            found.append((BODY, section.body, number))
    return found


def _middle(regions: list[Region]) -> tuple[int, int]:
    """(number of body H2s, k): the map puts video 1 and box 1 at the end of body H2 number k."""
    count = sum(1 for region, _, _ in regions if region == BODY)
    return count, math.ceil(count / 2)


def _placed(regions: list[Region], counter: Callable[[str], int]) -> dict[str, list[int]]:
    """For each region, the body H2 numbers (or 0) of every item the counter finds there."""
    found: dict[str, list[int]] = {}
    for region, text, number in regions:
        found.setdefault(region, []).extend([number] * counter(text))
    return found


def _where_problems(placed: dict[str, list[int]], first: str, second: str, outside: str) -> list[str]:
    problems = []
    body, closing = len(placed.get(BODY, [])), len(placed.get(ws.HARD_CTA_SECTION, []))
    if body != PER_REGION:
        problems.append(first.format(found=body))
    if closing != PER_REGION:
        problems.append(second.format(found=closing))
    problems += [f"{OUTSIDE_NAMES[region]}: {outside}" for region in OUTSIDE_NAMES if placed.get(region)]
    return problems


def _boxes(regions: list[Region], k: int) -> list[str]:
    return _where_problems(
        _placed(regions, media.count_boxes),
        f"بوكس الـ CTA الأول: لازم سطر {ws.CTA_BOX} واحد في نص المقال، في آخر H2 رقم {k} بعد الفيديو الأول، "
        "والموجود {found}",
        f"بوكس الـ CTA التاني: لازم سطر {ws.CTA_BOX} واحد في آخر بلوك الـ CTA الختامي قبل الفيديو التاني، "
        "والموجود {found}",
        f"شيل {ws.CTA_BOX} من هنا، مكانه نص المقال وآخر بلوك الـ CTA الختامي بس")


def _library(niche: Niche) -> tuple[set[str], list[str]]:
    try:
        text = (niche.root / niche.videos).read_text(encoding="utf-8")
    except OSError:
        return set(), [f"ملف مكتبة الفيديوهات {niche.videos} مش موجود، حطه أو صحّح videos في niche.md"]
    return set(media.video_ids(text)), []


def _video_lines(regions: list[Region]) -> list[str]:
    lines = [line.strip() for _, text, _ in regions for line in text.splitlines() if media.video_ids(line)]
    return [f"لينك الفيديو لوحده في سطر، من غير <> ولا [ ] ولا كلام جنبه: «{line[:QUOTE_CHARS]}»"
            for line in lines if not _LINK_LINE.match(line)]


def _videos(niche: Niche, regions: list[Region], k: int) -> list[str]:
    problems = _where_problems(
        _placed(regions, lambda text: len(media.video_ids(text))),
        f"الفيديو الأول: لازم فيديو واحد في نص المقال، في آخر H2 رقم {k} قبل البوكس الأول، والموجود {{found}}",
        "الفيديو التاني: لازم فيديو واحد في آخر بلوك الـ CTA الختامي بعد البوكس التاني، والموجود {found}",
        "شيل الفيديو من هنا، مكانه نص المقال وآخر بلوك الـ CTA الختامي بس")
    ids = [video for _, text, _ in regions for video in media.video_ids(text)]
    if len(set(ids)) < len(ids):
        problems.append("نفس الفيديو اتكرر: استخدم فيديوهين مختلفين من المكتبة")
    library, missing_file = _library(niche)
    problems += missing_file
    if not missing_file:
        problems += [f"الفيديو {video} مش في مكتبة الفيديوهات ({niche.videos})، اختار فيديو منها"
                     for video in dict.fromkeys(ids) if video not in library]
    return problems + _video_lines(regions)


def _position(niche: Niche, regions: list[Region]) -> list[str]:
    """Soft: video 1 and box 1 close the same body H2, close to H2 number k."""
    count, k = _middle(regions)
    boxes = _placed(regions, media.count_boxes).get(BODY, []) if niche.cta_box else []
    videos = _placed(regions, lambda text: len(media.video_ids(text))).get(BODY, []) if niche.videos else []
    anchors = [found[0] for found in (boxes, videos) if len(found) == PER_REGION]
    problems = []
    if anchors and abs(anchors[0] - k) > MIDDLE_TOLERANCE:
        problems.append(f"البوكس والفيديو الأول في H2 رقم {anchors[0]} من {count}، مكانهم آخر H2 رقم {k} "
                        "(نص المقال)")
    if len(anchors) == len((boxes, videos)) and len(set(anchors)) > 1:
        problems.append("الفيديو الأول والبوكس الأول يتحطوا مع بعض في نفس الـ H2: الفيديو وبعده البوكس")
    return problems


def _skip_reason(niche: Niche, brief: dict, strict: bool) -> str:
    if not niche.cta_box and not niche.videos:
        return "مفيش cta_box ولا videos في niche.md، فخريطة الـ CTA والفيديوهات مش بتتفحص"
    if strict:
        return "قالب العميل الثابت: مكان البوكس والفيديو من القالب"
    article_type = brief.get("article_type") or ws.article_type_for(str(brief.get("format_id") or ""))
    if brief.get("format_id") in EXEMPT_FORMATS or article_type in EXEMPT_TYPES:
        return "الهَب وصفحات الخدمة مالهمش خريطة البوكسين والفيديوهين"
    return ""


def check(niche: Niche, draft: Draft, brief: dict, strict: bool = False) -> dict:
    reason = _skip_reason(niche, brief, strict)
    if reason:
        return make_result(CHECK_ID, PASS, details=[reason])
    regions = _regions(draft)
    _, k = _middle(regions)
    fatal = [_boxes(regions, k) if niche.cta_box else [], _videos(niche, regions, k) if niche.videos else []]
    return rules_result(CHECK_ID, fatal, [_position(niche, regions)])
