# Debug tools for AN7J • 0.1.2

## Portable emulator

Run from the project root with 64-bit Python 3.11 and the dependencies in [README](README.md). The project-local [Windows x64 mGBA libretro core](https://buildbot.libretro.com/nightly/windows/x86_64/latest/mgba_libretro.dll.zip) is `work/emulator/mgba_libretro.dll`. The tested DLL hashes to `e11a8897eb29a45169ceed6b1a6fa727243ac05a718eb08f17d169108f75d7ae`. The nightly link may change. The harness runs one core at a time in process. Both audio callbacks discard all samples. It never opens a sound device or changes system volume.

```powershell
py -3.11 tools/debug.py record page41
py -3.11 tools/debug.py record popup000
py -3.11 tools/debug.py preview 44
py -3.11 tools/debug.py preview
py -3.11 tools/debug.py save
py -3.11 tools/debug.py match
py -3.11 tools/routes.py
py -3.11 tools/routes.py all --run
py -3.11 tools/screens.py
py -3.11 tools/screens.py --write
py -3.11 tools/debug.py trace down
py -3.11 tools/debug.py state 'work/emulator/states/v0.1.2-academy-confirm-80d26660.state'
```

The named routes also work individually, for example `py -3.11 tools/routes.py season --run`. Each starts from power-on, writes fresh screenshots and state files under `work/ui` and records steps in JSON. Use the generated overview and screens.json for labelled examples with approximate screen rectangles in x, y, width, height order. The match command sets one inning and automatic defense and running, then presses A until the sample ends. Ties can force extra innings. The save test writes preferences through the game, unloads the core, loads only the 512 EEPROM bytes into a new core, and checks the option fields and save bytes. The scrolling wallpaper is excluded from the pixel comparison.

## Manual playback and scene preview

```powershell
$rom = 'work/output/Famista Advance (English) v0.1.2.gba'
py -3.11 tools/play.py jp 120 120 120 start a a a a start:75 a:65 --save
py -3.11 tools/play.py $rom 120 120 120 start a a a a start:75 a:65 --save
py -3.11 tools/play.py $rom '@work/emulator/states/v0.1.2-academy-confirm-80d26660.state' a:500 --save
```

Numbers are frames. A key presses for four frames and releases for 40 by default. Use `key:frames` to change release time, `left+a` for a chord and `@file` to restore a state. Run the preview command first to generate the state. The state above precedes the Yes selection that starts the story. Use the hash suffix to distinguish earlier development snapshots. Do not load a state captured during a relocated string in a different build.

The in-process core pauses between frame calls. The preview command cold boots to the confirmation prompt, saves the idle state and changes only the page-zero pointer in a temporary memory image before initializing each new core. After loading the idle state it presses A and waits 500 frames. It compares all 216 × 48 foreground pixels beginning at (8,104) with the target's decoded font cells. This proves rendering in that box. It cannot prove a route reaches that page.

The debugger samples registers at frame boundaries. It does not implement instruction breakpoints, a network GDB stub or arbitrary live code changes. The libretro callback supplies input, framebuffer, memory maps and serialization. Core.read accepts a mapped region base. The EEPROM test uses only the save memory API. The state command reads the tested core's 0x61240-byte snapshots, with r0 through r15 at 0x20, I/O at 0x400, palette at 0x800, OAM at 0xC00, VRAM at 0x1000, IWRAM at 0x19000 and EWRAM at 0x21000. A VRAM prefix match can include offscreen tiles, shared tiles or duplicate names. Use the frame and map to confirm. No other emulator process is controlled.

## Text implementation and hardware risks

The cartridge address base is 0x08000000. The following are file offsets.

- The 51 little-endian pointers start at 0x1D3268. Halfword commands 0x8000, 0x8001 and 0x8002 end a page, break a line and take a delay parameter respectively. English uses a vertical bar for a break and braces for delays. The importer checks the source sequence and per-line placement of commands.
- The original glyph bank at 0x275844 has 456 cells. The literal at 0x1C6BAC now points at the enlarged copy at 0x400000. The script starts at 0x480000 and ends before 0x480ED0. The original story and font remain. Keyboard records 48–50 are replaced in place using the original Latin tab as the source for all three arrangements. Each retains 75 key codes, five breaks and the terminator. The renderer routines observed around 0x3CD0, 0x3E74, 0x3FEC and 0x424C have no instruction edits.
- The proportional font uses custom Latin columns, one pixel of spacing, an eight-pixel ink height and a contrasting outline. Each timed fragment is rasterized at build time, padded to a 12-pixel advance and stored in 16 × 16 four-bit cells. The renderer has 1,163 additional unique cells. A page has at most three 16-pixel rows of 18 advances each. The longest English row on page41 takes 204 of 216 pixels. Timing is preserved by command, but different cell counts can change total type-in duration.
- Graphic text uses fixed banks and existing palettes. Examples include 80 × 32 menu sprites, 48 × 16 nameplates and confirmation choices, 64 × 32 calls, 160 × 64 dialogs and 192 × 48 drill instructions. Headline graphics use BIOS type 0x10 compression. Each replacement fits the original stream and retains the six score gaps. The audit checks map indices, span boundaries, deliberate shared meter tiles, untargeted bytes and re-extracted records.
- The 8 MiB image stays inside the normal cartridge address window. No extra work RAM, VRAM or save memory is allocated. A 4 MiB-only cart cannot hold the expanded image. Check flashcart EEPROM detection, ROM mirroring, timing, and link transfers on hardware. The one-cartridge client edits are fixed-size data copies and remain unverified on a receiving GBA. Keep a backup of your save.

## Persistent playtests in 0.1.2

Use a new batch name every time. Omit --run to inspect an input plan. Run from the repository root after building. These commands generate the required input logs locally.

```powershell
$run = 'work/playtests/local'
py -3.11 tools/session.py $run testMenu fresh '120 120 120 start a a a a start:75 a:65' --run
py -3.11 tools/replay.py $run checkMenu testMenu/009 --run
py -3.11 tools/session.py $run checkEnding credits '500 700 1600 2500 1000' --run
```

Each batch writes a sheet, numbered screenshots, states and an input log. The optional --add command needs the separate playtest-retro-trans-game gallery.py script. Set FAMISTA_GALLERY to its absolute path if installed elsewhere. Capture and replay work without that helper. The --run-dir overview mode in screens.py is for the original development logs only.

Each log entry records the build, input and parent checkpoint. A step such as 10*a/4/20 repeats ten taps of four frames and releases for twenty. The replay tool walks parent logs and boots again using the current image. The credits route boots to the menu, sets the scene at 0x02000018 to 11, clears the next three words and sets 0x02016FF9 to 1 in an isolated emulator snapshot. This is a debug preview. The game draws and advances the roll unaided.

Snapshots of size 0x63040 carry an 8 KiB EEPROM. A 0x61240 snapshot may expose only 512 bytes even after seeding a full season. The harness preserves the rest of the seed and reconstructs the latter checkpoint using input replay, checking for the same visible frame. Never replace a personal save with these test files. The scene flags and save workaround exist only in Python.
