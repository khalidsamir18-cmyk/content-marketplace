# Article requests go through the plugin — design

## Why

On 2026-12-13 the team asked a session, opened in the Scholar niche folder, to write the Watches Prime
articles from a content sheet, upload them to Drive and link them in the sheet. The plugin (0.4.0) was
loaded and its skills were listed, but the session never used them. It wrote its own brief in /tmp, sent
ten general-purpose agents to write HTML, and uploaded the result. None of the writing guide, heading rules,
CTA map or review applied, and the team saw "none of the updates".

Causes, from the session's transcript:

1. No skill described the request. Every description assumed the plugin's own pipeline (an approved brief,
   a mapped page, a keyword mastersheet to turn into a map).
2. The site had no niche folder, and the working folder was another site's niche.
3. Drive upload and sheet links were not part of the plugin.
4. Nothing stopped a general agent from writing an article.

## Goals

- A request to write a site's articles reaches the plugin by itself, in Arabic or English, with a sheet,
  a list of titles or a topic.
- The site gets its own niche folder (one per language); another site's folder is never reused.
- The team's content-plan sheet imports as it is: title (H1), keywords in one cell, language column.
- The title the team chose is the article's H1.
- Reviewed pages are delivered as Google Docs, with links written back to the sheet.

## Non-goals

- Skipping the plugin's pipeline (research, interview, approvals, review) for speed.
- Writing to the sheet without the person's say for cells that already hold a link.
- A Drive client inside the scripts: the upload goes through the Google Drive connector of the session.

## Approaches

1. **Descriptions only:** widen the existing skills' descriptions. Cheap, but the choice stays with the
   model and nothing handles a site without a folder or the delivery.
2. **An entry skill plus hooks (chosen):** one skill, `write-articles`, described for exactly this kind of
   request, routes to the existing skills; a `UserPromptSubmit` hook names it on such requests; a
   `PreToolUse` hook on the Agent tool refuses a general agent writing an article inside a niche folder.
3. **Hard block everywhere:** refuse any general agent whose task mentions an article, in any folder. Too
   broad: the person runs other content workflows with their own agents.

## Design

- `skills/write-articles/SKILL.md`: site and folder, then pages (import-mastersheet, keywords input, or
  map), then the autopilot, then delivery (`export --docs`, Drive `create_file` with the printed file
  reference, sheet `update_values` in the page's row).
- `hooks/guard_route.py`, run through `run-guard.sh guard_route.py`: the note on prompts (never blocks)
  and the Agent refusal near a niche folder (the folder, a parent or a child holds `niche.md`).
- `mastersheet.py`: title, language and combined keyword columns; volumes and dash cells; `SheetRow.title`.
  `importer.run` passes the niche's language and keeps `title` in `imports/mastersheet.json`.
- `sheetfacts.py`: the sheet row of a map page (matched by main keyword) as `facts.sheet` in
  `brief questions`; the brief skills make its title the H1.
- `export.export_docs` and `docsformat.py`: `exports/<id>.docs.md` with the editor's table and the CTA
  boxes as HTML code blocks; `export --docs` prints `sha256:<hash>:<path>` for the connector.

## Checked

- A markdown upload through the connector becomes a Google Doc with headings, tables, links, lists and
  the box HTML kept as text (test upload on 2026-12-13, then trashed).
- The original request replayed headless, with the installed plugin and with this branch, to compare
  which path the session takes.
