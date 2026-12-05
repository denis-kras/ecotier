import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.rolecheck"))

import pytest


def test_role_rank__all_roles():
    assert [m.role_rank(r) for r in ("guest", "user", "editor", "admin", "owner")] == [0, 1, 2, 3, 4]


def test_role_rank__unknown_raises():
    with pytest.raises(ValueError):
        m.role_rank("root")


def test_role_rank__case_sensitive():
    with pytest.raises(ValueError):
        m.role_rank("Admin")


def test_can_perform__exact_minimum():
    assert m.can_perform("editor", "edit") is True


def test_can_perform__below_minimum():
    assert m.can_perform("admin", "delete_space") is False


def test_can_perform__higher_role_allowed():
    assert m.can_perform("owner", "view") is True


def test_can_perform__unknown_action_never_allowed():
    assert m.can_perform("owner", "format_disk") is False


def test_can_perform__unknown_role_raises():
    with pytest.raises(ValueError):
        m.can_perform("visitor", "view")


def test_highest_role__picks_highest():
    assert m.highest_role(["guest", "owner", "user"]) == "owner"


def test_highest_role__empty_is_guest():
    assert m.highest_role([]) == "guest"


def test_highest_role__duplicates():
    assert m.highest_role(["user", "user"]) == "user"


def test_highest_role__unknown_raises():
    with pytest.raises(ValueError):
        m.highest_role(["user", "king"])


def test_can_assign__lower_role():
    assert m.can_assign("owner", "admin") is True


def test_can_assign__same_role_refused():
    assert m.can_assign("admin", "admin") is False


def test_can_assign__higher_role_refused():
    assert m.can_assign("user", "admin") is False


def test_can_assign__guest_assigns_nothing():
    assert m.can_assign("guest", "guest") is False


def test_can_assign__unknown_raises():
    with pytest.raises(ValueError):
        m.can_assign("admin", "boss")
