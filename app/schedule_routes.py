"""HTTP API for the schedule: when the TV switches by itself, and to what."""
import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, Field

from .playlist_routes import Interval, playable
from .schedule import EVERY_DAY, HOLD

# The largest id the database can look up.
MAX_ID = 2**63 - 1
SwitchId = Annotated[int, Path(ge=1, le=MAX_ID)]


class Switch(BaseModel):
    time: dt.time
    # Days of the week, Monday 0. Left aside when there is a date, for a switch that happens once.
    days: Annotated[list[Annotated[int, Field(ge=0, le=6)]], Field(max_length=7)] = list(EVERY_DAY)
    date: dt.date | None = None
    # One or the other.
    playlist: Annotated[int, Field(ge=1, le=MAX_ID)] | None = None
    picture: str | None = None
    # Seconds each picture of the playlist stays up, or 0 for one new picture each time.
    change: Literal[0] | Interval = HOLD


def create_router(player, schedule, playlists, library) -> APIRouter:
    router = APIRouter(prefix="/api/schedule")

    def describe(switch: dict) -> dict:
        playlist = playlists.get(switch["playlist_id"]) if switch["playlist_id"] is not None else None
        picture = library.get(switch["image_id"]) if switch["image_id"] else None
        late = player.late
        return {
            "id": switch["id"],
            "time": switch["time"].isoformat("minutes"),
            "days": switch["days"],
            "date": switch["date"],
            "playlist": {"id": playlist["id"], "name": playlist["name"], "total": len(playlist["pictures"])}
            if playlist else None,
            "picture": {"id": picture["id"], "name": picture["name"]} if picture else None,
            "change": switch["change"],
            "next": switch["next"].isoformat(timespec="minutes") if switch["next"] else None,
            # Why it has not happened yet, when its time has come and the TV could not do it.
            "late": late["why"] if late and late["id"] == switch["id"] else None,
        }

    def listing() -> dict:
        # The times are this computer's, which need not be in the time zone of whoever is looking.
        return {"now": schedule.now().isoformat(timespec="minutes"), "items": [describe(switch) for switch in schedule.all()]}

    def save(req: Switch, store) -> dict:
        """Check what was asked for and hand it to `store`, which adds a switch or changes one."""
        if (req.playlist is None) == (req.picture is None):
            raise HTTPException(400, "Choose a playlist or a picture.")
        when = {"at": req.time.replace(second=0, microsecond=0, tzinfo=None), "days": req.days, "on": req.date}
        try:
            # Checked before the picture, so a refused switch leaves no fitted copy behind.
            schedule.check(**when)
            image_id = None
            if req.playlist is not None:
                if not playlists.get(req.playlist):
                    raise HTTPException(404, "No such playlist.")
            else:
                ready, refused = playable(library, [req.picture])
                if refused:
                    raise HTTPException(400, f"{refused[0]} is a building block. Edit it to suit the screen first.")
                image_id = ready[0]
            done = store(**when, playlist_id=req.playlist, image_id=image_id, change=req.change)
        except ValueError as e:
            raise HTTPException(400, str(e))
        if not done:
            raise HTTPException(404, "No such switch.")
        return listing()

    @router.get("")
    def switches():
        return listing()

    @router.post("")
    def add(req: Switch):
        return save(req, schedule.add)

    @router.put("/{switch_id}")
    def replace(switch_id: SwitchId, req: Switch):
        # Checked before the picture, like the time: a switch that has gone leaves no fitted copy behind.
        if not any(switch["id"] == switch_id for switch in schedule.all()):
            raise HTTPException(404, "No such switch.")
        return save(req, lambda **values: schedule.replace(switch_id, **values))

    @router.delete("/{switch_id}")
    def delete(switch_id: SwitchId):
        if not schedule.delete(switch_id):
            raise HTTPException(404, "No such switch.")
        return listing()

    return router
