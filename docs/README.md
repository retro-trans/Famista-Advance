# Famista Advance • English 0.8.0

This is a partial English translation. See the [test summary](COVERAGE.md). The local build writes the playable image and xdelta patch to `work/output`. Use the image directly for local play or apply the patch to your own unmodified Japanese ROM. Keep an independent copy of your save when testing. Name entry starts on ABC. Press R for lowercase and R again for digits. These tabs replace kana input. Existing save files are not converted.

## Identity

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Famista Advance (Japan).gba | 4194304 | `7a6aa90866b6b5e4f6577e93edd4a7140f256e7633e0bf86b5d73e4ba3ab8229` |
| Famista Advance (English) v0.8.0.gba | 8388608 | `80d2666066115984413baec8e224bf747badd27fbd7f8585b65fc97f1d948e0e` |
| Famista-Advance-English-v0.8.0.xdelta | 195212 | `6db8cd8d0ee9dcbdc5cd55b4862db0b4c6e5254abc78ab8ad96c8cb8c90ad0a4` |

The supplied GBA image has title FAMISTA, code AN7J, maker AF, revision 0, CRC32 F7A58AE8 and header check byte B5. The SHA-256 above is the local input fingerprint. No other edition is supported.

## Rebuild in PowerShell

Run from the project root with 64-bit Python 3.11. The tested environment used NumPy 2.4.6 and Pillow 13.0.0 with xdelta3.exe under `work/emulator`. For a new checkout install the Python dependencies and make xdelta3 available there or on PATH. Extraction and building default to a dry run. Use Python with assertions enabled.

```powershell
py -3.11 tools/extract.py
py -3.11 tools/extract.py --write
py -3.11 tools/strip_jp.py
py -3.11 tools/strip_jp.py --write
py -3.11 tools/build.py
py -3.11 tools/build.py --write
py -3.11 tools/audit.py
py -3.11 tools/audit.py --write
```

The builder creates a temporary patch, applies it to the clean source, checks the exact reconstructed image and verifies all record fingerprints before copying the outputs. The xdelta application header is disabled to avoid recording local paths. To apply manually, use an unused destination.

```powershell
work\emulator\xdelta3.exe -d -s 'Famista Advance (Japan).gba' 'work\output\Famista-Advance-English-v0.8.0.xdelta' 'work\source\applied.gba'
```

## Editing

- `work/source/inventory.json` holds local Japanese source, controls and LZ stream offsets. `work/source/assets.json` lists outstanding assets. The audit exports original graphics by ID to the ignored `work/source/original` and a local roster comparison sheet.
- Edit the English fields of the ignored `work/translation/en/story.json` after extraction. Re-extracting preserves those fields by ID and source hash. Run the allow-list exporter before building and before committing. Only the English copies ending in `.en.json` belong in version control under the translation directory.
- Menu wording and headlines live in `work/translation/en/ui.en.json`. Position-specific labels and graphic composition rules are in `tools/graphics.py`, `tools/lettering.py` and `tools/compression.py`. See `work/glossary/terms.json` and `rosters.json` for terminology and ordered names. The roster is indexed from zero.
- `work/ui/layout.json` is generated. It lists source and output offsets in bytes, spans, labels, hashes, dimensions and map information. Rebuild after any wording change. Keep Japanese script, ROMs, local screenshots, emulator files and saves outside git.

See [debug tools](debug_tools.md), [coverage and review](COVERAGE.md) and [change log](CHANGELOG.md).
