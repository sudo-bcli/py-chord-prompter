import json
import os
import sys


def _fail_validation(message, parser_ref):
    """Print a user-friendly validation error and exit / 输出友好的校验错误并退出。"""
    print(f"❌ Error: {message}")
    if parser_ref is not None:
        parser_ref.print_help()
    sys.exit(1)


def _require_mapping(value, field_name, parser_ref):
    if not isinstance(value, dict):
        _fail_validation(f"'{field_name}' must be a JSON object.", parser_ref)
    return value


def _require_list(value, field_name, parser_ref):
    if not isinstance(value, list):
        _fail_validation(f"'{field_name}' must be a JSON array.", parser_ref)
    return value


def _require_string(value, field_name, parser_ref):
    if not isinstance(value, str) or not value.strip():
        _fail_validation(f"'{field_name}' must be a non-empty string.", parser_ref)
    return value


def _require_number(value, field_name, parser_ref):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        _fail_validation(f"'{field_name}' must be a number.", parser_ref)
    return value


def _validate_config(config, parser_ref):
    """Validate that the parsed JSON matches the expected song schema / 校验 JSON 是否符合歌曲配置结构。"""
    root = _require_mapping(config, "root", parser_ref)

    metadata = _require_mapping(root.get("metadata"), "metadata", parser_ref)
    _require_string(metadata.get("title"), "metadata.title", parser_ref)
    _require_string(metadata.get("artist"), "metadata.artist", parser_ref)
    _require_string(metadata.get("language"), "metadata.language", parser_ref)

    transcriber = metadata.get("transcriber")
    if transcriber is not None:
        transcriber_mapping = _require_mapping(transcriber, "metadata.transcriber", parser_ref)
        _require_string(transcriber_mapping.get("name"), "metadata.transcriber.name", parser_ref)
        _require_string(transcriber_mapping.get("email"), "metadata.transcriber.email", parser_ref)

    _require_number(root.get("transpose_shift"), "transpose_shift", parser_ref)
    _require_number(root.get("tempo_bpm"), "tempo_bpm", parser_ref)

    progression = _require_list(root.get("backing_progression"), "backing_progression", parser_ref)
    chord_library = _require_mapping(root.get("chord_library"), "chord_library", parser_ref)

    for index, step in enumerate(progression):
        step_mapping = _require_mapping(step, f"backing_progression[{index}]", parser_ref)
        _require_string(step_mapping.get("chord"), f"backing_progression[{index}].chord", parser_ref)
        _require_number(step_mapping.get("length"), f"backing_progression[{index}].length", parser_ref)
        _require_string(step_mapping.get("lyric"), f"backing_progression[{index}].lyric", parser_ref)
        if "group" in step_mapping:
            if not isinstance(step_mapping["group"], (int, str)) or isinstance(step_mapping["group"], bool):
                _fail_validation(f"backing_progression[{index}].group must be an integer or string.", parser_ref)

        chord_name = step_mapping["chord"]
        if chord_name not in chord_library:
            _fail_validation(
                f"backing_progression[{index}].chord '{chord_name}' is not defined in chord_library.",
                parser_ref,
            )

    for chord_name, notes in chord_library.items():
        if not isinstance(chord_name, str) or not chord_name.strip():
            _fail_validation("chord_library keys must be non-empty strings.", parser_ref)
        if not isinstance(notes, list) or not notes:
            _fail_validation(f"chord_library['{chord_name}'] must be a non-empty array of note names.", parser_ref)
        for note_index, note in enumerate(notes):
            if not isinstance(note, str) or not note.strip():
                _fail_validation(
                    f"chord_library['{chord_name}'][{note_index}] must be a non-empty string.",
                    parser_ref,
                )

    return root


def load_config(json_path, parser_ref):
    """Load, validate, and return a song configuration JSON file / 加载、校验并返回歌曲配置 JSON。

    Args:
        json_path (str): Path to the JSON config file provided by CLI / CLI 传入的配置文件路径。
        parser_ref (argparse.ArgumentParser): Parser instance used to print consistent help text / 用于打印帮助信息的解析器实例。

    Returns:
        dict: Parsed and validated JSON object / 解析并校验后的 JSON 对象。

    Failure behavior / 失败行为:
    - If the file does not exist, prints a clear error message and exits / 文件不存在时输出错误并退出。
    - If the JSON structure is invalid, prints a clear validation error and exits / 配置结构非法时输出校验错误并退出。
    """
    if not os.path.exists(json_path):
        _fail_validation(f"Cannot find config file '{json_path}'.", parser_ref)

    # UTF-8 allows Chinese lyric/chord metadata without extra handling / UTF-8 可直接处理中文歌词和和弦元数据。
    with open(json_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    return _validate_config(config, parser_ref)
