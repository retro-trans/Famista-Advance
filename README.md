# Famista Advance — translation project

An English fan translation of **Famista Advance** for Game Boy Advance. It supports the Japanese cartridge, revision 0 (AN7J). The project covers the baseball menus, team and player data, on-field calls, season results, the My Player academy story and the staff roll.

## Contribute

We need proofreaders, especially for player and staff names, and playtesters who can reach the postseason, graduate from the academy or try a link cable. Join [Retro Trans on Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Famista-Advance/issues).

For a bug report, include the build number, game mode, emulator or hardware, and steps to reach the screen. A screenshot helps. Please keep ROMs out of reports.

## Play it

[Download the English v0.8.0 patch](https://github.com/retro-trans/Famista-Advance/releases/tag/v0.8.0) or [build it locally](docs/README.md). You need a clean dump of your Japanese cartridge.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), open **Automatic**, refresh the catalog and select your uncompressed `.gba` file. Choose the latest English version and save the result to a new file. Back up your save first.

For manual patching, download the xdelta file and run the commands below from its folder.

| Source | Full patch |
| --- | --- |
| Famista Advance (Japan), AN7J revision 0, 4,194,304 bytes | `Famista-Advance-English-v0.8.0.xdelta` |

Start with a clean, uncompressed GBA image. Each patch applies directly to the Japanese game. Keep a backup of your save and choose an unused output filename.

```powershell
Get-FileHash -Algorithm SHA256 'Famista Advance (Japan).gba'
xdelta3 -d -s 'Famista Advance (Japan).gba' 'Famista-Advance-English-v0.8.0.xdelta' 'Famista-EN.gba'
Get-FileHash -Algorithm SHA256 'Famista-EN.gba'
```

| Image | SHA-256 |
| --- | --- |
| Japanese source | `7a6aa90866b6b5e4f6577e93edd4a7140f256e7633e0bf86b5d73e4ba3ab8229` |
| English 0.8.0, 8,388,608 bytes | `80d2666066115984413baec8e224bf747badd27fbd7f8585b65fc97f1d948e0e` |

The save format is unchanged. Settings and a season save loaded after a restart in mGBA. Existing Japanese saves and long campaigns still need testing. New custom names use Latin characters. Press R to cycle through uppercase, lowercase and numbers.

## Check the translation

After building, run the asset audit. It compares the output with a fresh rebuild and writes a local sheet of the 400 original and translated roster slots.

```powershell
py -3.11 tools/audit.py --write
```

Open `work/source/roster-review.png` to compare the names. With the optional mGBA core installed, `py -3.11 tools/debug.py preview` renders all 48 academy text pages and checks their pixels. See the [debug guide](docs/debug_tools.md) for setup, screenshots and replay commands.

## Translate it

Put your dump in the project root as `Famista Advance (Japan).gba`. Follow the [editing guide](docs/README.md) and run these commands from the project root.

```powershell
py -3.11 tools/extract.py --write
# Edit the en fields in work/translation/en/story.json.
py -3.11 tools/strip_jp.py --write
py -3.11 tools/build.py --write
py -3.11 tools/audit.py
```

Keep page IDs, line breaks and timing commands intact. Export before committing. Only the English `*.en.json` files belong in version control under the translation directory. The ROM, extracted text, saves, screenshots and local builds stay on your machine.

## What is here

| Path | Purpose |
| --- | --- |
| [English text](work/translation/en/) | Academy dialogue, menu labels and newspaper headlines |
| [Glossary](work/glossary/) | Baseball terms, roster order and staff name readings |
| [Tools](tools/) | Extraction, font rendering, graphics, patch generation and testing |
| [Build guide](docs/README.md) | Dependencies, hashes and the editing workflow |
| [Coverage](docs/COVERAGE.md) | Translation inventory, review notes, research sources and test gaps |
| [Change log](docs/CHANGELOG.md) | Changes by build |

## Using these tools

The tested setup uses Windows, PowerShell, 64-bit Python 3.11, NumPy, Pillow and xdelta3. Install xdelta3 on PATH or place `xdelta3.exe` in `work/emulator/`. The manual patch example assumes it is on PATH.

```powershell
py -3.11 -m pip install numpy pillow
py -3.11 tools/build.py
```

With the source dump in place, the second command builds in a temporary directory, reapplies the patch and verifies the result. Add `--write` to keep the English ROM and patch in `work/output/`. The emulator is optional for building.

## Do not sell this

Please keep this fan translation free. Supply your own copy of the game. This repository contains translation sources and tools. It does not distribute a game image.

## Credits

| Role | Credit |
| --- | --- |
| Project lead | pow |
| English draft, editing, tooling and automated playtests | OpenAI Codex, with direction from pow |
| Latin lettering | Custom pixel font in [tools/font.py](tools/font.py) |
| Patch and emulator tools | xdelta3 and mGBA via libretro |
| Original game | Namco |

The [research notes](docs/COVERAGE.md#references) and [staff glossary](work/glossary/staff.json) list sources used to check terminology and name readings.

## Status

**Partial English translation, version 0.8.0.** The 45 story pages and three running instructions have passed automated rendering checks. The English text has had an AI-assisted accuracy, editing and proofreading pass. Human proofreading is still welcome.

Playtests covered Exhibition, the Season opener, Tabletop, all four academy drills and a save reload into Game 2. A debug preview ran the staff roll through the ending. Five staff entries use surnames only, and some readings remain provisional.

A full season, successful graduation, linked multiplayer and physical hardware still need testing. See the [change log](docs/CHANGELOG.md) for the latest fixes.
