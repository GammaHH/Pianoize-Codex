"""Static checkout adapter contracts. No model or Codex runtime is invoked."""
import re
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RELATIVE_SKILL = Path(".agents/skills/pianoize/SKILL.md")


def adapter(root=ROOT):
    return (root / RELATIVE_SKILL).read_text(encoding="utf-8")


def routes():
    return {
        request: (workflow, mode)
        for request, workflow, mode in re.findall(
            r"^\| ([a-z-]+) \| ([a-z-]+) \| ([a-z]+) \|$", adapter(), re.M
        )
        if request != "Request"
    }


@pytest.mark.parametrize(
    "intent,workflow,mode",
    [
        ("audio-or-url", "prepare-song", "default"),
        ("explicit-cover", "arrange-cover", "default"),
        ("sung-both-hands-playable", "arrange-transcription", "playable"),
        ("sung-full", "arrange-transcription", "full"),
        ("sung-default", "arrange-vocal", "default"),
        ("instrumental-or-transcription", "arrange-transcription", "default"),
        ("approved-video", "make-video", "default"),
    ],
)
def test_routing_contract(intent, workflow, mode):
    assert routes()[intent] == (workflow, mode)
    canonical = (ROOT / "skills" / workflow / "SKILL.md").read_text(encoding="utf-8")
    assert re.search(rf"^name: {workflow}$", canonical, re.M)
    assert "description:" in canonical
    if mode != "default":
        assert mode in canonical
        assert "arrange-transcription" in (
            ROOT / "skills/arrange-vocal/SKILL.md"
        ).read_text(encoding="utf-8")


def test_all_workflows_are_preserved():
    assert {workflow for workflow, _ in routes().values()} == {
        path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")
    }


def test_checkout_resolution_in_unicode_path(tmp_path):
    checkout = tmp_path / "繁體中文 checkout"
    skill = checkout / RELATIVE_SKILL
    skill.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / RELATIVE_SKILL, skill)
    for path in ("pyproject.toml", "arranging/workflow.md", "agents/arranger.md",
                 "arranging/main-session.md"):
        target = checkout / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, target)
    # The documented algorithm starts from the skill directory, not the caller cwd.
    assert "three levels above this skill directory" in adapter(checkout)
    resolved = skill.parent.parents[2]
    assert resolved == checkout
    assert (resolved / "pyproject.toml").is_file()
    assert (resolved / "arranging/workflow.md").is_file()


def test_canonical_delegation_recovery_and_approval_contract():
    text = adapter()
    references = re.findall(r"(?<![\w/])(?:arranging|agents)/[a-z-]+\.md", text)
    assert {"arranging/main-session.md", "arranging/workflow.md",
            "agents/arranger.md"} <= set(references)
    for reference in references:
        assert (ROOT / reference).is_file()
        assert (ROOT / reference).read_text(encoding="utf-8").strip()
    # Recovery retains both durable inputs, and approval follows a human decision.
    assert "notes.md" in text and "score.txt" in text
    assert "Stop if delegation fails." in text
    assert text.index("wait for human listening") < text.index("Task: approved")
    assert "explicit approval" in text
    session = (ROOT / "arranging/main-session.md").read_text(encoding="utf-8")
    steps = dict(re.findall(r"^(\d+)\. (.+)$", session, re.M))
    assert "Dispatch" in steps["5"]
    assert "notes.md" in steps["5"] and "score.txt" in steps["5"]
    assert "Task: revise:" in steps["5"]
    assert "Task: approved:" in steps["6"] and "step 5" in steps["6"]

