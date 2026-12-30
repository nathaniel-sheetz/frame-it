"""The clock doing what the schedule has come to."""
import random
from datetime import datetime, time, timedelta

import pytest

from app.player import PASS_OVER, RETRY, TICK, Player
from app.schedule import Schedule
from app.tv import Rejected

from .test_player import COLORS, begin, clock, evening, library, playlists, showing, tv, wait  # noqa: F401
from .test_playlists import picture
from .test_schedule import SIX, WallClock


@pytest.fixture
def wall():
    return WallClock()


@pytest.fixture
def schedule(library, playlists, wall):  # noqa: F811
    return Schedule(library, now=wall)


@pytest.fixture
def player(tv, library, playlists, clock, schedule):  # noqa: F811
    return Player(tv, library, playlists, clock=clock, rng=random.Random(4), schedule=schedule)


def reach(player, wall, hour, days=0):
    """Let the wall clock come to this hour, `days` from now, and the playlist clock turn until all is done."""
    wall.now = datetime.combine(wall.now.date() + timedelta(days=days), time(hour))
    for _ in range(12):
        player.tick()


class TestNewPictureEachTime:
    def test_every_night_brings_the_next_picture(self, tv, library, player, schedule, wall, evening):  # noqa: F811
        playlist_id, held = evening
        schedule.add(SIX, playlist_id=playlist_id)
        nights = []
        for night in range(7):
            reach(player, wall, 18, days=min(night, 1))
            nights.append(showing(tv, library))
        assert nights == [held[night % 3] for night in range(7)]
        assert tv.uploads == 3

    def test_every_night_of_a_shuffle_brings_one_not_seen_yet(self, tv, library, playlists, player, schedule, wall):  # noqa: F811
        mixed = playlists.create('Mixed', shuffle=True)['id']
        held = [picture(library, color) for color in COLORS]
        playlists.add(mixed, held)
        schedule.add(SIX, playlist_id=mixed)
        nights = []
        for night in range(12):
            reach(player, wall, 18, days=min(night, 1))
            nights.append(showing(tv, library))
        assert sorted(nights[:6]) == sorted(nights[6:]) == sorted(held)
        assert all(a != b for a, b in zip(nights, nights[1:]))

    @pytest.mark.parametrize('shuffle', [False, True])
    def test_something_else_by_day_and_a_restart_do_not_lose_its_place(
            self, tv, library, playlists, clock, schedule, wall, evening, shuffle):  # noqa: F811
        playlist_id, held = evening
        playlists.edit(playlist_id, shuffle=shuffle)
        other = playlists.create('Daytime')['id']
        playlists.add(other, [picture(library, 'white')])
        schedule.add(SIX, playlist_id=playlist_id)
        schedule.add(time(8), playlist_id=other)
        nights = []
        for night in range(3):
            player = Player(tv, library, playlists, clock=clock, rng=random.Random(night), schedule=schedule)
            reach(player, wall, 18)
            nights.append(showing(tv, library))
            reach(player, wall, 8, days=1)
            assert showing(tv, library) not in held
        assert sorted(nights) == sorted(held)

    def test_it_stays_up_however_long_it_is_on_screen(self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        schedule.add(SIX, playlist_id=playlist_id)
        reach(player, wall, 18)
        wait(player, clock, 1800)
        assert showing(tv, library) == red
        status = player.status()
        assert (status['interval'], status['remaining'], status['counting']) == (None, None, True)
        # Next still works, and holds that one instead.
        player.skip(1)
        wait(player, clock, 600)
        assert showing(tv, library) == green

    def test_the_last_picture_seen_being_taken_out_does_not_start_it_over(
            self, tv, library, playlists, player, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        schedule.add(SIX, playlist_id=playlist_id)
        reach(player, wall, 18)
        reach(player, wall, 18, days=1)
        assert showing(tv, library) == green
        player.stop()
        playlists.remove(playlist_id, green)
        reach(player, wall, 18, days=1)
        assert showing(tv, library) == blue


class TestSwitchingToAPlaylist:
    def test_its_pictures_change_as_often_as_the_switch_says(self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        schedule.add(SIX, playlist_id=playlist_id, change=300)
        reach(player, wall, 18)
        # The playlist's own time is a minute.
        wait(player, clock, 285)
        assert showing(tv, library) == red
        assert (player.status()['interval'], player.status()['remaining']) == (300, 15)
        wait(player, clock, 15)
        assert showing(tv, library) == green

    def test_nothing_is_said_to_be_up_until_its_pictures_are_sent(
            self, library, player, playlists, schedule, wall, evening):  # noqa: F811
        playlist_id, _ = evening
        begin(player, playlist_id)
        playlists.add(playlist_id, [picture(library, color) for color in ('white', 'black')])
        schedule.add(SIX, playlist_id=playlist_id)
        wall.now = datetime.combine(wall.now.date(), SIX)
        player.tick()
        assert player.status()['state'] == 'sending'
        assert (player.status()['current'], player.status()['next']) == (None, None)

    def test_it_takes_over_from_another_even_if_paused(self, tv, library, playlists, player, schedule, wall, evening):  # noqa: F811
        other = playlists.create('Daytime')['id']
        white = picture(library, 'white')
        playlists.add(other, [white])
        begin(player, evening[0])
        player.pause(True)
        schedule.add(SIX, playlist_id=other)
        reach(player, wall, 18)
        assert showing(tv, library) == white
        assert player.status()['paused'] is False

    def test_an_empty_playlist_leaves_what_is_up(self, tv, library, playlists, player, schedule, wall, evening):  # noqa: F811
        begin(player, evening[0])
        schedule.add(SIX, playlist_id=playlists.create('Empty')['id'])
        reach(player, wall, 18)
        assert showing(tv, library) == evening[1][0]
        assert schedule.due() is None

    def test_a_picture_chosen_while_it_waits_for_the_tv_is_kept(self, tv, library, player, schedule, wall, evening):  # noqa: F811
        schedule.add(SIX, playlist_id=evening[0])
        tv.unavailable = True
        reach(player, wall, 18)
        tv.unavailable = False
        outside = tv.upload(b'jpeg')
        tv.select(outside)
        player.chosen(outside, True)
        reach(player, wall, 21)
        assert tv.current == outside
        assert player.ended == 'Evening stopped because another picture was chosen.'

    def test_one_of_its_own_chosen_while_it_is_sending_is_carried_on_from(
            self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        library.record_sent(green, tv.upload(b'jpeg'))
        schedule.add(SIX, playlist_id=playlist_id, change=300)
        wall.now = datetime.combine(wall.now.date(), SIX)
        player.tick()
        tv.select('MY_F0001')
        player.chosen('MY_F0001', True)
        wait(player, clock, 285)
        assert showing(tv, library) == green
        wait(player, clock, 15)
        assert showing(tv, library) == blue

    def test_play_by_hand_starts_from_the_beginning_at_its_own_time(self, tv, library, player, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        schedule.add(SIX, playlist_id=playlist_id)
        reach(player, wall, 18)
        reach(player, wall, 18, days=1)
        assert showing(tv, library) == green
        begin(player, playlist_id)
        assert showing(tv, library) == red
        assert player.status()['interval'] == 60


class TestSwitchingToAPicture:
    def test_it_goes_up_and_the_playlist_stops(self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        begin(player, evening[0])
        white = picture(library, 'white')
        schedule.add(SIX, image_id=white)
        reach(player, wall, 18)
        assert showing(tv, library) == white
        assert (player.status(), player.ended) == (None, None)
        assert library.get(white)['last_shown_at']
        wait(player, clock, 300)
        assert showing(tv, library) == white
        assert tv.uploads == 4

    def test_while_the_tv_is_in_use_it_is_selected_without_showing(self, tv, library, player, schedule, wall):  # noqa: F811
        white = picture(library, 'white')
        schedule.add(SIX, image_id=white)
        tv.art_mode = False
        reach(player, wall, 18)
        assert showing(tv, library) == white
        assert library.get(white)['last_shown_at'] is None

    def test_it_waits_for_a_tv_that_cannot_be_reached(self, tv, library, player, schedule, wall):  # noqa: F811
        white = picture(library, 'white')
        switch = schedule.add(SIX, image_id=white)
        tv.unavailable = True
        reach(player, wall, 18)
        assert player.tick() == RETRY
        assert player.late == {'id': switch, 'why': 'Could not reach the TV.'}
        tv.unavailable = False
        reach(player, wall, 21)
        assert showing(tv, library) == white
        assert player.late is None

    def test_a_choice_by_hand_in_the_meantime_is_kept(self, tv, library, player, schedule, wall):  # noqa: F811
        schedule.add(SIX, image_id=picture(library, 'white'))
        tv.unavailable = True
        reach(player, wall, 18)
        tv.unavailable = False
        chosen = tv.upload(b'jpeg')
        tv.select(chosen)
        player.chosen(chosen, True)
        reach(player, wall, 21)
        assert tv.current == chosen
        assert player.late is None
        reach(player, wall, 18, days=1)
        assert tv.current != chosen

    def test_playing_by_hand_in_the_meantime_is_kept(self, tv, library, player, schedule, wall, evening):  # noqa: F811
        schedule.add(SIX, image_id=picture(library, 'white'))
        tv.unavailable = True
        reach(player, wall, 18)
        tv.unavailable = False
        begin(player, evening[0])
        reach(player, wall, 21)
        assert showing(tv, library) == evening[1][0]

    def test_one_the_tv_will_not_take_does_not_stop_the_playlist(self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        begin(player, playlist_id)
        white = picture(library, 'white')
        schedule.add(SIX, image_id=white)
        tv.confirms_upload = False
        reach(player, wall, 18)
        assert player.late['why'] == 'The TV did not confirm the upload.'
        wait(player, clock, 60)
        assert showing(tv, library) == green
        tv.confirms_upload = True
        wait(player, clock, PASS_OVER)
        assert showing(tv, library) == white

    def test_time_spent_waiting_for_the_tv_is_not_counted_as_time_on_screen(
            self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        begin(player, playlist_id)
        switch = schedule.add(SIX, image_id=picture(library, 'white'))
        wait(player, clock, 15)
        tv.unavailable = True
        wall.now = datetime.combine(wall.now.date(), SIX)
        wait(player, clock, 3000)
        status = player.status()
        assert (status['counting'], status['remaining']) == (False, 45)
        assert status['problem'] == 'Could not reach the TV.'
        schedule.delete(switch)
        tv.unavailable = False
        wait(player, clock, 45)
        assert showing(tv, library) == red
        assert player.status()['problem'] is None
        wait(player, clock, 15)
        assert showing(tv, library) == green

    def test_one_the_tv_has_but_will_not_select_does_not_stop_the_playlist(
            self, tv, library, player, clock, schedule, wall, evening, monkeypatch):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        begin(player, playlist_id)
        white = picture(library, 'white')
        refused = tv.upload(b'jpeg')
        library.record_sent(white, refused)
        select, tries = tv.select, []

        def picky(content_id):
            if content_id == refused:
                tries.append(content_id)
                raise Rejected('The TV rejected the request.')
            return select(content_id)

        monkeypatch.setattr(tv, 'select', picky)
        switch = schedule.add(SIX, image_id=white)
        reach(player, wall, 18)
        assert player.late == {'id': switch, 'why': 'The TV rejected the request.'}
        wait(player, clock, 60)
        assert showing(tv, library) == green
        assert len(tries) == 1
        monkeypatch.setattr(tv, 'select', select)
        wait(player, clock, PASS_OVER)
        assert showing(tv, library) == white
        assert player.late is None

    def test_one_the_playlist_was_refused_already_says_why_it_waits(
            self, tv, library, playlists, player, schedule, wall, evening):  # noqa: F811
        playlist_id, _ = evening
        begin(player, playlist_id)
        white = picture(library, 'white')
        playlists.add(playlist_id, [white])
        tv.confirms_upload = False
        player.tick()
        switch = schedule.add(SIX, image_id=white)
        assert player.late is None
        reach(player, wall, 18)
        assert player.late == {'id': switch, 'why': 'The TV did not confirm the upload.'}

    def test_one_whose_file_is_missing_does_not_stop_the_playlist(self, tv, library, player, clock, schedule, wall, evening):  # noqa: F811
        playlist_id, (red, green, blue) = evening
        begin(player, playlist_id)
        white = picture(library, 'white')
        library.path(library.get(white)['file']).unlink()
        schedule.add(SIX, image_id=white)
        reach(player, wall, 18)
        assert 'could not be read' in player.late['why']
        wait(player, clock, 60)
        assert showing(tv, library) == green


def test_with_nothing_due_and_nothing_playing_the_tv_is_not_asked(tv, player, schedule, evening):  # noqa: F811
    schedule.add(SIX, playlist_id=evening[0])
    tv.unavailable = True
    assert player.tick() == TICK
    assert player.late is None
