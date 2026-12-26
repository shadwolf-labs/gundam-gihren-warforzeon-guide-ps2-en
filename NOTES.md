# Technical notes - Gihren no Yabou: Zeon Dokuritsu Sensouki - Kouryaku Shireisho (PS2, SLPS-25212)

## Disc
- DVD, 2,152,304 sectors (4,407,918,592 bytes - nearly a full single-layer DVD). SYSTEM.CNF: BOOT2 =
  cdrom0:\SLPS_252.12;1, VER 1.02, NTSC. Same as the Redump image.
- Files: SLPS_252.12 (2,141,588), IOP\ (12 modules, IOPRP260.IMG, GRNSNDIP.IRX), **ZZZZZZZ0.MKD (39,401,472 at LBA
  1000 = all game data)**, DMY.BIN (1 MB at the end), MOVIE\PUZ_*.M2V (9 short videos: ADZA, BIG, ELME, GM, GP02, GUN,
  MAGE, WB, ZAKU = backgrounds of the puzzle mini-games), **MOVIE00-MOVIE04\MOV00-MOV85.PSS (86 movies, ~4.1 GB:
  1,595 + 762 + 698 + 836 + 216 MB)**.
- ZZZZZZZ0.MKD header `00 00 98 02 e8 03 00 00 18 00 00 00 ff ff 00 00 0f 4f ...` - the same container family as the
  main game's MKD files (`00 00 a2 07 e8 03 ...`) and the other Gihren games.
- Program SLPS_252.12 at LBA 20240: keeps its symbol table (5,770 symbols, 2,167 functions) and relocation tables, like the main game. Same font / movie / unpacking function names
  (FONT_Print, FONT_Putc, PS2_MovieSetMovie, PS2_MovieIsEnd, PS_DecSlide), at other addresses.
## Data
- ZZZZZZZ0.MKD: one container, index at its start, 665 files (0000-0298); 663 SD0-packed, all unpack with the main game's sd0.py (70 MB, work/raw). 579 of them are identical to main game files.
- 0001 = "MWo3" program overlay, unpacked, loaded at 0x280000; holds nearly all text: about 1,380 different strings, 25,000 characters; 725 of them also stand in the main game's program,
  655 (16,500 characters) are new: movie descriptions, scenario/save-data help, voice-list titles ("アムロ　ＶＳ　シャア　１"), disc-swap messages.
- 0002/0003 look like the fonts (MRG of 6). Text in pictures: 0005 title, 002C "checking the disc" box, 0298 puzzle (stage names), 0008 menu.
- What it does: movie gallery, puzzle (9 stages), scenario and character maker that writes save data FOR the main game, chronology of a main-game save, "all voices" (asks for the MAIN GAME DISC).
## Movies (107.3 min; from the disc's own descriptions + sound comparison)
| Files | Minutes | Source | Subtitles |
|---|---|---|---|
| MOV00 | 21.1 | event reel of PS2 Gundam games (Gundam World 2002), anime + gameplay | new; a few passages match main game movies |
| MOV01-29 | 24.5 | Saturn "Gihren no Yabou" | same scenes as in the PS1 game, except MOV13, 26, 27, 28 |
| MOV30-45 | 16.9 | PS1 "Zeon no Keifu" (30 = song 哀戦士) | same recordings as in the PS1 game |
| MOV46-85 | 44.9 | main game M00_M01 ... M01_M40, in order | reuse: start offsets within 0.1 s (MOV70 = +0.3 s) |
- MOV46-85 are re-encoded (smaller) but have the same sound. Main game movies.txt / movies.json lines carry over by number.
- 640x448, 48 kHz stereo PCM. The MPEG sequence header stands only at the start of each file (put it before a sample cut from the middle).
- Sound of all 86 as 16 kHz WAV: work/audio/movies (206 MB).

## Program addresses (2026-12-26)
- Font, message, movie and unpacking routines are the main game's, instruction for instruction (only PS2_MovieSetMovie, MovieMain and MESSAGE_Task differ in length). FONT_* = main game address + 0x48D0;
  CORD_HankakuToZenkaku 0x138DB0; PS2_MovieSetMovie 0x12EBB0, PS2_MovieIsEnd 0x12F120, GSYS_SetTransMovie 0x13C380 (these are in the main program here, not in the overlay). $gp 0x15AD70, frame counter 0x166DA0.
- Font work pointer at 0x18A1E8. Letter code at 0x132CC0 (PS_DecRunlen: only for a packing kind that no file here uses).
- Font files 0002 and 0003, same layout as the main game's 0002. Overlay data 0x2D7FC0-0x2FE3C0, ends in memory at 0x301780; relocations at file offset 0x1DCB90.
- The start-up code at 0x100008 is NOT the main game's: subs.py's CLEAR patch is written anew. Done in tools/extra.py.
- Text list: tools/textlist.py -> script/ovl_addr.tsv (1,664 strings), tools/ovl.py -> script/jp/ovl.tsv; English: script/en/texts.json; tools/build.py (5 s), tools/verify.py.
- Strings that grow move into free room, then into our own memory block (see "Extra memory").
- The list screens show the movie source (野望 / 系譜 ...) beside each title. GUIDE window: Japanese lines are up to 13 letters wide, English about 26.
- Test: tools/run.py, title after 17 s, Start = main menu, Circle = first entry; 7th entry = movies. Test cards in captures/pcsx2/memcards hold main game system data.
- Decompiled program: out/ghidra/export/decomp.c, read with tools/re/fn.py NAME. Ghidra was run from a temporary folder (its project is not kept).

