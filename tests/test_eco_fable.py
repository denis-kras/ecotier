"""Eco-Fable mode is off by default, and only the user's own /ecotier:enable-eco-fable turns it on."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODE_FILE = "ecotier-eco-fable.md"


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def front_matter(path):
    return text(path).split("---")[1]


def test_claude_cannot_run_the_mode_commands_itself():
    for name in ("enable-eco-fable", "disable-eco-fable"):
        assert re.search(r"^disable-model-invocation: true$", front_matter("commands/%s.md" % name), re.M)


def test_only_the_enable_command_writes_the_mode_file():
    mentions = {p.name for p in (ROOT / "commands").glob("*.md") if MODE_FILE in p.read_text(encoding="utf-8")}
    assert mentions == {"enable-eco-fable.md", "disable-eco-fable.md", "disable.md"}


def test_standing_delegation_does_not_bring_the_mode_with_it():
    for path in ("commands/enable.md", "commands/on.md", "references/standing-request.md"):
        assert "eco-fable" not in text(path).lower(), path


def test_template_and_skill_share_the_marker_line():
    marker = "Eco-Fable mode: on"
    assert marker in text("references/eco-fable.md")
    assert marker in text("SKILL.md")


def test_skill_forbids_turning_the_mode_on_any_other_way():
    skill = " ".join(text("SKILL.md").split())
    assert "Only the user's own `/ecotier:enable-eco-fable` turns it on." in skill
    assert "Never write that file yourself outside that command" in skill
