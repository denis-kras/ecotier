import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.codes.semver"))

import pytest


def test_parse_version__v_prefix():
    assert m.parse_version("v1.10.3") == (1, 10, 3)


def test_parse_version__single_component_and_leading_zero():
    assert (m.parse_version("2"), m.parse_version("1.02")) == ((2,), (1, 2))


def test_parse_version__empty_component_raises():
    for bad in ("", "1..2", "1.", "v"):
        with pytest.raises(ValueError):
            m.parse_version(bad)


def test_parse_version__letters_and_five_parts_raise():
    for bad in ("1.2.x", "1.2.3.4.5", "-1.2"):
        with pytest.raises(ValueError):
            m.parse_version(bad)


def test_compare_versions__numeric_not_text():
    assert m.compare_versions("1.10", "1.9") == 1


def test_compare_versions__padding_makes_equal():
    assert m.compare_versions("2.0", "2.0.0") == 0


def test_compare_versions__older():
    assert m.compare_versions("1.2.9", "1.3") == -1


def test_compare_versions__prefix_ignored():
    assert m.compare_versions("v1.0", "1") == 0


def test_compare_versions__invalid_raises():
    with pytest.raises(ValueError):
        m.compare_versions("1.x", "1.0")


def test_bump_version__minor_resets_patch():
    assert m.bump_version("1.4.7", "minor") == "1.5.0"


def test_bump_version__major_resets_both():
    assert m.bump_version("1.4.7", "major") == "2.0.0"


def test_bump_version__patch_and_padding_and_prefix():
    assert m.bump_version("v2", "patch") == "2.0.1"


def test_bump_version__bad_part_or_long_version_raises():
    with pytest.raises(ValueError):
        m.bump_version("1.0.0", "build")
    with pytest.raises(ValueError):
        m.bump_version("1.0.0.1", "patch")


def test_max_version__numeric_order():
    assert m.max_version(["1.9", "1.10", "1.2.5"]) == "1.10"


def test_max_version__single_item_kept_as_written():
    assert m.max_version(["v3.0"]) == "v3.0"


def test_max_version__tie_returns_first_listed():
    assert m.max_version(["1.0", "1.0.0", "0.9"]) == "1.0"


def test_max_version__tie_first_listed_when_newest_repeats_later():
    assert m.max_version(["0.1", "2.0.0", "2"]) == "2.0.0"


def test_max_version__empty_raises():
    with pytest.raises(ValueError):
        m.max_version([])
