"""Requests to write a site's articles go through the plugin: a note on the request, and no general agent
writing an article inside a niche folder."""
import json
import subprocess
from pathlib import Path

import pytest
from guardkit import HOOK_TIMEOUT, WRITER, make_site

import guard_route

HOOK = Path(guard_route.__file__).resolve().parent / "run-guard.sh"
HOOKS_JSON = HOOK.parent / "hooks.json"
WATCHES = ("محتاج اكتب كونتنت للويب سايت بتاع اسمه واتشز برايم، وهشارك معاك الشيت ده فيه كل الكيوردز. "
           "نحتاجك بعد ما تكتب هترفع الحاجات دي على درايف وهتعمل لها لينك بجوجل شيت")
ARTICLE_TASK = ("You are writing one SEO blog article for the Egyptian watch store Watches Prime. "
                "Write it, save it, and report back.")


def prompt(text: str) -> dict:
    return {"hook_event_name": "UserPromptSubmit", "prompt": text, "cwd": "/tmp"}


def agent(cwd: Path, text: str = ARTICLE_TASK, subagent_type: str = "general-purpose") -> dict:
    return {"hook_event_name": "PreToolUse", "tool_name": "Agent", "cwd": str(cwd),
            "tool_input": {"subagent_type": subagent_type, "description": "Write row 5", "prompt": text}}


@pytest.mark.parametrize("text", [
    WATCHES,
    "اكتبلي 5 مقالات للموقع من الشيت ده",
    "Write 10 blog posts for example.com from this keyword sheet",
    "Please draft the articles in rows 2-11 and upload them to Drive",
])
def test_a_request_to_write_a_sites_articles_gets_the_note(text):
    kind, note = guard_route.decide(prompt(text))
    assert kind == guard_route.CONTEXT
    assert "content-agent:write-articles" in note and "general-purpose" in note


@pytest.mark.parametrize("text", [
    "write a python function that sorts a list",
    "اكتب بوست لينكدإن عن السيو",
    "/content-agent:write-articles --next 5",
    "what is the status of the niche?",
    "",
])
def test_other_requests_get_no_note(text):
    assert guard_route.decide(prompt(text)) == guard_route.ALLOWED


def test_a_general_agent_writing_an_article_in_a_niche_folder_is_refused(tmp_path):
    site = make_site(tmp_path)
    for cwd in (site / "quran", site / "quran" / "drafts", site):
        kind, reason = guard_route.decide(agent(cwd))
        assert kind == guard_route.DENY, cwd
        assert WRITER in reason and "write-articles" in reason


@pytest.mark.parametrize("subagent_type", ["", "claude", "fork"])
def test_every_generic_agent_type_counts(tmp_path, subagent_type):
    site = make_site(tmp_path)
    assert guard_route.decide(agent(site / "quran", subagent_type=subagent_type))[0] == guard_route.DENY


def test_arabic_article_tasks_count_too(tmp_path):
    site = make_site(tmp_path)
    assert guard_route.decide(agent(site / "quran", "اكتب مقال عن فضل سورة الملك واحفظه"))[0] == guard_route.DENY


def test_the_plugins_agents_other_agents_and_other_tasks_go_through(tmp_path):
    site = make_site(tmp_path)
    assert guard_route.decide(agent(site / "quran", subagent_type=WRITER)) == guard_route.ALLOWED
    assert guard_route.decide(agent(site / "quran", subagent_type="Explore")) == guard_route.ALLOWED
    assert guard_route.decide(agent(site / "quran", "Summarise the review file")) == guard_route.ALLOWED


def test_outside_a_niche_folder_a_general_agent_may_write(tmp_path):
    (tmp_path / "project").mkdir()
    assert guard_route.decide(agent(tmp_path / "project")) == guard_route.ALLOWED


def test_other_tools_and_odd_events_go_through(tmp_path):
    site = make_site(tmp_path)
    shell = {"tool_name": "Bash", "cwd": str(site / "quran"), "tool_input": {}}
    assert guard_route.decide(shell) == guard_route.ALLOWED
    assert guard_route.decide({"hook_event_name": "UserPromptSubmit", "prompt": 42}) == guard_route.ALLOWED
    bad_input = {**agent(site / "quran"), "tool_input": "x"}
    assert guard_route.decide(bad_input) == guard_route.ALLOWED


def run_hook(event: dict) -> subprocess.CompletedProcess:
    return subprocess.run(["/bin/sh", str(HOOK), "guard_route.py"], input=json.dumps(event), capture_output=True,
                          text=True, timeout=HOOK_TIMEOUT, check=False)


def test_through_the_hook_command_the_note_is_json_context(tmp_path):
    done = run_hook(prompt(WATCHES))
    assert done.returncode == 0, done.stderr
    output = json.loads(done.stdout)["hookSpecificOutput"]
    assert output["hookEventName"] == "UserPromptSubmit" and "write-articles" in output["additionalContext"]


def test_through_the_hook_command_the_refusal_is_exit_2(tmp_path):
    site = make_site(tmp_path)
    done = run_hook(agent(site / "quran"))
    assert done.returncode == 2 and done.stderr.startswith("content-agent guard:") and done.stdout == ""
    quiet = run_hook(prompt("hello"))
    assert (quiet.returncode, quiet.stdout) == (0, "")


def test_a_broken_event_never_blocks_a_prompt():
    done = subprocess.run(["/bin/sh", str(HOOK), "guard_route.py"], input="{not json", capture_output=True, text=True,
                          timeout=HOOK_TIMEOUT, check=False)
    assert done.returncode == 1 and "skipped" in done.stderr


def test_hooks_json_wires_the_prompt_and_the_agent_tool():
    hooks = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))["hooks"]
    prompt_commands = [h["command"] for entry in hooks["UserPromptSubmit"] for h in entry["hooks"]]
    assert any(c.endswith("run-guard.sh\" guard_route.py") for c in prompt_commands)
    agent_entries = [e for e in hooks["PreToolUse"] if e["matcher"] == "Agent"]
    assert agent_entries and agent_entries[0]["hooks"][0]["command"].endswith("guard_route.py")
