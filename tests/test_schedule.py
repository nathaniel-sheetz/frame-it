from datetime import date, datetime, time, timedelta

import pytest

from app.library import Library
from app.playlists import Playlists
from app.schedule import Schedule

from .test_playlists import picture

SIX = time(18)
# A Tuesday.
NOON = datetime(2026, 12, 22, 12)


class WallClock:
    """The time of day, as set by the test."""

    def __init__(self, now=NOON):
        self.now = now

    def __call__(self):
        return self.now


@pytest.fixture
def library(tmp_path):
    return Library(tmp_path / 'library')


@pytest.fixture
def playlists(library):
    return Playlists(library)


@pytest.fixture
def wall():
    return WallClock()


@pytest.fixture
def schedule(library, playlists, wall):
    return Schedule(library, now=wall)


@pytest.fixture
def evening(playlists):
    return playlists.create('Evening')['id']


def due(schedule):
    found = schedule.due()
    return found and (found['id'], found['at'])


class TestRepeating:
    def test_it_falls_due_at_its_time_and_not_before(self, schedule, wall, evening):
        nightly = schedule.add(SIX, playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 17, 59, 59)
        assert due(schedule) is None
        wall.now = datetime(2026, 12, 22, 18)
        assert due(schedule) == (nightly, wall.now)

    def test_once_done_it_waits_for_the_next_day(self, schedule, wall, evening):
        nightly = schedule.add(SIX, playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 18, 0, 10)
        schedule.settle(schedule.due()['at'])
        assert due(schedule) is None
        assert schedule.all()[0]['next'] == datetime(2026, 12, 23, 18)
        wall.now = datetime(2026, 12, 23, 18, 0, 5)
        assert due(schedule) == (nightly, datetime(2026, 12, 23, 18))

    def test_one_made_after_todays_time_waits_for_tomorrow(self, schedule, wall, evening):
        wall.now = datetime(2026, 12, 22, 20)
        schedule.add(SIX, playlist_id=evening)
        assert due(schedule) is None
        assert schedule.all()[0]['next'] == datetime(2026, 12, 23, 18)

    def test_only_on_its_days(self, schedule, wall, evening):
        schedule.add(SIX, days=[5, 6], playlist_id=evening)
        assert schedule.all()[0]['next'] == datetime(2026, 12, 26, 18)
        fired = []
        for day in range(14):
            wall.now = datetime(2026, 12, 22, 18, 1) + timedelta(days=day)
            if found := schedule.due():
                fired.append(found['at'].weekday())
                schedule.settle(found['at'])
        assert fired == [5, 6, 5, 6]

    def test_one_day_a_week_comes_round_a_week_later(self, schedule, wall, evening):
        schedule.add(SIX, days=[1], playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 18)
        schedule.settle()
        assert schedule.all()[0]['next'] == datetime(2026, 12, 29, 18)

    def test_a_day_is_needed(self, schedule, evening):
        with pytest.raises(ValueError):
            schedule.add(SIX, days=[], playlist_id=evening)
        assert schedule.all() == []


class TestOnce:
    def test_it_goes_when_it_is_done(self, schedule, wall, evening):
        once = schedule.add(SIX, on=date(2026, 12, 24), playlist_id=evening)
        assert schedule.all()[0]['next'] == datetime(2026, 12, 24, 18)
        wall.now = datetime(2026, 12, 24, 18)
        assert due(schedule) == (once, wall.now)
        schedule.settle(wall.now)
        assert schedule.all() == []

    def test_a_time_that_has_passed_is_refused(self, schedule, evening):
        with pytest.raises(ValueError):
            schedule.add(time(12), on=NOON.date(), playlist_id=evening)
        assert schedule.all() == []

    def test_one_added_as_its_time_comes_still_happens(self, schedule, wall, evening):
        six = datetime(2026, 12, 22, 18)
        times = iter([six - timedelta(milliseconds=1), six + timedelta(milliseconds=1)])
        schedule.now = lambda: next(times)
        once = schedule.add(SIX, on=NOON.date(), playlist_id=evening)
        schedule.now = wall
        wall.now = six + timedelta(seconds=1)
        assert due(schedule) == (once, six)


class TestSeveral:
    def test_of_those_missed_only_the_latest_is_done(self, schedule, wall, evening):
        morning = schedule.add(time(8), playlist_id=evening)
        schedule.add(SIX, playlist_id=evening)
        schedule.add(time(20), on=NOON.date(), playlist_id=evening)
        # Three days without the app.
        wall.now = datetime(2026, 12, 25, 9)
        assert due(schedule) == (morning, datetime(2026, 12, 25, 8))
        schedule.settle(schedule.due()['at'])
        assert due(schedule) is None
        assert len(schedule.all()) == 2

    def test_of_two_at_the_same_time_the_one_added_last_wins(self, schedule, wall, evening):
        schedule.add(SIX, playlist_id=evening)
        special = schedule.add(SIX, on=NOON.date(), playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 18)
        assert schedule.due()['id'] == special
        schedule.settle(wall.now)
        assert due(schedule) is None

    def test_settling_one_leaves_a_later_one_to_be_done(self, schedule, wall, evening):
        schedule.add(SIX, playlist_id=evening)
        later = schedule.add(time(18, 1), playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 18, 1)
        schedule.settle(datetime(2026, 12, 22, 18))
        assert schedule.due()['id'] == later

    def test_the_soonest_is_listed_first(self, schedule, evening):
        schedule.add(time(8), playlist_id=evening)
        schedule.add(SIX, playlist_id=evening)
        assert [switch['time'] for switch in schedule.all()] == [SIX, time(8)]


class TestKeeping:
    def test_a_changed_switch_counts_from_the_change(self, schedule, wall, evening):
        nightly = schedule.add(SIX, playlist_id=evening, change=3600)
        wall.now = datetime(2026, 12, 22, 17)
        assert schedule.replace(nightly, time(16), days=[0, 1], playlist_id=evening)
        assert due(schedule) is None
        [changed] = schedule.all()
        assert (changed['id'], changed['time'], changed['days'], changed['change']) == (nightly, time(16), [0, 1], 0)

    def test_a_switch_that_is_not_there(self, schedule, evening):
        assert schedule.replace(9, SIX, playlist_id=evening) is False
        assert schedule.delete(9) is False

    def test_it_survives_a_restart(self, library, schedule, wall, evening):
        nightly = schedule.add(SIX, playlist_id=evening)
        wall.now = datetime(2026, 12, 22, 18)
        assert due(Schedule(library, now=wall)) == (nightly, wall.now)

    def test_a_deleted_playlist_or_picture_takes_its_switches_along(self, library, playlists, schedule, evening):
        red = picture(library, 'red')
        schedule.add(SIX, playlist_id=evening)
        schedule.add(SIX, image_id=red)
        playlists.delete(evening)
        assert [switch['image_id'] for switch in schedule.all()] == [red]
        library.delete(red)
        assert schedule.all() == []
