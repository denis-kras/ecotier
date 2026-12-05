import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.urlpath"))

import pytest


def test_normalize_path__root():
    assert m.normalize_path("/") == "/"


def test_normalize_path__dotdot_above_root_ignored():
    assert m.normalize_path("/../../a") == "/a"


def test_normalize_path__trailing_dotdot_keeps_slash():
    assert m.normalize_path("/a/b/..") == "/a/"


def test_normalize_path__relative_raises():
    with pytest.raises(ValueError):
        m.normalize_path("a/b")


def test_split_path__empty():
    assert m.split_path("") == []


def test_split_path__keeps_dot_segments():
    assert m.split_path("/a/./b") == ["a", ".", "b"]


def test_split_path__root():
    assert m.split_path("/") == []


def test_join_path__absolute_ref_replaces():
    assert m.join_path("/a/b/c", "/x/./y") == "/x/y"


def test_join_path__sibling():
    assert m.join_path("/a/b/c.html", "d.html") == "/a/b/d.html"


def test_join_path__climbs_above_root():
    assert m.join_path("/a.html", "../../b") == "/b"


def test_join_path__relative_base_raises():
    with pytest.raises(ValueError):
        m.join_path("a/b", "c")


def test_path_extension__uppercase_is_lowered():
    assert m.path_extension("/img/PHOTO.JPG") == "jpg"


def test_path_extension__no_dot():
    assert m.path_extension("/bin/tool") == ""


def test_path_extension__dotfile_has_none():
    assert m.path_extension("/home/user/.profile") == ""


def test_path_extension__dot_in_directory_only():
    assert m.path_extension("/a.b/c") == ""


def test_path_extension__trailing_dot():
    assert m.path_extension("/a/name.") == ""
