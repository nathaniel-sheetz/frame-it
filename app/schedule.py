"""The schedule: times at which the TV switches to a picture or a playlist by itself.

A switch is a moment, not a stretch of time: what it puts up stays until the
next switch or a choice made by hand. Kept in the library's database, so a
deleted picture or playlist takes its switches with it. Nothing here talks to
the TV. Times are this computer's local time, without a time zone.
"""
from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from .library import Library

# Instead of a length of time: one new picture at each switch, held until the next.
HOLD = 0
EVERY_DAY = tuple(range(7))

_SCHEMA = """
CREATE TABLE IF NOT EXISTS switches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    time TEXT NOT NULL,
    days TEXT,
    date TEXT,
    playlist_id INTEGER REFERENCES playlists(id) ON DELETE CASCADE,
    image_id TEXT REFERENCES images(id) ON DELETE CASCADE,
    change INTEGER,
    handled TEXT NOT NULL,
    CHECK ((days IS NULL) != (date IS NULL)),
    CHECK ((playlist_id IS NULL) != (image_id IS NULL))
);
"""


def _last(switch: dict, now: datetime) -> datetime | None:
    """The latest time this switch fell at, up to and including `now`."""
    if switch["date"]:
        at = datetime.combine(switch["date"], switch["time"])
        return at if at <= now else None
    for back in range(8):
        at = datetime.combine(now.date() - timedelta(days=back), switch["time"])
        if at <= now and at.weekday() in switch["days"]:
            return at
    return None


def _next(switch: dict, now: datetime) -> datetime | None:
    """The first time this switch falls at after `now`."""
    if switch["date"]:
        at = datetime.combine(switch["date"], switch["time"])
        return at if at > now else None
    for ahead in range(8):
        at = datetime.combine(now.date() + timedelta(days=ahead), switch["time"])
        if at > now and at.weekday() in switch["days"]:
            return at
    return None


def _read(row) -> dict:
    return {
        "id": row["id"],
        "time": time.fromisoformat(row["time"]),
        # Monday is 0. None for a switch that happens once.
        "days": [int(day) for day in row["days"]] if row["days"] is not None else None,
        "date": date.fromisoformat(row["date"]) if row["date"] else None,
        "playlist_id": row["playlist_id"],
        "image_id": row["image_id"],
        # Seconds each picture of the playlist stays up, or HOLD. None for a single picture.
        "change": row["change"],
        # Everything up to here has been done, or was before the switch was made.
        "handled": datetime.fromisoformat(row["handled"]),
    }


class Schedule:
    def __init__(self, library: Library, now: Callable[[], datetime] = datetime.now):
        # The same database as the pictures and playlists, opened the same way.
        self._db = library._db
        self.now = now
        with self._db() as db:
            db.executescript(_SCHEMA)

    def check(self, at: time, days=EVERY_DAY, on: date | None = None, now: datetime | None = None) -> None:
        """Raise ValueError, in words for the page, if a switch would never happen."""
        if on and datetime.combine(on, at) <= (now or self.now()):
            raise ValueError("That time has already passed.")
        if not on and not days:
            raise ValueError("Choose at least one day.")

    def _values(self, at: time, days, on: date | None, playlist_id, image_id, change) -> dict:
        # Read once: a switch checked just before its time and marked just after it would never happen.
        now = self.now()
        self.check(at, days, on, now)
        return {
            "time": at.isoformat("minutes"),
            "days": None if on else "".join(str(day) for day in sorted(set(days))),
            "date": on.isoformat() if on else None,
            "playlist_id": playlist_id,
            "image_id": image_id,
            "change": change if playlist_id is not None else None,
            # A switch made after today's time waits for the next one.
            "handled": now.isoformat(),
        }

    def add(self, at: time, days=EVERY_DAY, on: date | None = None, playlist_id: int | None = None,
            image_id: str | None = None, change: int = HOLD) -> int:
        """Add a switch, on these days of the week or once on the date `on`. Returns its id."""
        values = self._values(at, days, on, playlist_id, image_id, change)
        with self._db() as db:
            return db.execute(
                f"INSERT INTO switches ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})",
                list(values.values())).lastrowid

    def replace(self, switch_id: int, at: time, days=EVERY_DAY, on: date | None = None,
                playlist_id: int | None = None, image_id: str | None = None, change: int = HOLD) -> bool:
        """Set everything about a switch anew. False if there is no such switch."""
        values = self._values(at, days, on, playlist_id, image_id, change)
        with self._db() as db:
            return db.execute(f"UPDATE switches SET {', '.join(f'{column} = ?' for column in values)} WHERE id = ?",
                              (*values.values(), switch_id)).rowcount > 0

    def delete(self, switch_id: int) -> bool:
        with self._db() as db:
            return db.execute("DELETE FROM switches WHERE id = ?", (switch_id,)).rowcount > 0

    def all(self) -> list[dict]:
        """Every switch with the time it is `next` due, soonest first. An overdue one has none, or its next."""
        now = self.now()
        with self._db() as db:
            switches = [_read(row) for row in db.execute("SELECT * FROM switches ORDER BY id")]
        for switch in switches:
            switch["next"] = _next(switch, now)
        return sorted(switches, key=lambda switch: switch["next"] or now)

    def due(self) -> dict | None:
        """The switch to do now, with the time `at` which it fell.

        After a stretch in which nothing could be done, only the latest one
        missed still matters. Of two at the same time, the one added last wins.
        """
        now = self.now()
        with self._db() as db:
            switches = [_read(row) for row in db.execute("SELECT * FROM switches")]
        missed = [{**switch, "at": at} for switch in switches
                  if (at := _last(switch, now)) and at > switch["handled"]]
        return max(missed, key=lambda switch: (switch["at"], switch["id"]), default=None)

    def settle(self, until: datetime | None = None) -> None:
        """Nothing that fell up to `until` is still to be done. Without it, up to now.

        A switch that happens once is finished then, and goes.
        """
        until = until or self.now()
        with self._db() as db:
            for switch in [_read(row) for row in db.execute("SELECT * FROM switches")]:
                at = _last(switch, until)
                if not at or at <= switch["handled"]:
                    continue
                if switch["date"]:
                    db.execute("DELETE FROM switches WHERE id = ?", (switch["id"],))
                else:
                    db.execute("UPDATE switches SET handled = ? WHERE id = ?", (at.isoformat(), switch["id"]))
