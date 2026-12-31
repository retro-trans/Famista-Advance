# 0.8.0 screenshot review

The first public patch recreates the same English ROM as the 0.1.2 screenshot build.

The local test gallery and its saves stay outside version control. All 443 prior entries have a current counterpart. The new gallery contains 310 captures after consolidating repeated checks and adding follow-ups.

Playtesting covered an Exhibition, the nine-inning season opener, a Tabletop match, the four My Player drill types, retries and expulsion. The local mGBA tests restored settings and loaded the season at Game 2 after a restart. The staff roll ran using temporary RAM scene selection.

The 1,115 records include the separate in-game wallpaper at 0x2B4320, lettered home-run sprites and matching client copies, four Tigers badges and three input pages. The Latin keys replace kana entry for new names. The font and save format remain intact. Narrative text and staff readings are unchanged. Fixed-size edits use existing map and sprite budgets. See [debug tools](debug_tools.md) for hardware risks.

The review covers the pictured routes. No Japanese interface text was found in the reviewed final captures. Five personal credits remain surname-only. Real hardware, a second console, late-season progression, custom player graduation and unclassified graphics remain outside the verified paths. The notes below describe earlier builds.

# 0.1.1 coverage and review

The current build contains 1,103 records, 55 more than 0.1.0. The script is unchanged. The new work covers lettering and graphics. Source comparisons, wording review and a final visual pass covered the in-game screens listed in the local playtest. The generated overview and screen coordinates are local artifacts.

- Staff frames 29–54 are 25 people. Frames 42 and 43 join into a single name. All use Latin lettering. Ono, Nagayama, Yatake, Shiratate and Kita use surnames alone because the given-name readings are uncertain. Other provisional readings and supporting links are in [staff.json](../work/glossary/staff.json). The full roll, including its studio sign, celebration banner and final card, was observed through temporary RAM scene selection. The campaign unlock remains untested.
- The title, wallpaper and Chunichi flag are translated. Kana input keys, team insignia and logos remain. Untraced material near 0x92A50 has no confirmed display path. The 434 aligned LZ candidates include 79 translated streams, 220 possible animations, seven large background candidates, one embedded program and 127 unclassified entries. These counts do not establish a translation percentage.
- Completed a full opening day and checked populated standings, head-to-head records, saves and leaderboards. Postseason lettering was built but the postseason, rare results, the completed custom player data menu, real hardware and a second console remain unverified.

The following historical inventory describes 0.1.0. The notes above supersede its open items.

# 0.1.0 coverage and review

**Partial English test build.** The only supplied game is the Japanese GBA revision 0. The translated script is complete for the identified pointer table. The project has no reliable denominator for every graphic the game might display.

## Translation inventory

The manifest contains 1,048 rebuild records. A record can be a page, one player slot, a group of labels sharing a tilemap, or a copy in another bank. Record counts are not a percentage of the game.

| Category | Records | Disposition |
| --- | ---: | --- |
| Academy story and instructions | 48 | 45 story pages plus three running pages. Includes both tracks, evaluations, expulsion and finale. |
| Player name graphics | 400 | All ordered slots including all-stars and repeated players. Some personal name readings remain provisional. |
| Compressed newspaper graphics | 77 | 58 headlines and 19 banners. Six dynamic number slots preserved. |
| Tabletop calls | 33 | All visible labels identified in this bank. The remaining frame is a flat graphic. |
| Matching link-client data | 49 | 33 calls plus 16 matching prompts, shifts and home-run animation pieces. |
| Other graphics | 441 | Includes 22 menu choices, 28 headers, 28 dialogs, rules, stadiums, 16 team names, charts, pause and substitution screens, 14 calls, drill instructions, five teasers and 13 staff role groups. |
| **Total** | **1,048** | All selected records matched the audited output. |

Three additional pointer entries (page48 to page50) are keyboard grids retained for compatibility. The original character choices include Japanese kana and Latin text. R twice selects ABC. Blank hint slots remain blank. Club insignia, the illustrated title and its wallpaper retain their branding. The license screen keeps its logos and renders the licensing and statistics lines in English.

### Open inventory

