# PyChordPrompter

![showcase](showcase.gif)

[中文说明](README_CN.md)

PyChordPrompter is a small command-line singing practice tool.
It displays chord prompts and lyric fragments in the terminal while playing MIDI accompaniment.

If you have a keyboard with transpose support, you can follow the displayed chords directly and adjust the key to match your vocal range. It works well for solo practice and small rehearsals.

## Features

- Real-time chord and lyric prompts in the terminal
- MIDI accompaniment playback driven by chord progression
- JSON-based song configuration that is easy to edit and extend
- Command-line overrides for tempo, transpose, and instrument
- Loop playback for repeated practice
- 3-2-1 count-in with both visual prompts and audio cues before playback starts

## Workflow

1. Prepare a song JSON file under `songs/`
2. Run the player
3. Follow the terminal prompts:
	- current chord
	- lyric fragment
	- chord duration in beats
4. Sing or play along and repeat the loop for practice

## Requirements

- Python 3.9+
- A working audio or MIDI backend supported by `scamp`
- Windows, macOS, or Linux
- Currently tested mainly on Windows 11

Dependencies:

- `scamp`
- `music21`

Development tools:

- `ruff` as the default linter

## Quick Start

### 1. Recommended: run the setup wizard

```bash
python setup.py
```

This will:

- Create `.venv` if it does not exist
- Upgrade pip inside the virtual environment
- Install dependencies from `requirements.txt`

### 2. Run a sample song

```bash
.venv\Scripts\python player.py songs/于是.json
```

Or:

```bash
.venv\Scripts\python player.py songs/花海.json
```

### 3. Manual installation

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## CLI Usage

```bash
python player.py [config_file] [-t TRANSPOSE] [-b TEMPO] [-i INSTRUMENT]
```

Arguments:

- `config_file`: path to the song JSON file (default: `songs/于是.json`)
- `-t, --transpose`: override transpose shift, for example `-3` or `+2`
- `-b, --tempo`: override playback tempo in BPM
- `-i, --instrument`: override the default instrument, for example `piano`, `cello`, `flute`, or `violin`

Examples:

```bash
python player.py songs/于是.json -b 82
python player.py songs/花海.json -t -2 -i cello
python player.py songs/APT.json -b 65 -i piano
```

## Song JSON Format

Minimal structure:

```json
{
	"metadata": {
		"title": "Song Name",
		"artist": "Artist Name",
		"language": "zh-CN",
		"transcriber": {
			"name": "Your Name",
			"email": "you@example.com"
		}
	},
	"transpose_shift": 0,
	"tempo_bpm": 80,
	"count_in_note": "C6",
	"default_instrument": "piano",
	"backing_progression": [
		{ "chord": "C", "length": 4.0, "lyric": "first lyric fragment", "group": 1 },
		{ "chord": "F", "length": 4.0, "lyric": "second lyric fragment", "group": 1 }
	],
	"chord_library": {
		"C": ["C3", "E3", "G3", "C4"],
		"F": ["F3", "A3", "C4", "F4"]
	}
}
```

Notes:

- Each `backing_progression` item must reference a chord defined in `chord_library`.
- `length` is the duration in beats.
- `group` is optional and keeps multiple chords on the same lyric line in the terminal display.
- Integer values such as `1`, `2`, `3`, `4` are recommended for `group` because they are faster to type.
- `count_in_note` is optional. If present, it is used for the audio cue during the pre-roll count-in.
- The JSON file is reloaded at the beginning of each loop, so edits take effect on the next round.

## Project Structure

```text
player.py
lib/
	cli.py       # argument parser
	loader.py    # JSON loading and validation
	engine.py    # terminal rendering and playback loop
songs/
	于是.json
	花海.json
	APT.json
tests/
	test_cli.py
	test_engine.py
	test_loader.py
```

## Troubleshooting

- No sound output:
	- Verify your system audio device.
	- Ensure a compatible `scamp` backend is available.
- Config file not found:
	- Check the file path.
	- Run the command from the project root.
- Stop playback:
	- Press `Ctrl+C` to exit safely.

## Development

Useful commands during development:

```bash
python -m pip install -e .[dev]
python -m unittest discover -s tests -p "test_*.py" -q
python -m ruff check .
```

Project metadata and development tool configuration are stored in `pyproject.toml`.

## License

MIT

