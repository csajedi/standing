"""Squares and ground: names, area, lines, and the three maps into squares."""
import pytest

from standing import ground

P07 = 36764744538  # O4805315303, one of the replay's plots


def box(lon: float, lat: float, half: float) -> dict:
    return {"type": "Polygon", "coordinates": [[
        [lon - half, lat - half], [lon + half, lat - half], [lon + half, lat + half], [lon - half, lat + half],
        [lon - half, lat - half],
    ]]}


def test_a_square_has_two_names_and_they_agree():
    assert ground.name(P07) == "O4805315303"
    assert ground.number("O4805315303") == P07


def test_a_region_is_the_base_cell_and_first_five_digits():
    assert ground.name(ground.region(P07)) == "O48053"
    assert ground.REGION_KM2 == pytest.approx(1439.7, abs=0.05)


def test_area_is_the_count_times_one_square():
    assert ground.SQUARE_HA == pytest.approx(2.4381, abs=5e-5)
    assert ground.hectares(74576) == pytest.approx(181823.0, abs=0.5)


def test_a_point_lands_in_the_square_that_contains_it():
    lon, lat = ground.centre(P07)
    assert ground.at([lon, lon + 1e-5], [lat, lat - 1e-5]).tolist() == [P07, P07]


def test_an_outline_is_a_closed_ring_around_the_centre():
    ring = ground.outline(P07)
    lon, lat = ground.centre(P07)
    assert ring[0] == ring[-1] and len(ring) >= 5
    assert min(x for x, _ in ring) < lon < max(x for x, _ in ring)
    assert min(y for _, y in ring) < lat < max(y for _, y in ring)


def test_patches_draw_nine_sibling_squares_as_one_ring():
    parent = P07 // 9
    siblings = [parent * 9 + digit for digit in range(9)]
    assert len(ground.patches(siblings)) == 1
    assert len(ground.patches(siblings[:2])) == 2
    assert all(ring[0] == ring[-1] for ring in ground.patches(siblings[:2]))


def test_the_line_depends_on_the_set_and_not_on_the_order():
    squares = [P07, P07 + 1, P07 + 2]
    assert ground.line(squares) == ground.line([P07 + 2, P07, P07 + 1, P07])
    assert ground.line(squares) == ground.line(ground.tree(squares))
    assert ground.line(squares).startswith("burin:ogc-rhealpix:space:10:")


def test_one_square_fewer_is_a_different_line():
    assert ground.line([P07, P07 + 1]) != ground.line([P07])


def test_a_large_polygon_gives_the_squares_whose_centre_is_inside():
    lon, lat = ground.centre(P07)
    half = 0.002  # about 220 m each way, so the neighbours' centres are inside too
    got = ground.inside(box(lon, lat, half))
    assert P07 in got and len(got) > 1
    for square in got:
        x, y = ground.centre(square)
        assert abs(x - lon) < half and abs(y - lat) < half


def test_a_clearing_inside_one_square_touches_it_with_its_share():
    lon, lat = ground.centre(P07)
    got = ground.touched(box(lon, lat, 0.0003))  # about 66 m across, inside a 156 m square
    assert set(got) == {P07}
    assert 0 < got[P07] < 1


def test_a_clearing_too_small_to_hold_a_centre_still_touches_its_square():
    lon, lat = ground.centre(P07)
    x, y = lon + 3e-5, lat + 3e-5  # 3 m from the centre; the fine centres are 17 m apart
    speck = {"type": "Polygon", "coordinates": [[[x, y], [x + 1e-6, y], [x, y + 1e-6], [x, y]]]}
    assert ground.touched(speck) == {P07: 0.0}
