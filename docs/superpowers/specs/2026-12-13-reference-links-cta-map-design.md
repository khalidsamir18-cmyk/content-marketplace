# Reference links, two videos and two CTA boxes (design, 2026-12-13)

## Why

The team's review of the Scholar articles (findings 6 to 9) and the person's request of 2026-12-13:

1. Every Quran verse and every hadith links to its exact page (Quran.com, sunnah.com) as an external
   reference link.
2. Two videos per article, relevant to the page; when no video fits, a general brand video framed as a
   promotion tied to the page, never claiming the video shows what its title does not say.
3. The client's HTML CTA box appears twice in the page, not once.

The person approved the plan in chat and asked to apply it and push.

## Goals and non-goals

- General plugin mechanisms, switched on per niche by niche.md settings; a niche without the settings
  behaves exactly as before.
- Scholar is the first niche that switches them on.
- Not in scope: Uthmani text with diacritics, fatwa sources, the link bank of published posts, Google
  Docs delivery, topic-specific CTA boxes (the client has one box).

## Design

### Reference links (`fact_check.reference_links`)

A list in niche.md, each entry:

```yaml
- id: quran-link
  citation_pattern: '\((?:Quran|Qur.an)\s+(?P<name>\d{1,3}):(?P<ref>[0-9\-–]+)'
  names_file: sources/surah-names.csv          # CSV name,key; link names must resolve too
  link_patterns: ['quran\.com/(?P<name>\d{1,3})/(?P<ref>[0-9\-]+)']
  link_example: 'https://quran.com/{key}/{ref}'
  severity: error                               # default
```

The fact check collects every cited unit (key and verse ranges) and every linked unit. Each distinct
cited unit needs at least one link to the same key whose ranges overlap the citation, anywhere in the
draft (one link per verse is enough, not one per mention). A missing or wrong link is a `missing_link`
issue with the correct URL built from `link_example` as the suggestion. Sites named by `link_example`
count as credible in the Sources check, so a reference site that ranks in the SERP is not a competitor.

### The CTA map (`cta_box`, `videos`)

Two niche.md settings, both paths under the niche folder:

- `cta_box`: the client's HTML box. The writer writes the marker line `[CTA box]`; the export puts the
  HTML in place of every marker line.
- `videos`: the video library (real YouTube titles, URLs, what fits each one).

Under `seo-acuity`, for articles (not hubs, not commercial-service pages, not strict client templates):

- Video 1, then box 1, at the end of body H2 number k (k = half the body H2s, rounded up).
- At the end of the hard CTA block: box 2, then video 2.
- Fatal: exactly 2 boxes when `cta_box` is set and exactly 2 videos when `videos` is set, one of each in
  the body and one in the hard CTA block; two different videos, both in the library; each video URL alone
  on its own line. Soft: box 1 and video 1 more than one H2 away from H2 number k.
- `max_words` of a section no longer counts the box marker and the video (its label, description and
  link), so the hard CTA block keeps its 120-word cap on the sales text.
- The heading rules treat `[CTA box]` like the old placeholder (no heading above it, never between H3
  steps).

## What could break, and the answer

| Risk | Answer |
|------|--------|
| Hard CTA at 87-107 of 120 words; video 2 adds about 40 | media not counted in `max_words` |
| `[CTA box]` flagged as an unknown marker | added to the allowed markers |
| Writer rule "links off means no link at all" | reference links stay; only `page:` links go |
| quran.com ranks in a Quran SERP and fails the Sources check | reference sites are credible |
| Other niches | nothing changes until they set the new keys |

## Left to the builder

Exact messages, module split, test fixtures. The Scholar files (box HTML, video library with titles
checked through YouTube oEmbed, hadith collection names) live in the niche folder, outside the repo.
