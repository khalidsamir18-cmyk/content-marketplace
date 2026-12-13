#!/usr/bin/env python3
"""The route hook of the content-agent plugin: a site's articles are written through the plugin.

A session once took "write the articles in this sheet and upload them to Drive" as a job of its own: it
wrote a brief in /tmp and sent general agents to write the articles, so none of the plugin's rules, its
review or its niche settings applied. Two checks stop that:

1. UserPromptSubmit: a request to write articles or a site's content gets a note naming the entry skill
   (`content-agent:write-articles`). It never blocks a prompt: a request that is not about a site's
   articles (a social post, code) is left to the model, which the note tells to ignore it then.
2. PreToolUse on the Agent tool: inside a niche folder (a folder with niche.md, a folder below one, or a
   folder holding one), a generic agent (general-purpose, claude, a fork) asked to write an article is
   refused. Articles are written by `content-agent:content-writer`, which the skills dispatch.

Output: JSON context on stdout for the note, exit 2 with the reason on stderr to refuse, silence to let
the call through. Any failure of the hook lets the call through (exit 1 with a note).
Standard library only, and no syntax newer than Python 3.9.
"""
from __future__ import annotations

import json
import os
import re
import sys

ALLOWED = ("allow", "")
CONTEXT, DENY = "context", "deny"
DENY_EXIT, SKIPPED_EXIT = 2, 1
PREFIX = "content-agent guard: "
NICHE_FILE = "niche.md"
MAX_PARENTS = 6  # how far up a niche folder is looked for
MAX_CHILDREN = 200  # folders of the working folder looked into for a niche.md
SCAN_CHARS = 4000  # only the start of a long prompt is read
PLUGIN_AGENT_PREFIX = "content-agent:"
GENERIC_AGENTS = ("", "general-purpose", "claude", "fork")

WRITE_WORDS = re.compile(
    r"(?:\b(?:write|writes|writing|draft|drafting|rewrite)\b"
    r"|اكتب|أكتب|نكتب|تكتب|يكتب|هتكتب|هنكتب|كتابة|كتابه)", re.IGNORECASE)
CONTENT_WORDS = re.compile(
    r"(?:\b(?:articles?|blog ?posts?|blog content|seo content|website content|site content|content for)\b"
    r"|مقال|كونتنت|محتوى|محتوي|بلوج|بلوق|مدونة|مدونه)", re.IGNORECASE)
ARTICLE_TASK = re.compile(
    r"(?:\b(?:write|writes|writing|draft|drafting|rewrite)\b[^\n]{0,80}?\b(?:articles?|blog posts?)\b"
    r"|(?:اكتب|أكتب|كتابة|كتابه)[^\n]{0,80}?مقال)", re.IGNORECASE)

NOTE = (
    "content-agent: this request asks for a site's articles or content. SEO articles for a website go "
    "through the content-agent plugin: start with the `content-agent:write-articles` skill. It finds the "
    "site's own niche folder (or sets one up), imports the sheet, writes with `content-agent:content-writer`, "
    "runs the review and delivers to Google Docs and the sheet. Do not write the articles yourself, in a "
    "temporary brief, or with general-purpose agents: none of the niche's rules or the review would apply. "
    "If this request is not about a site's articles (a social post, an email, code), ignore this note."
)
REFUSAL = (
    PREFIX + "this folder is a content-agent niche, and a general agent was asked to write an article. "
    "Articles are written by content-agent:content-writer through the content-agent:write-articles skill "
    "(brief, writing, review, export), so the niche's rules and the review apply. Use the skill instead."
)


def _is_request_for_articles(text: str) -> bool:
    head = text[:SCAN_CHARS]
    if not head.strip() or head.lstrip().startswith("/"):
        return False
    return bool(WRITE_WORDS.search(head) and CONTENT_WORDS.search(head))


def _has_niche(folder: str) -> bool:
    return os.path.isfile(os.path.join(folder, NICHE_FILE))


def _near_a_niche(cwd: str) -> bool:
    """True when the folder, one of its parents, or one of its folders holds a niche.md."""
    folder = os.path.abspath(cwd)
    for _ in range(MAX_PARENTS + 1):
        if _has_niche(folder):
            return True
        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent
    try:
        entries = [entry for entry in os.scandir(cwd) if entry.is_dir(follow_symlinks=False)][:MAX_CHILDREN]
    except OSError:
        return False
    return any(_has_niche(entry.path) for entry in entries)


def _judge_agent(event: dict) -> tuple:
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return ALLOWED
    kind = str(tool_input.get("subagent_type") or "")
    task = tool_input.get("prompt")
    if kind.startswith(PLUGIN_AGENT_PREFIX) or kind not in GENERIC_AGENTS or not isinstance(task, str):
        return ALLOWED
    cwd = event.get("cwd")
    if not ARTICLE_TASK.search(task[:SCAN_CHARS]) or not isinstance(cwd, str) or not _near_a_niche(cwd):
        return ALLOWED
    return DENY, REFUSAL


def decide(event: dict) -> tuple:
    """(context, note) for a request to write articles, (deny, reason) for a refused agent, else ALLOWED."""
    if event.get("hook_event_name") == "UserPromptSubmit":
        text = event.get("prompt")
        return (CONTEXT, NOTE) if isinstance(text, str) and _is_request_for_articles(text) else ALLOWED
    if event.get("tool_name") == "Agent":
        return _judge_agent(event)
    return ALLOWED


def main(stdin: object = None, stdout: object = None, stderr: object = None) -> int:
    source, out, err = stdin or sys.stdin, stdout or sys.stdout, stderr or sys.stderr
    try:
        event = json.load(source)
        kind, text = decide(event) if isinstance(event, dict) else ALLOWED
    except Exception as exc:  # noqa: BLE001 - a broken hook must let the session go on, and say so
        err.write(f"{PREFIX}skipped ({type(exc).__name__}: {exc})\n")
        return SKIPPED_EXIT
    if kind == DENY:
        err.write(text + "\n")
        return DENY_EXIT
    if kind == CONTEXT:
        output = {"hookEventName": "UserPromptSubmit", "additionalContext": text}
        out.write(json.dumps({"hookSpecificOutput": output}, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
