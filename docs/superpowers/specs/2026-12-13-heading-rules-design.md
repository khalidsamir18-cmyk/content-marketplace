# Heading rules from the team's review (design)

Date: 2026-12-13. Approved in chat by the person, rule by rule.

## Why

The team ran the plugin on a client site (Scholar Institute) and reviewed seven articles
("Content Agent Output Review Against SEO Acuity Standards", 2026-12-12). Its notes are meant for every
site, not one client. This change takes the notes on headings. Links, verses, CTA and the rest come later.
The person's priority: nothing that works today may break.

## Rules (every niche on the `seo-acuity` profile)

Kept as they are: one H1, no skipped level, a bridge paragraph before the first H3, a question heading
answered on the next line, literal headings, the keyword rules of 0.2.0.

New, all languages:

1. No colon in any heading (H1 to H4). A verse or time reference such as `56:79` is not a colon that
   splits the heading. The SEO title and the meta description are not headings.
2. No dash that splits a heading (` - `, `–`, `—`) and no range such as `1-2`. Compounds such as
   `Step-by-Step`, `1-to-1`, `5-Day` and `al-Ikhlas` are allowed. A number in a heading is written `1.`,
   never `1-` (Arabic lists in the text keep `1- `).
3. No `Step N` / `Lesson N` / `الخطوة` / `الدرس` label before a step heading.
4. How-to articles: every step is its own H2, numbered `1.`, `2.`, `3.` in order, from the first body H2.
   Supporting sections (mistakes, special cases) follow as unnumbered H2s, then the hard CTA, the
   conclusion and the FAQ. The CTA box and the videos sit where they sit in every article, even between two
   step H2s. Steps inside another type of article stay H3s under their section, numbered `1.`, and nothing
   comes between two H3 steps: the CTA box and the video go after the last one (the person's correction).
5. No heading above a video or a CTA box. Only the hard CTA has a heading.
6. The conclusion heading is `Conclusion` (Arabic: `الخاتمة`).
7. The FAQ heading names the topic: `Frequently Asked Questions About …` (Arabic: `الأسئلة الشائعة حول …`
   or `… عن …`).
8. 6 to 9 body H2s (the closing sections do not count). An article with numbered step H2s may pass 9.
   Hub pages are not articles and keep their own minimum.
9. Warning only: an H2 (other than the FAQ) with more than 5 H3s.

New, English niches only:

10. Title Case in every heading.

New, English and Arabic (the person's correction, 2026-12-13):

11. A heading that starts with a question word is a real question (`?` / `؟`), or a statement worded
    otherwise. English: How / What / Why / When / Where / Which / Who ("How to …", "How-To …" and other
    "<wh-word> to …" forms are allowed). Arabic: كيف، ما، ماذا، لماذا، متى، أين، هل، كم ("كيفية …" and
    "طريقة …" are statements; "من" and "أي" are left out, they also mean "from" and "any").

New, niches whose language is not Arabic:

12. Arabic letters inside a heading are written by their names (`Dal Ba Ra`, not `د ب ر`).

## Decisions taken with the person

- Rule 4 replaces "steps as a list or H3s under one steps H2" in the how-to template.
- In an article with numbered step H2s, a secondary keyword that fits no step or supporting H2 may sit in
  an H3 or an FAQ question (with the first paragraph under it containing it). Every other article still
  needs an H2 per secondary keyword.
- Found while building: the review's own step heading ("1. Prepare What You Need Before You Teach Quran to
  Toddlers") failed the keyword-placement checks, which wanted the word "how". The placement checks now also
  accept the keyword without its leading question frame (how to, what is, can you, كيف, ما هو …). This only
  widens what passes; nothing that passed before can fail.
- Rule 11 covers Why / When / Where / Which / Who as well as How / What: the same pattern.
- Where the review and the earlier writing guide differ, the review wins (it is newer and comes from
  testing). For headings that means Title Case for English replaces the old sentence case.

## How it works, and what must not break

- A new review check, `standards_headings`, runs for `seo-acuity` niches only. The `default` profile is
  untouched. A strict client template (`page_templates`) is skipped: its headings are the client's own.
- The how-to template marks its steps section `numbered_h2: true`; the format check reads the run of
  numbered H2s as that one section and counts the steps. The featured-snippet check accepts a run of at
  least three numbered H2s as the list.
- `brief check` (seo-acuity) applies the text rules to the brief's title, outline and hard CTA heading, and
  checks that a how-to outline lists the steps as numbered H2 items. Briefs approved before the change are
  not re-checked; the writer follows the new template and the heading rules where an old outline differs.
- Drafts still in review will be sent back when a heading breaks a rule: that is expected.

## Left out on purpose

- A maximum of 9 H2s in a how-to with more steps.
- Numbered H2s for list or benefits posts: the person approved steps only.
