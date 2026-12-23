# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions are four-part: `MAJOR.MINOR.PATCH.MICRO`.

## [0.7.0.0] - 2026-12-22

### Added

- A schedule, at `/schedule`: have the TV switch to a picture or a playlist at a
  set time, on the days of the week you choose or once on a date.
- A switch to a playlist says how often its picture changes. "One new picture
  each time" puts up the playlist's next picture and keeps it, so a nightly
  switch brings a new picture every night.
- A playlist remembers the last picture it put up, and a scheduled switch goes
  on from there. Pressing Play still starts from the beginning.
- A switch missed while the TV or the app was out of reach is done once it is
  back, unless you have chosen something else on the app's pages since.
- A scheduled picture the TV will not take is tried again every ten minutes. A
  playlist that is running carries on until then, and the schedule says why the
  switch has not happened.

## [0.6.2.0] - 2026-11-02

### Fixed

- Creators and subjects are suggested while typing on every browser,
  including Firefox for Android, which never showed the old list. Matching
  names appear under the box to tap, or to pick with the arrow keys and Enter.
- Typing a creator or subject that is already in the library with different
  capitals keeps the existing spelling, so "monet" adds "Monet" rather than a
  second name.
- Picking a suggested name that has a comma in it adds it as one name rather
  than splitting it in two.

## [0.6.1.0] - 2026-11-02

### Fixed

- A thumbnail the TV stops sending no longer holds up every later request.
  The transfer times out, one cut off part way through is asked for again,
  and the photo list still comes back without the thumbnails that never
  arrived.
- A request that finds the TV busy with an earlier one is told to try again
  in a moment, instead of waiting with no end.
- Closing the connection to the TV can fail without leaving every later
  request stuck until the app is restarted.
- A thumbnail header that is not a number is treated as a dropped transfer.
  A missing length, or a port outside 0-65535, is not a server error.
- Displaying a picture just uploaded, when that second step cannot reach
  the TV, is a warning. The picture is already there, so this is not an
  error to retry.

## [0.6.0.0] - 2026-10-24

### Added

- The editor opens pictures already in the library: from Edit on a card, from
  Custom fit in the gallery, or at `/editor`, which offers the library to pick
  from.
- Pair with another picture from the library. The pictures listed first lose
  the least when cropped to the space beside the first, and each shows how much
  of it is kept. A picture can also be added there from a file or a link.
- Edit on a result opens the originals with the crops, layout and gap it was
  made with. Saving or sending makes a new picture; the old one stays.
- In the library, Select some pictures, then Edit one by one. The editor shows
  the batch as a strip with Back and Skip, and opens the next after each save
  or send. Pictures from the batch are offered first when pairing, and a
  picture used as the second of a pair counts as done.

### Changed

- Select on the library is for editing as well as for a playlist. Building
  blocks can be chosen to edit; a playlist still leaves them out.
- A pair is refused when the second crop does not match the space beside the
  first, instead of stretching that picture to fit.

### Fixed

- Sending or saving, then leaving that picture before it finishes, marks the
  picture that was sent and leaves the one now open where it is.
- A gap or first-crop change while the second picture is still loading is the
  shape that picture gets.
- Reloading a finished batch stays on the done screen.
- The done line counts a picture used as the second of a pair. One already
  saved stays counted as made.
- Choosing more than 100 pictures stays on the library and says 100 is the
  most that can be edited at once.
- A result that finishes loading after the next picture opens does not show
  up on that picture.

## [0.5.0.0] - 2026-10-16

### Changed

- The library page's filter buttons are now the views picked most often: All,
  On TV + ready, Blocks to use (building blocks not yet made into anything on
  the TV or ready) and Missing details (pictures nothing has been made from
  that have no creator or no subject).
- The status filters moved to a Filters menu, used instead of a view. More
  than one status can be ticked, along with No creator, No subject and No
  children. Older addresses such as `/library#ready` still open on that
  status. A view, and what is ticked in the menu, are kept in the address.

### Added

- Each library picture says whether it has been worked into something on the
  TV or ready, however many steps on (`worked_into`).

## [0.4.0.0] - 2026-10-14

### Added

- Playlists at `/playlists`: a set of library pictures, an order and one time
  for each picture to stay up, from 1 minute to 30 days. The app keeps the
  clock instead of the TV's slideshow, and only time on screen in Art Mode
  counts. Where a playlist has got to survives a restart.
- Pressing Play sends the pictures the TV does not have yet, then starts. One
  playlist plays at a time. Shuffle plays every picture once before any again.
- The order can be changed, and pictures added or taken out, while a playlist
  plays. Added pictures, and ones whose copy was removed from the TV, are sent
  straight away.
- Choosing one of the playlist's pictures by hand carries on from it; choosing
  anything else stops the playlist. Choices made on this app's pages, including
  sending a picture with "Display now", are acted on at once. Choices made with
  the remote are noticed within about half a minute.
- A strip under the header of the gallery, library and playlists pages shows
  the running playlist with Back, Pause, Next and Stop. Stopping can also take
  the playlist's pictures off the TV.
- The library page can select pictures for a playlist, and the editor can put
  a result in a playlist as it is sent or saved.
- Playlist API: `/api/playlists` (list, create, get, `PATCH`, delete, add and
  remove pictures, play) and `/api/playing` (status, next, back, pause,
  resume, stop).
- A picture the TV will not take, when its storage is full for example, does
  not hold up the playlist: it is left out for ten minutes and then tried
  again, and the clock keeps running.

## [0.3.0.0] - 2026-10-13

### Added

