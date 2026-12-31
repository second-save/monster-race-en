# Status
Full English build done, v1.0 candidate in `release/` (not published). `tools/release.sh` = build + `tools/check.py` + patch + re-apply check.
Identity test: `tools/build.py identity`. Emulator: `tools/run.sh`; scenes: `tools/debug/mkstates.sh` once per build, then `tools/debug/scene.sh NAME HEXOPCODES ROUTE`.

Seen in the emulator: title, new game, name entry, field menu, status, items, save and load, card title, shop (buy, store), mix, ranch, inn, street track,
album, encyclopedia, world map, 12 cup cards, one full race with result, versus up to the start line, staff cards 0/1/7+, The End, town and indoor signs.
Not seen: story from start to finish, Shop/Mix outdoor signs in place, small cup names in versus other than Basic Course, PocketStation, real hardware.
