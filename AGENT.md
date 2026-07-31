# AGENT.md

This file provides project guidance for AI coding assistants and contributors working in this repository.

## Project Purpose

PyChordPrompter is a terminal-based singing practice tool.
It displays chords and lyric fragments while playing MIDI accompaniment from JSON song files.

## Core Workflow

1. Parse CLI arguments in `player.py` and `lib/cli.py`.
2. Load and validate a song JSON file in `lib/loader.py`.
3. Print a session header and a 3-2-1 count-in in `lib/engine.py`.
4. Play accompaniment while rendering chord and lyric prompts in the terminal.
5. Reload the JSON file at the beginning of each loop so song edits apply on the next round.

## Important Files

- `player.py`: application entrypoint and SCAMP session setup
- `lib/cli.py`: command-line argument parsing
- `lib/loader.py`: JSON loading and schema validation
- `lib/engine.py`: terminal rendering, count-in, and playback loop
- `songs/*.json`: example song data
- `tests/`: unittest-based test suite
- `README.md`: English project documentation
- `README_CN.md`: Chinese project documentation

## Current Behavior Constraints

- During normal playback, there is no continuous metronome.
- The only click-like audio cue is the pre-roll 3-2-1 count-in.
- `count_in_note` is optional in song JSON and only affects the count-in cue pitch.
- `length` in `backing_progression` is measured in beats.
- `group` keeps multiple chord steps on the same rendered lyric line.
- The default song path is `songs/于是.json`.

## Development Commands

- Setup environment: `python setup.py`
- Run default song: `.venv\Scripts\python player.py`
- Run a specific song: `.venv\Scripts\python player.py songs/花海.json`
- Run tests: `python -m unittest discover -s tests -p "test_*.py" -q`
- Run linter: `python -m ruff check .`

## Editing Guidance

- Preserve the bilingual documentation style already used in Python docstrings and comments.
- Keep edits minimal and focused; do not reformat unrelated files.
- When changing CLI defaults or sample song names, update tests and README files together.
- If playback behavior changes, verify whether `README.md`, `README_CN.md`, and sample JSON files still describe the real behavior.
- Prefer `unittest` for tests; existing tests mock time-dependent behavior instead of sleeping for real.

## Common Pitfalls

- Do not reintroduce a continuous metronome without also updating docs and tests.
- Do not add unused JSON fields to song examples.
- Do not point examples or defaults at files that are not present in `songs/`.
- Be careful with terminal display alignment for mixed English and Chinese lyrics.
