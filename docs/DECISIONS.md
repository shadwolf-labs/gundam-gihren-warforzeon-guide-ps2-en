# Decisions

Decisions taken during the work, each with how to reverse it.

## 2026-12-26
- English that the main game already has for the same Japanese is taken over, so both discs read the same. Reverse: put another text for that Japanese at its address in script/en/texts.json.
- Movie list: the source beside each title is SS / PS / PS2 (was 野望 / 系譜 / 独立); the description names the game in full. Reverse: the titles in script/en/texts.json.
- Name entry has English letters, one byte each, 7 at most, so that the English main game shows the names properly. Reverse: the nameentry line in tools/build.py.
- The names inside the ready-made save data are in English (they would show as Japanese in the English main game). Reverse: the tables line in tools/build.py.
- Save titles: "Gihren's Ambition" + Zeon / Fed. / Original / Prologue + turns. Reverse: the titles in script/en/texts.json.
- All Voices accepts the English main game disc as well as the Japanese one (the disc check compares 16 bytes instead of 2,048). Reverse: the 0x293F00 / 0x2944EC line in tools/build.py.
- Voiced text appears when the voice starts, as in the English main game. Reverse: the subs.message() lines in tools/build.py.
- Movies that are the same recording as in the PS1 game or the main game use those projects' English, so all discs read the same. Reverse: put own lines for that movie in script/subs/new.txt.
- MOV00: the caption about the Saturn game and the closing list of games are covered by English on black boxes; date cards are translated in the subtitle below them. Reverse: the "#@" lines in script/subs/new.txt.
- MOV30 (the song "Ai Senshi") has no subtitles (user's rule: no songs).
- Gallery artwork (box art etc.) stays as it is: original art. The Japanese copyright line on the title stays, as in the main game. Reverse: a new job in tools/pics.py.

## 2026-12-26 - speech of movie 00 under loud music
- Six models on music-free clips; lines changed and added (script/subs/new.txt). Where the models were split, the picture decided (12:58, 19:04). Reverse: edit the line in script/subs/new.txt, run tools/subtime.py and tools/build.py.
