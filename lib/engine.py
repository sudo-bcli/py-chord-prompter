"""Core playback/rendering engine for PyChordPrompter.

核心播放/渲染引擎，负责终端显示、节奏播放和实时重载。

This module handles three main jobs:
1) Terminal presentation / 终端显示（标题、和弦/歌词提示、实时高亮）
2) Musical timing/playback / 节奏与播放（开场计数、逐步和弦播放）
3) Live reload behavior / 实时重载（每轮循环前重新读取 JSON）

Design notes / 设计说明:
- A lyric group may contain multiple chord steps / 一个歌词分组可包含多个和弦步骤。
- Each group is displayed as exactly two lines / 每个分组在终端中显示为两行：上方和弦、下方歌词。
- Those lines are refreshed in-place so the display does not grow / 这两行会原地刷新，避免不断累加显示。
"""
import json
import os
import sys
import time
import unicodedata
from music21 import pitch


# ANSI reset code / ANSI 重置代码.
ANSI_RESET = "\033[0m"
# Dim/gray color for played chords / 已播放和弦的灰色样式。
ANSI_PLAYED_CHORD = "\033[90m"
# Highlight color for current chord / 当前正在播放和弦的高亮样式。
ANSI_CURRENT_CHORD = "\033[30;103;1m"


def _print_with_prefix(emoji, text, *, end="\n"):
    """Print text with a consistent emoji prefix and a visible separator / 统一格式输出带 emoji 的提示信息。"""
    separator = "\u2003"
    print(f"{emoji}{separator} {text}", end=end)


def _supports_ansi_control():
    """Return whether ANSI cursor-control is likely supported / 判断终端是否支持 ANSI 光标控制。

    Cursor-control is required for in-place line updates / 需要光标控制才能同步位置刷新两行内容。
    We use a conservative TTY check to avoid emitting control codes into logs / 这里用保守的 TTY 检查，避免写入日志或不支持的输出流。
    """
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def _supports_ansi_color():
    """Return whether ANSI color output should be enabled / 判断是否启用 ANSI 颜色输出。

    Honors the common `NO_COLOR` convention / 遵循常见的 `NO_COLOR` 约定。
    If set, colors are disabled but cursor-control can still be used / 若设置了该环境变量，颜色关闭但仍可继续原地刷新。
    """
    if os.environ.get("NO_COLOR"):
        return False
    return _supports_ansi_control()


def _overwrite_last_two_lines(chord_line, lyric_line):
    """Rewrite the previously printed chord/lyric pair in-place / 原地刷新上一组和弦与歌词显示。

    Args:
        chord_line (str): Formatted chord row / 格式化后的和弦行。
        lyric_line (str): Formatted lyric row / 格式化后的歌词行。

    Behavior / 处理方式:
    - Move cursor to the first of the previous two lines / 移动光标到前两行的起始位置。
    - Clear each line fully / 清空每一行内容。
    - Print the new chord+lyric content / 重绘新的和弦与歌词内容。
    - Flush so terminal updates appear immediately / 刷新输出，确保与音频播放同步。
    """
    sys.stdout.write("\033[2F")
    sys.stdout.write(f"\033[2K{chord_line}\n")
    sys.stdout.write(f"\033[2K{lyric_line}\n")
    sys.stdout.flush()


def _display_width(text):
    """Estimate terminal display width for a string / 估算字符串在终端中的显示宽度。

    Why this exists / 原因:
    `len(text)` counts code points, not rendered cell width / `len(text)` 统计的是字符数，而不是终端显示宽度。
    CJK characters are usually double-width / 中文字符在终端里常占两列，因此需要显式计算宽度，避免和弦与歌词错位。

    Rules used / 规则:
    - Combining marks contribute 0 width / 组合字符宽度为 0。
    - East Asian Wide/Fullwidth characters contribute 2 columns / 东亚宽字元和全角字符占 2 列。
    - All other characters contribute 1 column / 其他字符占 1 列。
    """
    width = 0
    for ch in text:
        if unicodedata.combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            width += 2
        else:
            width += 1
    return width


def _pad_right_display(text, target_width):
    """Right-pad text to a target terminal width / 将文本右对齐到目标显示宽度。

    Args:
        text (str): Source text / 原始文本。
        target_width (int): Desired display width in terminal cells / 目标终端宽度。

    Returns:
        str: Original text plus spaces if needed / 原文本，必要时在后面补空格。
    """
    current = _display_width(text)
    if current >= target_width:
        return text
    return text + (" " * (target_width - current))


def _center_display(text, target_width):
    """Center text to a target terminal width / 将文本居中对齐到目标显示宽度。

    Uses display width instead of codepoint length / 使用显示宽度而不是字符长度，确保中英混排仍然居中。
    """
    current = _display_width(text)
    if current >= target_width:
        return text
    total_padding = target_width - current
    left_padding = total_padding // 2
    right_padding = total_padding - left_padding
    return (" " * left_padding) + text + (" " * right_padding)