- A picture library at `/library`. Every picture brought in is kept, and so is
  every result sent to the TV or saved from the editor, with the originals and
  crop settings it was made from. Nothing in it is deleted automatically.
- The library page shows one grid with filters for On TV, Ready and Building
  blocks, and a box that finds pictures by name, creator or subject. Send a
  picture again, take it off the TV without losing it, or open an original in
  the editor.
- A box at the top of the library page takes any number of picture files or
  links and keeps them without sending them anywhere.
- Tapping a picture opens it in a popup, where it can be renamed and given
  creators and subjects. A result also shows the creators and subjects of the
  originals it was made from. The popup loads a preview of up to 1600 px
  instead of the whole file.
- Originals are tagged as building blocks when an automatic 16:9 fit would cut
  off more than 10%, or leave them under 1920 wide. The tag can be changed by
  hand.
- "Save to library" in the editor keeps a result without sending it.
- Library API under `/api/library`: list, one picture, `PATCH` for `name`,
  `creators` and `subjects`, `thumb`, `view`, `file`, `send`, `display`,
  `remove-from-tv`, the building block tag, and `DELETE`.
  `POST /api/editor/result/{name}/save` keeps a result.
- `[library] path` in `config.toml` sets where the library lives. The default
  is `data/library`.
- Tests for the library (`tests/test_library.py`, `tests/test_library_api.py`),
  the gallery routes (`tests/test_main_api.py`) and the config
  (`tests/test_config.py`).

### Changed

- Sources are library pictures now: `upload` and `fetch` add to the library,
  and the same file a second time is the same entry. They are no longer removed
  after 24 hours. Processed results that are neither sent nor saved still are.
- The gallery names the pictures the library holds and marks the rest "Not in
  library". Removing a picture from the TV keeps it in the library, and a
  removal made with the remote is noticed the next time the gallery loads.
- Sending from the editor takes a `name`, and what is sent is kept in the
  library under it.
- A picture's name is kept on one line and at 200 characters at most. Names
  suggested for results stay within that, so a very long file name no longer
  stops a picture from being sent or its details from being saved.

### Fixed

- The gallery no longer fails as if the TV were unreachable when the TV drops
  the connection that carries thumbnails. The transfer is asked for again, and
  the list comes back without the thumbnails the TV will not send.
- Sending a library picture whose file has gone from the disk says so instead
  of failing with an unexplained error.
- A picture or preview that could not be written in full (a full disk, say) is
  no longer left behind half-written and served as if it were whole.
- Renaming a picture whose name has no extension, such as "Screenshot
  10.30.45", no longer keeps the last part of the old name.
- The library loads on Python 3.13 and earlier.

## [0.2.0.0] - 2026-10-13

### Added

- Add a picture from a link. Paste or drop a link in the gallery, or paste one
  into either picture slot of the editor, and the server downloads it.
- The gallery now stages one picture at a time and offers a choice: "Send to TV"
  with the automatic fit, or "Custom fit" to open the same picture in the
  editor without uploading it again.
- `POST /api/editor/fetch` downloads a source from a link and answers like
  `upload`. `POST /api/editor/source/{name}/send` sends a stored source to the
  TV with the automatic fit (`crop`, `show`).
- Link downloads are limited to `http` and `https` addresses on the public
  internet. This computer, the home network (including its own IPv6 network)
  and addresses that only look public are refused, on the first address and
  after every redirect. Proxy settings are ignored.
- Link downloads stop at 50 MB and at 30 seconds. A web page, a download cut
  short and an error from the site each get their own message.
- Tests for the downloader (`tests/test_fetch.py`) and the new routes.

### Changed

- The gallery adds one picture at a time; the multi-file quick upload is gone.
- Pictures added from the gallery must be JPEG, PNG, WEBP or BMP and at most
  50 MB, the same as the editor. GIF, TIFF and other formats that the old quick
  upload accepted are now refused.
- The gallery's link to the editor is labelled "Editor".
- In the editor, a picture that arrives after another one was chosen, or after
  the second picture was cancelled, is ignored instead of replacing it.
- Working files are also cleared out on each fetch.

## [0.1.0.0] - 2026-10-12

### Added

- Picture editor at `/editor`: upload a picture, crop it for the Frame's
  3840×2160 panel, review the result, then send it to the TV or download it.
- Letterbox mode ("Allow blank space") for pictures that should keep their own
  shape, with black bars filling the rest of the panel.
- Side-by-side mode: two pictures on one canvas with an adjustable gap of 1–10%,
  and a "Cancel second picture" button to back out of it.
- "Send to TV" with an optional "Display now". The processed JPEG is sent
  byte-for-byte, with no second re-encode. If the picture arrives but cannot be
  put on display, the editor says so instead of reporting a failure, so a retry
  does not upload a second copy.
- Editor API under `/api/editor`: `upload`, `source/{name}`, `process`,
  `process-diptych`, `result/{name}` and `result/{name}/send`.
- Uploads accept JPEG (including the multi-picture JPEGs phones and cameras
  write), PNG, WEBP and BMP up to 50 MB. The type is taken from the file's
  content, not its name.
- Crops are trimmed to the edges of the picture; a crop that is not a finite
  rectangle or falls entirely outside the picture is refused with a clear
  message.
- Working files live in `data/editor/`; files older than 24 hours are removed at
  startup and on each upload. A file that cannot be removed is skipped.
- Test suite for the editor (`tests/`), run with `pytest`.
- `VERSION` and this changelog.

### Changed

- The gallery page links to the editor.
- `todos.md` is ignored by git.