## Extra memory, name entry, saves (2026-12-26)
- Extra memory: 0x310000-0x370000 (tools/extra.py; 0x60000 bytes: texts below 0x320000, movie subtitles from 0x320000). Zero in the original while a movie plays; the overlay ends at 0x301780, the game's memory pool starts at 0x400000. Loaded through the unused program
  header 5, bytes stored over the ELF's debug data (file 0x7E900); the start-up loop at 0x10011C skips it. First 0x400 bytes = our routines, then texts. 
- English texts: script/en/texts.json {address in the overlay: English}, already wrapped by the real letter widths -> tools/build.py.
- Texts can stand right behind a flag byte or message number (save messages, 0x101 bytes apart; voice titles, 0x3E apart): textlist.py allows for that. Not real texts: 2F0AE0. 2EF660-2EF6D0 = accent tables, unused now.
- Name entry (tools/nameentry.py): one byte a letter, 7 at most, stored like the English main game's names. Grid 2EF5E0 = 60 cells of 2 bytes.
- Save titles (tools/savetitle.py): widened to double-width letters, 17 + 16 at most, line break after 17 (0x22).
- Special Data = files 0048-005A: flat images of the save memory (loaded at 0x1FB0000, checksum added on saving) with all names of units, arms, people, areas and plans; same tables in 026B-027A, 027E-0280,
  0296-0297 (scenario start). tools/tables.py puts the main game's English names in, sizes unchanged.
- Fonts: the letter lists in 0002/0003 are followed by filler; the list's real length is the word before it. latin.py once put the small "~" there and wiped "x" (sign) from the lookup. The main game's latin.py
  counts the same way, but there its slot (788) is inside the picture and does no harm.
- Emulator: the main menu ignores the pad for about 5 s after Start (wait:6). Menu order: Special Data, Original ver.2, custom character, timeline, all voices, gallery, movies, puzzle.

## Movie subtitles, pictures, main-game disc (2026-12-26)
- Subtitles (tools/subs.py): hooks 0x28D8E0 (open), 0x132200 + 0x132288 (GSYS_SetTransMovie = one more picture shown), 0x28D8F4 (tick, prints). Movie list 0x2F8000, 32 bytes x 86. Counting anywhere else
  (0x12F048) leaves the first line standing. The movies themselves are untouched.
- Sources: script/subs/new.txt (MOV00, 13, 26, 27, 28: own lines), ps1_movies.json (the other MOV01-45: PS1 project's lines, same recordings), main_movies.json (MOV46-85) -> tools/subtime.py -> movies.json.
  MOV13, 26, 27, 28 say something else than the PS1 version (they are the Saturn game's); MOV14 has no speech, MOV30 is the song "Ai Senshi".
- Lines in chosen places on black boxes: "#@x,y,box width|English" (x = c: centred), several at once with \n. Used for the Saturn caption (962 s) and the list of games at the end (1257 s) of MOV00.
- Testing a late subtitle: write the picture number (seconds x 29.97) to the counter (state + 4, address in work/state_addr.txt after a build) with tools/run.py poke.
- Pictures (tools/pics.py): 0005 title, 0006 menu background logo, 0008 menu entries, 002C "Checking the disc...", 027B RANK, 0298 puzzle.
- All Voices compares the first 2,048 bytes of the main disc's file index with a built-in copy; the English main game differs in 13 bytes. Both comparisons (0x293F00, 0x2944EC) are cut to 16 bytes. The
  texts come from the main game's disc, so they are English with the English disc. With the Japanese disc they are Japanese, with a few signs replaced (our letters use those font places).
- Voiced text: the message routines skipped one-byte letters, so English came up only after the voice. The main game's fixes are in subs.message().
- A save state keeps the OLD program: after a build make a new state. States are named after the program's checksum (SLPS-25212 (XXXXXXXX).NN), so an old one is easily loaded by mistake.
- English main game: title at 22 s, Start, Down = LOAD GAME. It loads the saves this disc makes.
- The font routine draws only some 3,500 signs per picture; what comes after is silently left out. An outlined line costs 7 x its letters. So boxes are drawn once (four overlapping layers of the square, step 22)
  and letters on a box without outline (flags 0x8000 / 0x4000 in x, tools/subs.py).
- Speech models: litagin/anime-whisper writes nonsense over loud music; large-v2 and large-v3 add "thanks for watching" where nobody speaks.
- Loud music: take the 48 kHz stereo sound (work/hq.py), remove the music with faster-whisper-xxl `--ff_vocal_extract mdx_kim2 --ff_dump` (gives X.wav_mdx1.wav), cut 2-10 s phrases (work/cut2.py), then run anime, kotoba, large-v3, large-v2, large-v3-turbo, medium one after another with `--temperature 0 --no_repeat_ngram_size 5 --without_timestamps True` (work/q2.py). About 20 minutes for 80 phrases twice. The anime model still writes nonsense for part of the clips: count it only where it gives real words.
- large-v3's start times in loud stretches can be seconds early (Dozle, 17:29): check them against the level of the music-free sound and the picture.
- Release patch: 1.05 MB, new bytes 0.74 MB, only in ZZZZZZZ0.MKD and SLPS_252.12; no movie data.

## Saves shared with the main game
- Both discs find saves by the hidden folder name: BISLPS-25120USERnnnn (campaigns) and BISLPS-25120SYSTEM. Neither translation changes it; only the title shown on the console's memory card screen (icon.sys) is English.
- Saves of the English main game are listed here, load, and play in the Timeline. Prologue saves are listed too, but the game refuses them for the Timeline (its own rule).
- Never rename that folder. The side name in the save list is text stored in the save: saves made with the Japanese game keep showing it in Japanese.
