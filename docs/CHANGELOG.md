# Change log

## 0.8.0 — First public English patch

- Packaged the playtested 0.1.2 build for the Japanese Game Boy Advance cartridge (AN7J revision 0). The ROM and patch bytes are unchanged.
- Added Retro Trans Automatic instructions and a full xdelta patch named `Famista-Advance-English-v0.8.0.xdelta`. Apply it to a clean Japanese dump.
- This partial translation covers menus, rosters, gameplay graphics, the My Player story and staff credits. Five staff entries use surnames only. See [coverage](COVERAGE.md) for test gaps.

## Repository setup

- Added the project README and portable build instructions. The optional screenshot archiver now resolves its location from the environment. No change to the 0.1.2 ROM or patch.


## 0.1.2 • Screenshot fixes

- Translated the second wallpaper used during player substitutions and relief pitching. Replaced both kana grids with Latin layouts. Uppercase is now first, followed by lowercase and numbers. This removes kana entry for new names. No save conversion was performed.
- Redrew home-run lettering around the game's overlapping sprite positions. Matched the duplicate art in the link client. Separated team captions and batting-order labels, redrew the Tigers monogram and improved scoreboard and awards contrast.
- Shortened the newspaper edition line and moved the end-of-season message around the central player and bottle.
- Replayed the prior screenshot routes, tested mixed-case name entry, replayed the credit roll via RAM selection and checked the saved season. See the [test summary](COVERAGE.md).
- Verified 1,115 rebuild records, 48 story and instruction page renders and a clean xdelta round trip. No public release.

## 0.1.1 • Local English test build

- Redrew the title and menu background. Translated the studio sign, pennant celebration, end card and 25 personal staff credits. Five credits use family names alone. See [staff notes](../work/glossary/staff.json) for provisional readings.
- Rebuilt postgame batting and pitching headers, score summaries, other ballparks, newspaper furniture, fixture and postseason labels, head-to-head markers, individual awards and the Chunichi flag. Adjusted strikeout lettering and the ERA column after replaying completed games.
- Translated fielding and throwing counters and the race timer. Improved batting direction contrast and outlined staff names on light backgrounds.
- Added repeatable input logs, screenshot indexing, cold replays, an isolated ending preview and support for both EEPROM sizes in the test harness. Game save code is unchanged.
- Checked the 1,103-record image and patch round trip. Completed Exhibition, Season opening day and Tabletop locally. See [coverage](COVERAGE.md) for remaining limits. No public release.

## 0.1.0 • Local English test build

- Added the first English patch for the Japanese Game Boy Advance cartridge AN7J, revision 0.
- Translated the 45 academy story pages, three running instructions and five separately drawn previews. Added proportional English text while preserving original name-entry characters and timing commands.
- Rebuilt the menus, rules, prompts, lineup screens, park names, drill help, substitutions, season tables, newspaper headlines, scoreboards and umpire calls. Romanized 400 roster slots. Added English labels for Tabletop play and matching link-client graphics.
- Added repeatable extraction, asset manifests, patch verification, muted headless mGBA tests, a scene previewer and a glossary. Corrected the pitching-stat order, a duplicate scoreboard label, the Tabletop link choice and failure icons during testing.
- Expanded the image from 4 to 8 MiB. The existing renderer, save protocol and cartridge header remain intact. Real hardware and linked multiplayer still need testing.
- This build is partial. See [coverage](COVERAGE.md) for unresolved artwork, credits and test gaps. No public release was created.