- Staff frame group 0x1D18A8, frames 29–54, has 26 name fragments drawn as images. Personal credits remain in Japanese pending reliable readings from a staff list or an English credit roll. Each frame and piece is listed in the local asset audit. The translated job titles still need an end-to-end credits check.
- The compressed graphic at 0x39B978 contains unassembled lettering. The 434 aligned LZ candidates include 77 patched streams, 220 small animation candidates, seven large background candidates, that lettering, an embedded program and 128 unclassified streams. The latter include partial tiles and animation data. They are not 128 confirmed untranslated messages. Source offsets, decoded sizes and hashes are in the local inventory. Mapping the remaining pieces needs the scene that assembles them or a tile-loader trace.
- Some static Japanese art remains at the 0x244A70 title bank and around the 0x1FD534 wallpaper. The small Japanese strings near 0x92A50 are outside the 51-entry table. They have no confirmed display path. Do not patch them as dialogue without a trace.
- The embedded client begins at 0x3B9FB4. Its compressed program at 0x3BA264 is unchanged. The separate graphical copies are documented in the manifest under client IDs. Full coverage of the receiving screen requires a compatible two-system link setup. The headless core used here provides no linked peer.
- Several very small play-result tiles are assembled in pairs. Recheck unusual double plays, walk-off results and the ordering of the independently animated home-run letters. The standing and career abbreviations need further checking with populated seasons. The roster comparison sheet is in `work/source/roster-review.png`.

## Script review

One batch of 48 pages was read in order against the original. Accuracy, voice and final proofreading each covered 48 of 48. The three input grids were reviewed separately as controls.

- **Accuracy.** Pages 00–08 set up the students' attitude and Onigawara's reprimand. Page05 uses repeated fielding drills without assuming every batted ball is a grounder. Page47 places the rival at the bottom of the single display. Pages 09 and 10 keep the choice between steady progress and risk. Pages 17–26 alternate between orders, the narrator and the class. Page23 conveys an implied rebuke. The speaker of the first-person thoughts on pages 09, 31, 38 and 43 is inferred from the surrounding class narrative. No individual student identity was added.
- **Editorial.** Page00 makes the academy's purpose explicit. Page04 retains the coach's curt repetition. Page39 uses a tearful finale as the emotional teaser. Pages 41 and 44 clarify that the students internalized those labels and ultimately changed themselves. The exaggeration in the five cliffhangers and the short fragments on pages 10, 14–16, 27–29, 33, 37 and 40 are intentional. The individual versus collective voice of the evaluation pages is context-dependent and remains a point to check on successful playthroughs.
- **Proofreading.** Rechecked revised pages against adjacent dialogue and examined the final English contact sheet. All timing parameters, per-line token order, explicit breaks and page terminators survived. The two tracks use the same names as their buttons. The source and translated rows stay within the same page boundaries. Roster readings are a separate review task.

## Playtesting

The final SHA-256 begins with `260e423a`. The local labelled screenshot sheet pairs each capture with its record ID. Paths below are relative to `work/ui`.

| Test | Observed result | Run |
| --- | --- | --- |
| Standard academy | Confirmed the class introduction, course choice, three failed pitching drills, F markers, expulsion, return to menu | 1229-152629-726600-v0.1.0-standard |
| Advanced academy | Confirmed alternate dialogue, drill selection, pitching help and timer | 1229-152638-478400-v0.1.0-advanced |
| Season | Setup, schedule, standings, awards and empty batting and pitching tables | 1229-152641-339200-v0.1.0-season |
| Exhibition | Team selection, order, pitcher and fielders, pause and pinch hitter | 1229-152642-877700-v0.1.0-exhibition |
| Tabletop | CPU lineup and translated Strike call | 1229-152642-333300-v0.1.0-tabletop |
| Link Play | Cable prompt and cancellation on a single system | 1229-152643-987400-v0.1.0-link |
| Injected preview | All 48 pages matched the intended foreground pixel masks, including the success ending | 1229-152644-107400-v0.1.0-preview |
| Ordinary EEPROM | Fresh boot restored one inning and automatic fielding and running from a 512-byte save | 1229-152651-109400-v0.1.0-save |
| Match | Batting, pitching, fielding, side changes, extra innings and updated R/H/E scoreboard | 1229-152652-654100-v0.1.0-match |

Successful graduation, the full staff roll, all news events, a completed season, long-term season and custom-player save compatibility, every drill variant, multiplayer transfer and physical hardware remain unverified. Previewed ending text is separate from route completion.

## References

Mode terminology was checked against the [publisher's mode guide](https://www.bandainamcoent.co.jp/cs/list/famista-adv/mode/index.html). The academy context was cross-checked with [Baseball King's retrospective](https://baseballking.jp/ns/430713/). Selected roster readings were checked against the [2002 Japan Series roster](https://npb.jp/nippons/2002/roster.html). The Raggio identification uses the matching birth date in the [NPB entry](https://npb.jp/bis/players/33135111.html) and [MLB player profile](https://www.mlb.com/player/brady-raggio-120886).
