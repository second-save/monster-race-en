# Status
Full English build done, v1.0 candidate in `release/` (not published). `tools/release.sh` = build + `tools/check.py` + patch + re-apply check.
Identity test: `tools/build.py identity`. Emulator: `tools/run.sh`; scenes: `tools/debug/mkstates.sh` once per build, then `tools/debug/scene.sh NAME HEXOPCODES ROUTE`.

Seen in the emulator: title, new game, name entry, field menu, status, items, save and load, card title, shop (buy, store), mix, ranch, inn, street track,
album, encyclopedia, world map, 12 cup cards, one full race with result, versus up to the start line, staff cards 0/1/7+, The End, town and indoor signs.
Not seen: story from start to finish, Shop/Mix outdoor signs in place, small cup names in versus other than Basic Course, PocketStation, real hardware.

2027-01-01: player report (ManicEMU, iPhone 12): freeze in Dad's catching lesson. Cause: load-delay hazard in the text-width helpers (engine.py `frame`), also one in
name entry. Fixed, reproduced and verified in DuckStation against the original (`tools/debug/dsdisc.py`, `ds.sh`, `dssheet.py`). `tools/hazard.py` is part of `tools/check.py`.
DuckStation runs seen: lesson, cup race, wild race, story card 1, name entry, shop buy, monster menu and status, staff cards 1 and 7.
