"""Eco-Fable mode is off by default, and only the user's own /ecotier:enable-eco-fable turns it on."""
import json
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


ADDON = "ecotier-limits"


def test_the_plugin_itself_has_no_hooks():
    assert not (ROOT / "hooks").exists()
    assert "hooks" not in json.loads(text(".claude-plugin/plugin.json"))


def test_the_enable_command_installs_the_add_on_and_names_it_to_the_user():
    command = text("commands/enable-eco-fable.md")
    assert "`claude plugin install %s --marketplace denis-kras/plugins`" % ADDON in command
    flat = " ".join(command.split())
    assert "that the plugin `%s` is installed" % ADDON in flat
    assert "Ask the user whether to install the add-on plugin `%s`, and wait for the answer." % ADDON in flat
    assert flat.index("Ask the user whether to install") < flat.index("`claude plugin install")


def test_saying_no_is_recorded_on_one_line_that_every_command_and_the_skill_know():
    start = "- Without limits check:"
    for path in ("SKILL.md", "commands/enable-eco-fable.md", "commands/disable-eco-fable.md", "commands/disable.md"):
        assert start in text(path), path
    assert start not in text("references/eco-fable.md")
    assert ADDON in front_matter("commands/enable-eco-fable.md")


def test_both_disable_commands_uninstall_the_add_on():
    for name in ("disable-eco-fable", "disable"):
        assert "`claude plugin uninstall %s@denis-kras`" % ADDON in " ".join(text("commands/%s.md" % name).split()), name


def test_no_other_command_installs_anything():
    for path in (ROOT / "commands").glob("*.md"):
        if path.name != "enable-eco-fable.md":
            assert "plugin install" not in path.read_text(encoding="utf-8"), path.name


def test_skill_shows_a_red_line_when_the_limits_are_unknown_or_the_add_on_is_silent():
    skill = " ".join(text("SKILL.md").split())
    assert "🔴 ecotier: could not read your usage limits: <reason>." in skill
    assert "🔴 ecotier: the ecotier-limits plugin gave no usage figures" in skill
    assert "`save total`" in skill and "`save fable`" in skill


def test_readme_names_the_add_on_and_explains_the_red_line():
    readme = text("README.md")
    assert ADDON in readme
    assert "🔴" in readme
