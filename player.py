"""
Player module for PyChordPrompter.
播放器模块，负责启动播放器并处理命令行参数。
"""
from scamp import Session
from lib.cli import parse_arguments
from lib.loader import load_config
from lib.engine import print_header, run_count_in, start_playback_loop

def main():
    """
    Main entry point for the PyChordPrompter application.
    主入口，负责解析命令行参数、加载配置并启动播放循环。
    """
    # 1. Parse command-line arguments / 解析命令行参数
    args, parser = parse_arguments()
    # 2. Load and validate the song configuration / 加载并校验歌曲配置
    config = load_config(args.config_file, parser) # Load and validate the song configuration / 加载并校验歌曲配置
    # 3. Apply command-line overrides to the configuration / 应用命令行参数覆盖配置
    transpose_shift = args.transpose if args.transpose is not None else config.get("transpose_shift", 0)
    tempo_bpm = args.tempo if args.tempo is not None else config.get("tempo_bpm", 120)
    target_instrument = args.instrument if args.instrument is not None else config.get("default_instrument", "piano")
    s = Session()
    s.tempo = tempo_bpm
    count_in_part = s.new_part("woodblock")
    accompaniment = s.new_part(target_instrument)
    print_header(config, target_instrument, tempo_bpm, transpose_shift)
    run_count_in(
        count_in_part,
        config.get("count_in_note", "C6"),
        transpose_shift,
    )
    start_playback_loop(s, args.config_file, args, accompaniment)

if __name__ == "__main__":
    main()
