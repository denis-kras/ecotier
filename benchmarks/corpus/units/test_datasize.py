import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.datasize"))

import pytest


def test_parse_size__binary_unit():
    assert m.parse_size("1.5 KiB") == 1536


def test_parse_size__decimal_unit():
    assert m.parse_size("2 MB") == 2000000


def test_parse_size__lower_case_unit():
    assert m.parse_size("1 kib") == 1024


def test_parse_size__mixed_case_unit():
    assert m.parse_size("3 gB") == 3000000000


def test_parse_size__unknown_unit_raises():
    with pytest.raises(ValueError):
        m.parse_size("5 TB")


def test_humanize_bytes__small():
    assert m.humanize_bytes(500) == "500 B"


def test_humanize_bytes__kibibytes():
    assert m.humanize_bytes(1536) == "1.5 KiB"


def test_humanize_bytes__exact_boundary():
    assert m.humanize_bytes(1024 ** 2) == "1.0 MiB"


def test_humanize_bytes__negative_raises():
    with pytest.raises(ValueError):
        m.humanize_bytes(-1)


def test_transfer_seconds__exact():
    assert m.transfer_seconds(125000000, 1000) == 1


def test_transfer_seconds__rounds_up():
    assert m.transfer_seconds(1000000, 100) == 1


def test_transfer_seconds__empty_transfer():
    assert m.transfer_seconds(0, 50) == 0


def test_transfer_seconds__zero_speed_raises():
    with pytest.raises(ValueError):
        m.transfer_seconds(10, 0)


def test_sort_sizes__ascending():
    assert m.sort_sizes(["1 MB", "10 B", "2 KB"]) == ["10 B", "2 KB", "1 MB"]


def test_sort_sizes__decimal_below_binary():
    assert m.sort_sizes(["1 KiB", "1 KB", "900 B"]) == ["900 B", "1 KB", "1 KiB"]


def test_sort_sizes__equal_sizes_keep_input_order():
    assert m.sort_sizes(["1 KB", "1000 B"]) == ["1 KB", "1000 B"]
