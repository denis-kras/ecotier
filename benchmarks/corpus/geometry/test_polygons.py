import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.geometry.polygons"))


def test_shoelace_area__rectangle():
    assert m.shoelace_area([(0, 0), (4, 0), (4, 3), (0, 3)]) == 12.0


def test_shoelace_area__clockwise_is_positive():
    assert m.shoelace_area([(0, 0), (0, 3), (4, 3), (4, 0)]) == 12.0


def test_shoelace_area__triangle():
    assert m.shoelace_area([(0, 0), (6, 0), (0, 5)]) == 15.0


def test_shoelace_area__too_few_vertices():
    assert m.shoelace_area([(1, 1), (2, 2)]) == 0.0


def test_ring_length__default_is_closed():
    assert m.ring_length([(0, 0), (3, 0), (3, 4)]) == 12.0


def test_ring_length__explicit_closed():
    assert m.ring_length([(0, 0), (3, 0), (3, 4)], closed=True) == 12.0


def test_ring_length__open_path():
    assert m.ring_length([(0, 0), (3, 0), (3, 4)], closed=False) == 7.0


def test_ring_length__single_vertex():
    assert m.ring_length([(2, 2)]) == 0.0


def test_winding_direction__counter_clockwise():
    assert m.winding_direction([(0, 0), (4, 0), (4, 4), (0, 4)]) == "ccw"


def test_winding_direction__clockwise():
    assert m.winding_direction([(0, 0), (0, 4), (4, 4), (4, 0)]) == "cw"


def test_winding_direction__collinear_is_flat():
    assert m.winding_direction([(0, 0), (1, 1), (2, 2)]) == "flat"


def test_inside_polygon__inside_square():
    assert m.inside_polygon([(0, 0), (4, 0), (4, 4), (0, 4)], 1, 3) is True


def test_inside_polygon__outside_square():
    assert m.inside_polygon([(0, 0), (4, 0), (4, 4), (0, 4)], 5, 1) is False


def test_inside_polygon__concave_notch():
    shape = [(0, 0), (6, 0), (6, 6), (3, 2), (0, 6)]
    assert m.inside_polygon(shape, 3, 5) is False
    assert m.inside_polygon(shape, 3, 1) is True
