from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import editor_routes, library_routes, playlist_routes, schedule_routes
from app.player import Player
from app.playlists import Playlists
from app.schedule import Schedule

from .test_library_api import original
from .test_player import clock, library, tv  # noqa: F401
from .test_playlist_api import playlist, results
from .test_schedule import WallClock


@pytest.fixture
def wall():
    return WallClock()


@pytest.fixture
def player(tv, library, clock, wall):  # noqa: F811
    playlists = Playlists(library)
    return Player(tv, library, playlists, clock=clock, schedule=Schedule(library, now=wall))


@pytest.fixture
def client(tv, library, player, tmp_path):  # noqa: F811
    app = FastAPI()
    app.include_router(editor_routes.create_router(tv, library, tmp_path / 'processed'))
    app.include_router(library_routes.create_router(tv, library, player))
    app.include_router(playlist_routes.create_router(player, player.playlists, library))
    app.include_router(schedule_routes.create_router(player, player.schedule, player.playlists, library))
    return TestClient(app)


def items(client):
    return client.get('/api/schedule').json()['items']


def test_nothing_scheduled_yet(client):
    assert client.get('/api/schedule').json() == {'now': '2026-12-22T12:00', 'items': []}


def test_a_nightly_switch_to_a_playlist(client):
    evening = playlist(client)
    resp = client.post('/api/schedule', json={'time': '18:00', 'playlist': evening})
    assert resp.status_code == 200
    assert resp.json()['items'] == items(client) == [{
        'id': 1, 'time': '18:00', 'days': [0, 1, 2, 3, 4, 5, 6], 'date': None,
        'playlist': {'id': evening, 'name': 'Evening', 'total': 0}, 'picture': None,
        'change': 0, 'next': '2026-12-22T18:00', 'late': None,
    }]


def test_a_single_switch_to_a_picture(client):
    [picture] = results(client, 1)
    client.post('/api/schedule', json={'time': '09:30', 'date': '2026-12-25', 'picture': picture})
    [switch] = items(client)
    assert (switch['days'], switch['date'], switch['next']) == (None, '2026-12-25', '2026-12-25T09:30')
    assert switch['picture'] == {'id': picture, 'name': 'picture0_4k.jpg'}
    assert (switch['playlist'], switch['change']) == (None, None)


def test_an_original_goes_in_as_its_fit(client, library):  # noqa: F811
    source = original(client, 3840, 2160)
    client.post('/api/schedule', json={'time': '18:00', 'picture': source})
    [switch] = items(client)
    assert switch['picture']['id'] != source
    assert library.get(switch['picture']['id'])['kind'] == 'result'


def test_a_building_block_is_refused(client):
    source = original(client, 800, 600)
    resp = client.post('/api/schedule', json={'time': '18:00', 'picture': source})
    assert resp.status_code == 400
    assert 'building block' in resp.json()['detail']
    assert items(client) == []


@pytest.mark.parametrize('body, status', [
    ({}, 400),
    ({'playlist': 1, 'picture': 'a' * 32}, 400),
    ({'playlist': 9}, 404),
    ({'picture': 'a' * 32}, 404),
    ({'picture': '../secret'}, 404),
    ({'playlist': 1, 'days': []}, 400),
    ({'playlist': 1, 'days': [7]}, 422),
    ({'playlist': 1, 'date': '2026-12-21'}, 400),
    ({'playlist': 1, 'change': 59}, 422),
    ({'playlist': 1, 'time': '25:00'}, 422),
])
def test_a_switch_that_cannot_be_made(client, body, status):
    playlist(client)
    assert client.post('/api/schedule', json={'time': '11:00', **body}).status_code == status
    assert items(client) == []


def test_a_refused_switch_keeps_no_fit_of_its_picture(client, library):  # noqa: F811
    source = original(client, 3840, 2160)
    body = {'time': '11:00', 'date': '2026-12-22', 'picture': source}
    assert client.post('/api/schedule', json=body).status_code == 400
    assert [image['id'] for image in library.list()] == [source]


def test_changing_one_that_has_gone_keeps_no_fit_of_its_picture(client, library):  # noqa: F811
    source = original(client, 3840, 2160)
    assert client.put('/api/schedule/1', json={'time': '18:00', 'picture': source}).status_code == 404
    assert [image['id'] for image in library.list()] == [source]


def test_an_id_too_large_for_the_database_is_refused(client):
    evening, huge = playlist(client), 10 ** 20
    assert client.post('/api/schedule', json={'time': '18:00', 'playlist': huge}).status_code == 422
    assert client.put(f'/api/schedule/{huge}', json={'time': '18:00', 'playlist': evening}).status_code == 422
    assert client.delete(f'/api/schedule/{huge}').status_code == 422
    assert items(client) == []


def test_changing_and_deleting(client):
    evening = playlist(client)
    client.post('/api/schedule', json={'time': '18:00', 'playlist': evening})
    resp = client.put('/api/schedule/1', json={'time': '19:15', 'days': [6, 5], 'playlist': evening, 'change': 3600})
    [switch] = resp.json()['items']
    assert (switch['id'], switch['time'], switch['days'], switch['change']) == (1, '19:15', [5, 6], 3600)
    assert client.delete('/api/schedule/1').json()['items'] == []
    assert client.delete('/api/schedule/1').status_code == 404
    assert client.put('/api/schedule/1', json={'time': '19:15', 'playlist': evening}).status_code == 404


def test_one_waiting_for_the_tv_says_why(client, tv, player, wall):  # noqa: F811
    [picture] = results(client, 1)
    client.post('/api/schedule', json={'time': '18:00', 'date': '2026-12-22', 'picture': picture})
    wall.now = datetime(2026, 12, 22, 18)
    tv.unavailable = True
    player.tick()
    [switch] = items(client)
    assert (switch['next'], switch['late']) == (None, 'Could not reach the TV.')
    tv.unavailable = False
    player.tick()
    assert items(client) == []
