# Mobile Suit Gundam: Gihren's Ambition - War for Zeon Independence: Strategy Instructions (PlayStation 2): English Translation

This is an English fan translation of *Kidou Senshi Gundam: Gihren no Yabou - Zeon Dokuritsu Sensouki - Kouryaku
Shireisho* (機動戦士ガンダム ギレンの野望 ジオン独立戦争記 攻略指令書, Bandai 2003, SLPS-25212) for the Sony PlayStation 2, by
**shadwolf-labs**. It is the companion disc to *War for Zeon Independence*: 86 movies, a puzzle game, a gallery, a
character maker, new scenarios and ready-made save data for the main game.

The main game in English: [gundam-gihren-warforzeon-ps2-en](https://github.com/shadwolf-labs/gundam-gihren-warforzeon-ps2-en).

**Current version: 1.0** (26 December 2026). Download it from [Releases](../../releases/latest).

Also known as: Gihren no Yabou: Zeon Dokuritsu Sensouki Kouryaku Shireisho, Giren's Ambition: Zeon Independence War Strategy Guide,
Giren's Greed: Strategy Instructions.

## Screenshots

![Title screen](screenshots/title.png)
![Main menu](screenshots/menu.png)
![Movie](screenshots/movie.png)
![Voices](screenshots/voices.png)
![Puzzle](screenshots/puzzle.png)

## Translated

- All menus, lists, guide texts and messages.
- Subtitles for the spoken Japanese in the movies, which the original disc shows without any text.
- The names inside the save data and scenarios, and the title of the save on the memory card.
- The Gundam Puzzle with its help page, the timeline and the voice lists.
- The title screen and the text pictures.
- Name entry with English letters.
- "Translation by shadwolf-labs" on the title screen.

## Together with the main game

- This disc reads the save data of the main game (for the Timeline), and the main game loads the save data this disc makes.
- "All Voices" asks for the main game disc. It accepts the English and the Japanese one.

Names follow the official English names of *Mobile Suit Gundam*, as in Bandai's 2001 release. The full lists are in
[`docs/GLOSSARY.md`](docs/GLOSSARY.md) and [`script/names.tsv`](script/names.tsv).

## Patching

The patch applies to the Redump image of the disc.

| Your copy (Redump) | Patch |
|---|---|
| `Kidou Senshi Gundam - Gihren no Yabou - Zeon Dokuritsu Sensouki - Kouryaku Shireisho (Japan).iso` | `Gundam.Gihrens.Ambition.War.for.Zeon.Independence.Strategy.Instructions.PS2.English.v1.0.xdelta` |

Apply it to the `.iso` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Check your image first:

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 4,407,918,592 | 28428F7B | 3abab348bf803ffe2e924d66ce9ad88d | 6c1c5bab692a2b9411b0ac9774527cccb0138cd0 |

The patched image has the same size. For its checksums, see the release's `README.txt`.

If you use an emulator, start the patched disc normally. An old save state brings the Japanese program back.

## Known limitations

- Songs have no subtitles.
- With the Japanese main game disc, "All Voices" shows that disc's Japanese text, and a few signs in it look wrong.
- The artwork in the gallery and the copyright line on the title screen are unchanged.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the disc. They need Python 3, Pillow, numpy
and a C compiler (clang or gcc), on Windows (the pictures use Windows fonts). This repository contains no game data.

1. Put the Redump `.iso` in the project folder under the name above, and a copy of it named `test_j.iso`.
2. `clang -O2 -shared -o tools/sd0pack.dll tools/sd0pack.c`
3. `python -X utf8 -I tools/ps2/disc_extract.py "Kidou Senshi Gundam - Gihren no Yabou - Zeon Dokuritsu Sensouki - Kouryaku Shireisho (Japan).iso" work/disc SLPS_252.12 ZZZZZZZ0.MKD`
4. `python -X utf8 tools/mkd.py extract`, then `python -X utf8 tools/unpack_all.py` (unpacks the disc's files).
5. `python -X utf8 tools/ovl.py` (lists the Japanese text).
6. `python -X utf8 tools/build.py` writes the translation into `test_j.iso`.
7. `python -X utf8 tools/smallpatch.py make ORIGINAL.iso test_j.iso PATCH.xdelta` makes the patch.

[`NOTES.md`](NOTES.md) lists the disc's formats and addresses.

## Credits

- Translation and hacking: shadwolf-labs.
- Dialogue font: DejaVu (see `tools/fonts/LICENSE_DEJAVU`).
- *Mobile Suit Gundam* © Sotsu Agency, Sunrise; game © 2003 Bandai.

This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-26): first release.
