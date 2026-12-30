# Tomb Raider starring Lara Croft (N-Gage): Outfit option

**Developed by RazvanG** · [github.com/razvang-dev](https://github.com/razvang-dev)

A patch for the N-Gage version of Tomb Raider. It adds an **Outfit** option to the game's own Options menu:

- **AoD:** the outfit based on Tomb Raider: The Angel of Darkness, which the retail game uses
- **Classic:** Lara's classic outfit, which is also in the game but normally never shown

![The Outfit option and both outfits in Caves](docs/preview.png)

**This repository does not contain the game.** You need your own dump of retail version 1.0. Two of its files are changed: `tombraider.app` and `tombraider.nax`. See [Installing](#installing).

## Contents

1. [Quick start](#quick-start)
2. [The option](#the-option)
3. [Installing](#installing)
4. [What was found](#what-was-found)
5. [How it works](#how-it-works)
6. [What was changed](#what-was-changed)
7. [What was tested](#what-was-tested)
8. [Known limits](#known-limits)
9. [Technical reference](#technical-reference)
10. [Credits](#credits)

## Quick start

1. Run `python add_outfit_option.py DUMP.zip`
2. Load the new zip in the emulator.
3. In the game, go to **Options** and move down to **Outfit**.
4. Press 5 to switch between **AoD** and **Classic**.

## The option

| | |
|---|---|
| **Where** | Title screen > Options, third item |
| **Default** | AoD, as in the original game |
| **Takes effect** | The next time a level is loaded |
| **Saved** | In the phone's memory. It is kept when the game is closed |
| **Reset** | **Remove saved files** in the Options menu sets it back to AoD |

**Lara's Home does not change.** Lara wears her training outfit there, whichever outfit is chosen. This is how the original game works.

The option is shown in the language of the game:

| Language | AoD | Classic |
|---|---|---|
| English | Outfit : AoD | Outfit : Classic |
| French | Tenue : AoD | Tenue : Classique |
| German | Outfit : AoD | Outfit : Klassisch |
| Spanish | Traje : AoD | Traje : Clásico |
| Italian | Costume : AoD | Costume : Classico |

## Installing

You need [Python](https://www.python.org/downloads/) 3.8 or newer and your own dump of retail version 1.0, as a `.zip` or a folder. There is nothing else to install.

1. Open a terminal in the folder with `add_outfit_option.py` and run:

   ```
   python add_outfit_option.py DUMP.zip
   ```

   On macOS and Linux the command may be `python3`.

2. You get a new zip next to your dump, with `(Outfit option)` in its name. To choose the name yourself, add `-o OUTPUT.zip`.
3. Load the new zip as usual, for example by importing it in [Project ITERUM](https://github.com/razvang-dev/project-iterum).

The script checks both programs first and stops if they are another version or already modified. Your dump is only read, never changed.

The finished zip contains the full game. If you want to share the mod, share the script instead.

**On a real N-Gage:** not tested.

**To undo the change:** use your original dump again. The small settings file that stays in the phone's memory does nothing in the original game.

## What was found

**Both outfits are in the retail game.** The classic outfit is in the level data. When a level is loaded, the engine looks for `retexture.dat`. If it is there, the engine uses it to change Lara into the AoD outfit. If it is missing, she simply stays in the classic one. So removing or renaming that file already gave the classic outfit, but it meant changing files on the card.

**Some levels never use the file.** The engine skips it for Lara's Home and for the third cut scene, before it even tries to open it.

**The programs are packed.** Both files are small loaders with the real program behind them as an ordinary gzip stream. There is no encryption.

**The game has two programs.** `tombraider.app` is the front end with the menus and settings. `tombraider.nax` is the engine that runs the levels.

**The menus run on text commands.** Every item in the menu has a text and a command. **Demos** runs `toggle demoloop`, for example. The new item uses the same mechanism and runs `toggle outfit`.

**The front end was first made for another game.** It still contains level names and the whole story of Pandemonium in five languages. Tomb Raider never shows them. The new code is stored in the place of one of these texts.

## How it works

**The menu item is one of the game's own.** It is created with the same routine as **Demos**, so it looks, scrolls and behaves like every other item.

**The setting is a small file in the phone's memory:** `c:\system\apps\tombraider\outfit.dat`, next to the game's own settings. Nothing is written to the card.

**The engine asks for the setting at the last moment.** The one call that opens `retexture.dat` now goes through the new code. For AoD, the file is opened as usual. For Classic, the engine is told that the file does not exist, and it continues exactly as if it had been removed.

**If the setting is missing or cannot be read,** the game uses AoD.

## What was changed

Two files are changed, both in `system/apps/tombraider`. The other 58 files stay the same.

| File | Change |
|---|---|
| `tombraider.app` | 3 instructions changed, 844 bytes of new code and text |
| `tombraider.nax` | 1 instruction changed, 148 bytes of new code and text |

The size of both programs in memory stays the same, because the new code uses space that was already there.

## What was tested

All tests ran in Project ITERUM v0.51.1 for Linux, as an N-Gage QD (RH-29) with firmware V04.10.

- **AoD in Caves:** the same as in the untouched game.
- **Classic in Caves:** the same as in the untouched game with `retexture.dat` removed. Whole pictures match pixel for pixel. The others differ only in the timing of Lara's movements while she stands still.
- **Lara's Home:** the same with both settings and in the untouched game.
- The option switches, keeps its place in the menu, and is kept after the game is closed and started again.
- The option and its texts work in all five languages.
- **Remove saved files** sets it back to AoD.

**Not tested:**

- A real N-Gage or N-Gage QD, and the original N-Gage (NEM-4) in the emulator
- Levels after Caves, and the cut scenes
- Loading a saved game after changing the outfit
- N-Gage Arena

## Known limits

- The outfit does not change in the middle of a level.
- **Demos** is now the seventh item in the Options menu, so you have to scroll down to see it.
- The pictures on the title and loading screens do not change.

## Technical reference

### Files

| File | Size | SHA-256 |
|---|---|---|
| Original `tombraider.app` | 84,547 | `767d2a2ab90d50cd88fec42574750d40cb2f6fce5548378acd8732e3cfb3a9a5` |
| Original `tombraider.nax` | 203,329 | `c5104ef10e04776c055a9a72571a6190e314416b0c96f4d873571178766c60c0` |

The result can be packed slightly differently by another version of Python. The script therefore checks the unpacked program:

| Patched, unpacked | Size | SHA-256 |
|---|---|---|
| `tombraider.app` | 234,552 | `18bc7e2a70dd24ba0adc9673793095cf174602aa5272f8d1a31320d6feb2f4b5` |
| `tombraider.nax` | 419,384 | `aeb4ed67f723a7c1e2dac1c3205d6b0e8b3bb94554d304b9d1aed44948c91c4e` |

### Format of the programs

| Part | Content |
|---|---|
| Loader | A small EPOC E32 program |
| Packed program | A gzip stream |
| Last 4 bytes | Offset of the gzip stream |

The unpacked program starts with `LXCE` and a header of 56 bytes, followed by its sections. The offsets below are offsets in the unpacked program: address - address of the first section + `0x38`.

| Program | First section |
|---|---|
| `tombraider.app` | `0x10001000` |
| `tombraider.nax` | `0x00401000` |

### Changed instructions in `tombraider.app`

Bytes are in file order.

| Address | Offset | Before | After | Purpose |
|---|---|---|---|---|
| `0x10009174` | `0x0081AC` | `b04100eb` | `438300eb` | After the text table is filled: add the new texts |
| `0x1000BA48` | `0x00AA80` | `1600000a` | `3679000a` | Command `toggle`: also accept `outfit` |
| `0x10011F84` | `0x010FBC` | `6afeffeb` | `d65f00eb` | Options menu: add the new item after Controls |

### Changed instruction in `tombraider.nax`

| Address | Offset | Before | After | Purpose |
|---|---|---|---|---|
| `0x004025C4` | `0x0015FC` | `7f7200eb` | `4d7201eb` | Open `retexture.dat`: check the setting first |

### New code in `tombraider.app`

It takes the place of the English story of Pandemonium at `0x10029E84`. The first four bytes are zero, so the game now sees an empty text there.

| Address | Name in the source | Purpose |
|---|---|---|
| `0x10029E88` | `texts` | Put the two texts for the current language into the table |
| `0x10029EE4` | `menu` | Add the menu item |
| `0x10029F28` | `toggle` | Handle `toggle outfit`, draw the menu again |
| `0x10029F6C` | `get` | Read the setting |
| `0x10029FB0` | `set` | Save the setting |
| `0x1002A00C` | `words` | Texts in five languages |

### New code in `tombraider.nax`

It is in the unused space at the end of the code section.

| Address | Name in the source | Purpose |
|---|---|---|
| `0x0045EF00` | `open_retexture` | Read the setting, then open the file or report it as missing |

The ARM source of all new code is at the end of the script. The code works at any address and needs no relocations.

### Setting

`outfit.dat` is 4 bytes long. The first byte is 1 for Classic. Anything else, or no file, means AoD.

### Menu texts

The front end keeps its texts in a table with 16 bytes per entry. Entries 165 and 166 held the story of Pandemonium and are now the two texts of the option. The menu item is created with the one that fits the setting.

### Game functions used

| Function | `tombraider.app` | `tombraider.nax` |
|---|---|---|
| Fill the text table | `0x1001983C` | |
| Current language, 1 to 5 | `0x1001EE0C` | |
| Set a text | `0x10021B94` | |
| Create a toggle item | `0x10021618` | |
| Add an item to a menu | `0x10011934` | |
| Create the folders of a path | `0x1000D268` | |
| Open a data file | | `0x0041EFC8` |
| Load the outfit | | `0x00402578` |
| `fopen` | `0x1002397C` | `0x0045B620` |
| `fclose` | `0x100239CC` | `0x0045B720` |
| `fread` | | `0x0045B630` |
| `fgetc` | `0x10023AFC` | |
| `fwrite` | `0x10023A3C` | |

### Level numbers

| Number | Level | `retexture.dat` |
|---|---|---|
| 0 | Lara's Home | not used |
| 1 to 15 | Caves to The Great Pyramid | used |
| 16, 17, 19 | Cut scenes 1, 2 and 4 | used, together with `lara.mesh` |
| 18 | Cut scene 3 | not used |

This table comes from reading the code. Only Lara's Home and Caves were checked in the game.

## Credits

**RazvanG**: research, development, game dump, Project ITERUM and the [TR N-Gage Outfit Tool](https://github.com/razvang-dev/tr-ngage-outfit-tool) · [github.com/razvang-dev](https://github.com/razvang-dev)

All testing was done in Project ITERUM.

This is an unofficial, non-commercial fan project. Tomb Raider, Lara Croft, N-Gage and all original game content belong to their respective owners.
