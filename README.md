# Monster Race: English translation (PS1, SLPM-86143)

A fan translation of *Monster Race* (もんすたあ★レース, Koei 1998) for the PlayStation.

![Monster Race in English](docs/media/monster-race-en.gif)

| | | |
|---|---|---|
| ![](docs/media/01_title.png) | ![](docs/media/02_map.png) | ![](docs/media/04_race.png) |
| ![](docs/media/06_cup.png) | ![](docs/media/07_cup2.png) | ![](docs/media/03_race_intro.png) |
| ![](docs/media/08_status.png) | ![](docs/media/09_species.png) | ![](docs/media/10_mix.png) |
| ![](docs/media/05_lesson.png) | ![](docs/media/11_town.png) | ![](docs/media/12_staff.png) |

## Translation status

| Part | Status |
|---|---|
| Story, townspeople, quizzes, race commentary, menus, messages | English |
| Monsters, skills, items, encyclopedia, trainers, towns, cups | English |
| Title logo, cup title cards, ability icons, menu labels, course labels, album, shop signs, "The End" | English |
| Staff roll | English |
| Name entry | Latin letters and digits, up to 7 characters |
| Voices | Japanese audio |

No honorifics. Text is proportional.

## Applying the patch
You need your own copy of the game as a single `.bin` (MODE2/2352).
Download `monster-race-en.xdelta` from the [Releases page](https://github.com/second-save/monster-race-en/releases/latest) and apply it with [xdelta3](https://github.com/jmacd/xdelta) or Delta Patcher.

| | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Original `.bin` | 198120720 | `a7f9df8c` | `48e2055f579100409a7ceff5f1b49104` | `94b96bb88d156bd7d06a491f9013fb439a36caa6` |
| Patched `.bin` | 199150896 | `388a3bfb` | `4a214d8d2798571a716e366573004cb0` | `28837df74722e173ed646d0cd4f00900fcfb7839` |

```
xdelta3 -d -B 198120720 -s "Monster Race (Japan).bin" monster-race-en.xdelta "Monster Race (English).bin"
```

[Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) works too. Then point your `.cue` at the new `.bin`.

## Known issues
- Start a new game. Names typed in a Japanese save would show as wrong letters. Savestates from the Japanese disc will not work.
- Tested in emulators only (PCSX-Redux and DuckStation), by jumping to scenes. The story was not played from start to finish.
- PocketStation mini-game: only its memory card title is translated and it was not tested. Monster names shown on the PocketStation itself will probably be wrong.

## Building
Python with `capstone pillow numpy` in `.venv`, your disc as `rom/monster.bin`, then `tools/release.sh`. Notes: `docs/`.

Support: [ko-fi.com/second_save](https://ko-fi.com/second_save)

Unofficial fan work, not affiliated with Koei Tecmo. No game data is included. Translated with AI assistance (Claude) and checked in emulators.
