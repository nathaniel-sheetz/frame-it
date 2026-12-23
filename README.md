# Frame TV Art

A small web app for managing the "My Photos" artwork on a Samsung Frame TV from
any browser on the same network.

- **Gallery** (`/`): see what is on the TV, set the current art, and remove
  pictures. Add a picture (JPEG, PNG, WEBP or BMP) from a file or a link, then
  choose: **Send to TV** with an automatic centre crop, or **Custom fit** to
  open it in the editor.
- **Editor** (`/editor`): crop a library picture for the Frame's 3840×2160
  panel, review the result, and send it to the TV or save it. See
  [Editor](#editor) below.
- **Library** (`/library`): every picture you have brought in, and every result
  you sent to the TV or saved. Send a picture again, take it off the TV without
  losing it, or open any picture in the editor. Drop pictures or links here to
  keep them without sending them anywhere.
- **Playlists** (`/playlists`): put library pictures in an order and have the
  TV change from one to the next on a timer.
- **Schedule** (`/schedule`): have the TV switch to a picture or a playlist at
  set times, every night or just once.

## Editor

The editor works on pictures already in the library. It opens from **Edit** on a
library card, from **Custom fit** in the gallery, or at `/editor` on its own,
which offers the library to pick from.

- **Layout.** **Fill the screen** crops to 16:9. **Whole picture with bars**
  crops freely and fills the rest with black. **Pair with another** puts a
  second picture beside the first. A picture narrower than square opens ready to
  be paired.
- **The second picture** is chosen from the library. The pictures listed first
  lose the least when cropped to the space the first picture leaves, and each
  shows how much of it is kept. A picture can also be added there from a file or
  a link.
- **Editing a result again.** **Edit** on a result opens its originals with
  the crops, layout and gap it was made with. Saving or sending makes a new
  result; the old one stays in the library.
- **Several at once.** In the library, **Select** some pictures, then **Edit
  one by one**. The editor shows the batch as a strip with **Back** and
  **Skip**, and opens the next one after each save or send. When pairing,
  pictures from the batch are offered first, and a picture used as the second
  of a pair counts as done.

## Library

The library keeps pictures on the computer running the app, in `data/library/`
(a database, the pictures, and two sizes of preview). The folder is set by
`[library] path` in `config.toml`. Nothing in it is deleted automatically.

- **Originals** are kept as soon as they are uploaded or fetched. The same file
  a second time is the same entry. The box at the top of the library page takes
  several at once: choose or drop picture files, drop links, or paste one link.
  A drop that holds files and links adds the files.
- **Results** (the JPEGs made for the TV) are kept when they are sent, or with
  **Save to library** in the editor. Each remembers its originals and crop
  settings. Results that were processed but neither sent nor saved are removed
  after 24 hours.

Each picture carries one of these labels:

| Label | Meaning |
| --- | --- |
| On TV | A result with a copy on the TV now |
| Ready | A result that is not on the TV, or an original that suits the screen and has not been used yet |
| Building block | Tagged as needing work before it suits the screen |
| Original | An original that suits the screen and has already been made into a picture |

An original is tagged as a building block when it is added if an automatic
16:9 fit would cut off more than 10% of it, or if it would be under 1920 wide
after that fit. The tag can be removed or added by hand on the library page.

Tap a picture on the library page to look at it and to change its details:

- **Name.** The extension stays as it is. Renaming does not rename pictures
  already made from it.
- **Creators** and **subjects**, as many of each as you like. Type one and
  press Enter, or separate several with commas. Ones already in the library
  are offered as you type.
- A result also shows the creators and subjects of the originals it was made
  from, with a dashed outline. Those are changed on the original.

The library page opens on one of four views:

| View | Shows |
| --- | --- |
| All | Every picture |
| On TV + ready | Pictures labelled On TV or Ready |
| Blocks to use | Building blocks nothing on the TV or ready has been made from yet, however many steps on |
| Missing details | Pictures nothing has been made from that have no creator or no subject |

The **Filters** button opens a menu to use instead of a view. Tick any of the
statuses On TV, Ready and Building blocks to show pictures with any of them,
and any of *No creator*, *No subject* and *No children* (nothing has been made
from it) to show only pictures with all of those. Choosing a view clears the
menu, and clearing the menu goes back to All. A result counts as having
the creators and subjects of the originals it was made from. The view and the
menu are kept in the address, so a reload or a bookmark comes back to them.

The box beside the views finds pictures by name, creator or subject.

Removing a picture from the TV, here or with the TV's remote, leaves it in the
library. Pictures that were on the TV before the library existed show in the
gallery as "Not in library": the TV only hands back small thumbnails, so they
cannot be copied in.

The library is not backed up by the app. Copy the folder somewhere else if the
crop work matters to you.

Links are downloaded by the server, so it only follows `http` and `https`
addresses on the public internet (not this computer or the home network), and
gives up on anything over 50 MB or slower than 30 seconds.

## Playlists

A playlist is a set of library pictures, an order, and how long each one stays
up. The app keeps the clock, not the TV's own slideshow, so a playlist only
runs while the app is running and can reach the TV. Where a playlist has got to
is kept in the library's database and survives a restart.

- **Making one.** Name it on the playlists page, then **Add pictures from the
  library**: that opens the library with **Select** switched on, where a tap
  selects a picture. The editor's review step can also put a result
  in a playlist as it is sent or saved.
- **What can go in.** A result goes in as it is. An original goes in as its
  automatic 16:9 fit, which is kept in the library like any other result. A
  building block is refused until it has been edited.
- **Playing.** Pressing **Play** sends the pictures the TV does not have yet,
  one at a time, and starts once they are all there. One playlist plays at a
  time; playing another takes over.
- **How long.** One time for the whole playlist: 5, 10, 15 or 30 minutes, 1, 2,
  4, 8 or 24 hours, or a custom time from 1 minute to 30 days. Only time on
  screen in Art Mode counts. While the TV is being watched, is off, or cannot
  be reached, the clock stands still and the picture keeps the time it has left.
- **Order.** Drag the pictures or use the arrows, also while it plays: the
  picture that is up stays, and the new order applies from the next change.
  **Shuffle** plays every picture once in a random order, then shuffles again.
- **Changes while it plays.** A picture added to the playlist is sent to the TV
  straight away. So is one whose copy was removed from the TV: to keep a
  picture off the TV, take it out of the playlist. Taking out the picture that
  is up moves on to the next. A picture the TV will not take, when its storage
  is full for example, is left out for ten minutes and then tried again, and the
  rest keep playing.
- **Choosing a picture by hand.** If it is one of the playlist's, the playlist
  carries on from it. If it is anything else, the playlist stops. A choice made
  on this app's pages is acted on at once; one made with the remote or the
  phone app is noticed within about half a minute.
- **Stopping.** The pictures stay on the TV unless the box to take them off is
  ticked first. They stay in the library either way.

The strip under the header of the gallery, library, playlists and schedule pages shows
the playlist that is running: the picture that is up, the next one, the time
left, and **Back**, **Pause**, **Next** and **Stop**.

## Schedule

A switch is a time and what to put on the TV then. What it puts up stays until
the next switch, or until you choose something else. There are no end times: to
have one thing by day and another by night, add two switches.

- **When.** Repeating, on every day or the days you pick, or once on a date.
  Times are those of the computer running the app. A switch that happens once is
  removed when it is done. If two fall at the same time, the one added last wins.
- **What.** One picture, or a playlist. As with playlists, an original goes in
  as its automatic fit, and a building block has to be edited first.
- **How often a playlist changes** is set on the switch, in place of the
  playlist's own time. **One new picture each time** puts up the playlist's next
  picture and keeps it there: with a switch every night at 6, that is a new
  picture every night. Otherwise the picture changes every 5 minutes to 8 hours.
- **Where a playlist starts.** A switch goes on from the last picture the
  playlist put up, in order or shuffled, whatever has been on the TV since.
  Pressing **Play** by hand starts it from the beginning.
- **If it cannot happen on time**, because the app or the TV was out of reach,
  the latest switch missed is done as soon as it can be. Choosing a picture or
  playing a playlist on this app's pages in the meantime cancels it.
- **While the TV is being watched**, a switch selects its picture without
  putting it on screen, so it is there when Art Mode comes back.
- Deleting a playlist or a picture deletes its switches.

A playlist sends the pictures the TV does not have yet before it starts, so the
first switch to a long one takes a while. After that it is a matter of seconds.

Built on [NickWaterton/samsung-tv-ws-api](https://github.com/NickWaterton/samsung-tv-ws-api).
The editor is ported from [image_crop_upscale](https://github.com/nathaniel-sheetz/image_crop_upscale).
Tested against a QN55LS03D (2024), art API 5.0.1.0.

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app
```

Then open `http://<this-computer's-ip>:8090`. The TV's address and the server
port are in `config.toml`.

Each computer pairs with the TV once. The first time the page is opened, the TV
shows an "Allow" prompt for about 30 seconds; accept it and the resulting token
is saved to `tv-token.txt`. If the prompt goes unanswered, the page says so and
reloading it brings the prompt back. To pair again, delete `tv-token.txt`.

## Always-on host (Mac Mini)

The app runs on the Mini as a system daemon: it starts at boot with nobody
logged in, runs as an ordinary user, and is restarted if it stops.

Install, with the checkout at `~/frame_tv` (the app needs Python 3.11 or later;
the system Python is older, so `uv` supplies one):

```sh
cd ~/frame_tv
uv venv --python 3.13
uv pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python -m pytest
```

Install the service. Run this from the checkout as the user the app should run
as; the first command fills that user and path into
`deploy/local.frame-tv.plist`.

```sh
sed -e "s|__USER__|$USER|g" -e "s|__HOME__|$HOME|g" -e "s|__CHECKOUT__|$PWD|g" deploy/local.frame-tv.plist \
  | sudo tee /Library/LaunchDaemons/local.frame-tv.plist > /dev/null
sudo launchctl bootstrap system /Library/LaunchDaemons/local.frame-tv.plist
```

Two one-time approvals follow, in this order:

1. **macOS.** The first time the service tries to reach the TV, macOS shows a
   popup on the Mini's own screen asking whether Python may find devices on the
   local network. Log in at the Mini, open `http://<the-mini>:8090` from any
   device to trigger it, and choose Allow. Until then the page says the TV
   could not be reached (`OSError`). The approval survives restarts and applies
   before anyone logs in.
2. **The TV.** Reload the page with someone at the TV to accept its "Allow"
   prompt, as described under Run.

Then `http://<the-mini>:8090` shows the gallery.

Update to the latest code. Stopping the app is enough to restart it, and needs
no `sudo` because it runs as you:

```sh
cd ~/frame_tv && git pull --ff-only && uv pip install -r requirements.txt
pkill -f "frame_tv/.venv/bin/python -m app"
```

The log is `~/Library/Logs/frame-tv.log`. To remove the service:
`sudo launchctl bootout system/local.frame-tv`, then delete the file from
`/Library/LaunchDaemons`.

## What it will and won't do to the TV

- Only talks to the art channel, apart from opening the remote-control channel
  once to pair. It never sends power or remote-key commands.
- Only lists, sets, and removes pictures in "My Photos". Art Store content is
  not touched.
- If Art Mode is off (someone is watching TV), setting a picture selects it
  without putting it on screen.
- While a playlist runs, it asks the TV every 15 seconds whether Art Mode is on
  and which picture is current. With no playlist running it asks nothing until
  a scheduled switch is due.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/art` | Art Mode state, current picture, list of pictures |
| GET | `/api/art/{id}/thumbnail` | JPEG thumbnail |
| POST | `/api/art` | Upload (`file`, `crop`, `show` form fields) |
| POST | `/api/art/{id}/select` | Set as current art |
| DELETE | `/api/art/{id}` | Remove from the TV |
| POST | `/api/editor/upload` | Upload a source picture to edit (`file` form field, max 50 MB) |
| POST | `/api/editor/fetch` | Download a source picture from a link (`url`); same answer as `upload` |
| GET | `/api/editor/source/{name}` | The uploaded or fetched source |
| POST | `/api/editor/source/{name}/send` | Send a source to the TV with the automatic fit, skipping the editor (`crop`, `show`) |
| POST | `/api/editor/process` | Crop and scale (`filename`, `crop`, `letterbox`, `preset`, `original_filename`) |
| POST | `/api/editor/process-diptych` | Two crops side by side (`filename1/2`, `crop1/2`, `gap_percent`, `preset`, `original_filename1/2`) |
| GET | `/api/editor/result/{name}` | The processed JPEG; add `?download=1&name=...` to download |
| POST | `/api/editor/result/{name}/send` | Send the processed JPEG to the TV unchanged and keep it in the library (`show`, `name`) |
| POST | `/api/editor/result/{name}/save` | Keep the processed JPEG in the library without sending it (`name`) |
| GET | `/api/library` | Every library picture, how many are on the TV, ready or building blocks, and disk use |
| GET | `/api/library/{id}` | One picture, with its crop settings and originals. `from_originals` holds the creators and subjects it takes from them |
| PATCH | `/api/library/{id}` | Change its `name`, `creators` or `subjects`. What is left out stays as it is |
| GET | `/api/library/{id}/thumb`, `/view`, `/file` | Its preview, a larger one (up to 1600 px, made when first asked for), and the picture itself |
| POST | `/api/library/{id}/send` | Send to the TV (`show`). An original is sent with the automatic fit; a result already on the TV is refused |
| POST | `/api/library/{id}/display` | Set a picture that is on the TV as current art |
| POST | `/api/library/{id}/remove-from-tv` | Remove its copy from the TV and keep the picture |
| PUT, DELETE | `/api/library/{id}/tags/building-block` | Add or remove the building block tag |
| DELETE | `/api/library/{id}` | Delete from the library. Refused while the picture is on the TV |
| GET | `/api/playlists` | Every playlist with its pictures in order, and what is playing |
| POST | `/api/playlists` | Make a playlist (`name`, and optionally `interval` in seconds, `shuffle`, `pictures`) |
| GET, PATCH, DELETE | `/api/playlists/{id}` | One playlist. `PATCH` takes `name`, `interval`, `shuffle` or `order` (every picture id, in the new order) |
| POST | `/api/playlists/{id}/pictures` | Add library pictures (`pictures`). The answer names any building blocks it left out |
| DELETE | `/api/playlists/{id}/pictures/{picture}` | Take a picture out of the playlist |
| POST | `/api/playlists/{id}/play` | Send its pictures to the TV and start it, in place of any other |
| GET | `/api/playing` | The playlist that is running: state, current and next picture, seconds left. Does not ask the TV |
| POST | `/api/playing/next`, `/back`, `/pause`, `/resume` | Control the playlist that is running |
| POST | `/api/playing/stop` | Stop it. With `remove`, also take its pictures off the TV |
| GET | `/api/schedule` | Every switch, soonest first, with when it is `next` due. `late` says why one is still waiting for the TV |
| POST | `/api/schedule` | Add a switch: `time` (`18:00`), `days` (0 is Monday; all when left out) or a `date` for once, and a `playlist` or a `picture`. For a playlist, `change` is the seconds each picture stays up, or 0 (the default) for one new picture each time |
| PUT, DELETE | `/api/schedule/{id}` | Set a switch anew, with the same fields, or delete it |

Sources are library pictures, so `upload` and `fetch` add to the library and
`{name}` is the library id plus the file's extension. Processed results are
working files in `data/editor/processed/` until they are sent or saved; ones
older than 24 hours are removed at startup and on each upload or fetch.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

The tests use a fake TV, so they run without one.

## Probe

`scripts/probe.py read` and `scripts/probe.py write` exercise the TV's art API
directly. Run them after a TV firmware update if the app stops working.
