"""The sources, read from the real files in data/."""
import datetime as dt

import pytest

from standing import ground
from standing.evidence import Verdict
from standing.friday import Start
from standing.sources import glad, hansen, sernanp


@pytest.fixture(scope="module")
def alerts(data_dir):
    return glad.GladDaily(data_dir / "gladl_daily.npz")


@pytest.fixture(scope="module")
def reviews(data_dir):
    return sernanp.Reviews(data_dir / "park_service_2026.geojson")


def test_the_park_and_its_start_are_the_first_drafts(data_dir, golden):
    lost = hansen.lost(data_dir / "hansen_loss.npz")
    start = Start.of(sernanp.park(data_dir / "park.geojson"), lost)
    assert start.park.leaf_count() == golden["park"]["squares"] == 74576
    assert ground.line(start.park) == golden["park"]["line"]
    assert len(start.lost) == golden["lost_squares"] == 2339
    assert start.ground.leaf_count() == 74576 - 2339


def test_the_loss_pixels_cover_822_hectares(data_dir):
    assert hansen.lost_hectares(data_dir / "hansen_loss.npz") == pytest.approx(822.0, abs=0.05)


def test_alerts_hold_eighty_daily_maps(alerts):
    assert len(alerts.days) == 80
    assert (alerts.days[0], alerts.days[-1]) == (dt.date(2026, 9, 2), dt.date(2026, 12, 4))
    assert alerts.days == sorted(alerts.days)


def test_alerts_read_the_latest_map_on_or_before_the_day(alerts):
    assert alerts.read(dt.date(2026, 9, 4)).what == "map of 2026-09-02"
    assert alerts.read(dt.date(2026, 9, 11)).what == "map of 2026-09-11"
    assert alerts.read(dt.date(2026, 10, 23)).what == "map of 2026-10-14"


def test_alerts_have_nothing_to_say_before_their_first_map(alerts):
    with pytest.raises(LookupError):
        alerts.read(dt.date(2026, 9, 1))


def test_alerts_never_use_a_later_map(alerts):
    day = dt.date(2026, 10, 23)
    reading = alerts.read(day)
    assert reading.findings
    assert all(f.published <= day for f in reading.findings)
    assert all(f.published == dt.date(2026, 10, 14) for f in reading.findings)


def test_alerts_give_one_finding_per_square_confirmed_if_any_pixel_is(alerts):
    reading = alerts.read(dt.date(2026, 12, 4))
    assert len({f.square for f in reading.findings}) == len(reading.findings)
    for f in reading.findings:
        assert f.source == glad.NAME
        assert f.details["probable_px"] + f.details["confirmed_px"] > 0
        assert (f.verdict is Verdict.CONFIRMED) == (f.details["confirmed_px"] > 0)
        assert isinstance(f.details["image"], dt.date) and f.details["image"].year == 2026
        if f.verdict is Verdict.CONFIRMED:
            assert f.details["image"] <= f.details["first_confirmed"] <= f.published
        else:
            assert f.details["first_confirmed"] is None


def test_there_are_336_reviews_and_37_are_low_confidence(reviews):
    assert len(reviews.records) == 336
    assert sum(not r.high for r in reviews.records) == 37


def test_a_review_is_known_from_the_day_it_was_reviewed(reviews):
    day = dt.date(2026, 10, 2)
    reading = reviews.read(day)
    assert reading.findings
    assert all(f.published <= day for f in reading.findings)
    later = reviews.read(dt.date(2026, 12, 4))
    assert {f.square for f in reading.findings} <= {f.square for f in later.findings}


def test_a_review_gives_one_finding_per_square_and_low_confidence_is_probable(reviews):
    reading = reviews.read(dt.date(2026, 12, 4))
    assert len({f.square for f in reading.findings}) == len(reading.findings)
    for f in reading.findings:
        assert f.source == sernanp.NAME
        assert (f.verdict is Verdict.CONFIRMED) == (f.details["confidence"] == "high")
        assert f.details["hectares"] > 0 and 0 <= f.details["share"] <= 1
