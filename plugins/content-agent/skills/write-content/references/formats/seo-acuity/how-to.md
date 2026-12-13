---
id: how_to
label: هاو تو (طريقة / خطوات)
snippet_target: list
sections:
  - id: steps
    label: الخطوات (كل خطوة H2 مرقم)
    required: true
    placement: body
    numbered_h2: true
    checks:
      - {type: min_numbered_h2, value: 3}
  - id: common_mistakes
    label: أخطاء شائعة
    required: true
    placement: body
    checks:
      - {type: min_words, value: 30}
  - id: hard_cta
    label: بلوك الـ CTA (عنوان بفعل أمر)
    required: true
    placement: body
    checks:
      - {type: max_words, value: 120}
  - id: conclusion
    label: الخلاصة
    required: true
    placement: body
    checks:
      - {type: max_words, value: 160}
  - id: faq
    label: الأسئلة الشائعة
    required: true
    placement: body
    checks:
      - {type: min_subheadings, value: 3}
  - id: sources
    label: المصادر (فقط عند الحاجة)
    required: false
    placement: body
document_checks:
  - {type: min_h2, value: 7}
---
Format: how-to, written for the SEO Acuity blueprint. Article type: how-to. The reader wants to do
something and needs the shortest reliable path.

Blueprint order: H1 that states the task ("How to …"), short intro (the first paragraph a 40-60 word
direct answer with the main keyword, then a hook line; say the outcome and how long it takes or how hard
it is when the source supports it), the Take Away (bold label line plus 3-5 bullets), then the steps,
then the supporting sections (common_mistakes and any special case), then hard_cta, conclusion, faq, and
sources only when the brief says so.

Steps: every step is its own H2, numbered by hand in the heading: `## 1. …`, `## 2. …`, `## 3. …`, in
order, from the first H2 after the intro. Put `<!-- section: steps -->` once, on the line before
`## 1. …`. At least three steps. Never "Step 1:" or "Lesson 1:" before the number, never a colon or a
dash in the heading, never the steps as H3s under one grouping H2. The first step carries the main
keyword (the first H2 always does): when the reader needs something before starting, that is step 1
("1. Prepare What You Need Before You …"), with tools, access, knowledge, and time or cost where the
source supports a figure. Each step heading starts with a verb and does one thing. Under each step, the
first paragraph says what the step is and why it matters; then how to do it and how the reader knows it
worked. A step may hold H3s for its parts, with a bridge paragraph before the first H3. Keep the order
strictly chronological and split anything that does two things. These numbered H2s are the
featured-snippet list.

The body needs at least six H2s in all (steps plus supporting sections, the closing sections not counted):
a short task gets more steps or a special-case section, never filler.

Supporting sections come after the last step as unnumbered H2s: common_mistakes (the errors people
actually make and how to avoid or undo each one, each tied to a step number) and any special case the
brief's outline asks for. Practitioner knowledge is welcome; invented anecdotes are not. No other H2
sits between two steps. The mid-article video and CTA box go where the CTA map of the writing rules puts
them in every article (at the end of the middle body H2, with no heading above them), even when that H2 is
a step.

Soft CTAs: two or three light mentions of the client's offer inside the steps or the mistakes (for
example where a step is easier with the client's service), written as help, not an ad.

Hard CTA, conclusion, FAQ and sources: follow the closing sections of the writing rules exactly: a
command-verb H2 naming the value, one short sales paragraph, the brief's button verbatim and the
marketing image marker; a recap with the main keyword again under the heading "Conclusion" ("الخاتمة"
in Arabic); 3-6 FAQ questions as H3 with the direct answer first (at most four lines) under "Frequently
Asked Questions About …" ("الأسئلة الشائعة حول …"); sources last and only when the brief's
sources_section is true.

Common failures: steps written as H3s or as a list under one H2; "Step 1:" headings; steps that bundle
several actions; steps without a result; requirements the reader only discovers at step four; a how-to
that is really an essay about why; an unnumbered H2 between two steps; a hard CTA placed after the
conclusion.

Mark each section with `<!-- section: id -->` on the line before its heading (the steps once, before
step 1).
