import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.passscore"))


def test_length_points__tiers():
    assert [m.length_points("a" * n) for n in (7, 8, 11, 12, 15, 16, 40)] == [0, 1, 1, 2, 2, 3, 3]


def test_length_points__empty():
    assert m.length_points("") == 0


def test_length_points__spaces_count():
    assert m.length_points("a b c d ") == 1


def test_class_count__one_kind():
    assert m.class_count("zzzz") == 1


def test_class_count__all_four():
    assert m.class_count("aB3!") == 4


def test_class_count__non_ascii_is_other():
    assert m.class_count("abcé") == 2


def test_class_count__space_is_other():
    assert m.class_count("ab cd") == 2


def test_score_password__empty_is_zero():
    assert m.score_password("") == 0


def test_score_password__mid_value():
    assert m.score_password("abcdefgh1") == 3 * 1 + 2


def test_score_password__reaches_cap():
    assert m.score_password("Abcdefghijklmnop1!") == 10


def test_score_password__capped_at_ten():
    assert m.score_password("Abcdefghijklmnopqrstuvwx1234!?") <= 10


def test_score_password__below_cap_untouched():
    assert m.score_password("Abcdefghijkl1") == 9


def test_strength_label__weak_top():
    assert m.strength_label(3) == "weak"


def test_strength_label__fair_edges():
    assert (m.strength_label(4), m.strength_label(6)) == ("fair", "fair")


def test_strength_label__strong_edge():
    assert m.strength_label(7) == "strong"


def test_strength_label__negative_is_weak():
    assert m.strength_label(-5) == "weak"