def _build_lyric_groups(backing_progression):
    """Group consecutive progression steps by lyric-group key / 按歌词分组键聚合连续的和弦步骤。

    Input shape / 输入格式:
        backing_progression: list of step dictionaries from song JSON / 歌曲 JSON 中的步骤字典列表。

    Grouping behavior / 分组规则:
    - Steps with identical consecutive `group` values are merged / 连续且相同的 `group` 会被合并到同一组。
    - `group` can be an integer (recommended) or string / `group` 可以是整数（推荐）或字符串。
    - Steps without `group` fall back to a unique auto key / 没有 `group` 的步骤会自动生成唯一键，作为单独一组。

    Returns:
        list[dict]: `[{"key": <group_key>, "steps": [step, ...]}, ...]` / 返回分组列表。
    """
    groups = []
    current_group = None
    current_key = None

    for index, step in enumerate(backing_progression):
        if "group" in step:
            group_key = step.get("group")
        else:
            group_key = f"__single_{index}"
        if current_group is None or current_key != group_key:
            current_group = {"key": group_key, "steps": []}
            current_key = group_key
            groups.append(current_group)
        current_group["steps"].append(step)

    return groups


def _render_group_prompt(group_steps, active_step_index=None, enable_color=False):
    """Render one lyric group's two-line terminal prompt / 渲染一个歌词分组的双行终端提示。

    Args:
        group_steps (list[dict]): Ordered steps in one lyric group / 同一组内按顺序排列的步骤列表。
        active_step_index (int | None): Index of the currently playing step / 当前播放步骤的索引。
            - None: no active highlight / 无高亮。
            - i: highlight step i, dim steps before i / 高亮第 i 个步骤，并淡化更早的步骤。
        enable_color (bool): Apply ANSI colors when True / 当为 True 时启用 ANSI 颜色。

    Returns:
        tuple[str, str]:
            - chord line / 和弦行
            - lyric line / 歌词行
    """
    chord_cells = []
    lyric_cells = []

    for index, step in enumerate(group_steps):
        chord_name = step.get("chord", "?")
        lyric_fragment = step.get("lyric", "")
        chord_token = f"[{chord_name}]"

        cell_width = max(_display_width(chord_token), _display_width(lyric_fragment), 2)
        centered_chord = _center_display(chord_token, cell_width)
        if enable_color:
            if active_step_index == index:
                centered_chord = f"{ANSI_CURRENT_CHORD}{centered_chord}{ANSI_RESET}"
            elif active_step_index is not None and index < active_step_index:
                centered_chord = f"{ANSI_PLAYED_CHORD}{centered_chord}{ANSI_RESET}"
        chord_cells.append(centered_chord)
        lyric_cells.append(_pad_right_display(lyric_fragment, cell_width))

    chord_line = "  ".join(chord_cells).rstrip()
    lyric_line = "  ".join(lyric_cells).rstrip()
    return chord_line, lyric_line

def print_header(config, target_instrument, tempo_bpm, transpose_shift):
    """Print a one-time dashboard before playback starts / 在播放开始前打印一次标题栏。

    The header summarizes key session metadata and resolved runtime settings / 标题栏汇总会话元信息和当前运行参数，方便演唱者先看清上下文。
    """
    metadata = config.get("metadata", {})
    song_title = metadata.get("title", metadata.get("song", "Unknown Track"))
    song_artist = metadata.get("artist", metadata.get("singer", "Unknown Artist"))
    transcriber_info = metadata.get("transcriber", {})
    transcriber = transcriber_info.get("name", "Anonymous")
    contact_email = transcriber_info.get("email", "N/A")
    lyrics_lang = metadata.get("language", "en-US")

    print("\n" + "="*70)
    _print_with_prefix("🎵", f"NOW PLAYING (正在播放):\t {song_title} - {song_artist}")
    _print_with_prefix("✍️", f" TRANSCRIBED BY (转录者):\t {transcriber} ({contact_email})")
    _print_with_prefix("🌐", f"LYRICS LANGUAGE (歌词语言):\t [{lyrics_lang.upper()}]")
    _print_with_prefix("🎷", f"INSTRUMENT (乐器):\t\t {target_instrument.upper()}")
    _print_with_prefix("⚙️", f" TEMPO (速度) | TRANS (移调): {tempo_bpm} BPM | {transpose_shift}")
    print("="*70 + "\n")


def run_count_in(count_in_part=None, count_in_note="C6", transpose_shift=0, *, cue_volume=0.8, cue_length=1.0, step_seconds=1.0):
    """Play and print a fixed 3-2-1 count-in / 播放并打印固定 3-2-1 倒计时。

    Audio cue is optional and only used for the pre-roll count-in / 音频提示是可选的，仅用于开场倒计时。
    """
    cue_pitch = None
    if count_in_part is not None:
        cue_pitch = pitch.Pitch(count_in_note).midi + transpose_shift

    for label in ["3...", "2...", "1...", "🎵 START! (开始！)🎵"]:
        _print_with_prefix("⏱️", f"Count-in (倒计时): {label}")
        if cue_pitch is not None:
            count_in_part.play_note(cue_pitch, volume=cue_volume, length=cue_length)
        time.sleep(step_seconds)


def start_playback_loop(s, json_path, args, accompaniment):
    """Run the main accompaniment loop with live JSON reload / 运行主播放循环，并支持实时重载 JSON。

    High-level flow per loop round / 每轮流程：
    1) Re-read song JSON / 重新读取歌曲 JSON，支持运行中编辑后立即生效。
    2) Resolve tempo/transpose override precedence from CLI args / 根据 CLI 参数决定速度和移调覆盖优先级。
    3) Build lyric groups for display and playback / 构建用于显示和播放的歌词分组。
    4) For each group, keep rendering to exactly two lines / 每组始终保持两行显示，随着和弦推进原地刷新。
    5) Play each chord step using SCAMP / 使用 SCAMP 播放每个和弦步骤。

    Stops cleanly on Ctrl+C and prints a friendly shutdown message / 按下 Ctrl+C 时会优雅停止并打印提示信息。
    """
    loop_count = 1
    try:
        while True:
            # Re-read file to support live text-editor updates mid-session / 重新读取文件，支持播放中编辑后立即生效。
            with open(json_path, "r", encoding="utf-8") as f:
                live_config = json.load(f)
            # Apply override precedence rule / 应用 CLI 参数覆盖优先级规则。
            s.tempo = args.tempo if args.tempo is not None else live_config.get("tempo_bpm", 120)
            current_shift = args.transpose if args.transpose is not None else live_config.get("transpose_shift", 0)
            backing_progression = live_config.get("backing_progression", [])
            chord_library = live_config.get("chord_library", {})
            lyric_groups = _build_lyric_groups(backing_progression)
            supports_ansi_control = _supports_ansi_control()
            enable_color = _supports_ansi_color()

            print("\n" + "-"*70)
            _print_with_prefix("♾️",f"Loop Round (循环):\t {loop_count}")
            _print_with_prefix("↕️",f"Tempo (速度):\t {s.tempo} BPM")
            _print_with_prefix("↕️",f"Transpose (移调):\t {current_shift}")
            print("-"*70 + "\n")
            _print_with_prefix("🎤", "LYRIC (歌词):"+"\n")

            for group in lyric_groups:
                group_steps = group["steps"]
                # Tracks whether this group has already printed its initial two lines / 记录当前分组是否已经首次打印两行。
                # After first render, subsequent chord changes update those same lines in-place when ANSI control is usable / 首次绘制后，后续和弦变化会在支持 ANSI 的情况下原地刷新这两行。
                group_rendered = False

                for active_step_index, step in enumerate(group_steps):
                    chord_name = step.get("chord")
                    chord_length = step.get("length", 4.0)

                    if not chord_name:
                        _print_with_prefix("⚠️", "Skipping a progression step because it has no chord name / 跳过一个没有和弦名称的步骤")
                        continue

                    chord_line, lyric_line = _render_group_prompt(
                        group_steps,
                        active_step_index=active_step_index,
                        enable_color=enable_color
                    )
                    safe_lyric_line = lyric_line if lyric_line else ""

                    if not group_rendered:
                        print(chord_line)
                        print(safe_lyric_line)
                        group_rendered = True
                    elif supports_ansi_control:
                        _overwrite_last_two_lines(chord_line, safe_lyric_line)
                    else:
                        # Fallback for environments without cursor control / 无法使用光标控制时的降级处理。
                        # Output stays readable, but lines cannot be rewritten / 输出仍可读，但无法原地重写。
                        print(chord_line)
                        print(safe_lyric_line)

                    note_strings = chord_library.get(chord_name)
                    if not note_strings:
                        _print_with_prefix("⚠️", f"Chord '{chord_name}' is missing from chord_library, Skipping (和弦 '{chord_name}' 在和弦库中缺失，已跳过。)")
                        continue

                    midi_notes = [pitch.Pitch(n).midi + current_shift for n in note_strings]
                    accompaniment.play_chord(midi_notes, volume=0.6, length=chord_length)

                print()
                
            print("\n" + "-"*40)
            loop_count += 1
    except KeyboardInterrupt:
        _print_with_prefix("⏹️", "Accompaniment stopped. Session complete! (伴奏已停止, 练习完成！)")
