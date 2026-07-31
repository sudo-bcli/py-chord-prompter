"""
Command-line interface for PyChordPrompter.
命令行接口模块，负责解析播放器启动时接收的参数。
"""
import argparse


def parse_arguments():
    """
    Parse command-line arguments for the player entrypoint.
    解析播放器启动时传入的命令行参数，主要包括：

    - config path / 配置文件路径
    - transpose shift / 调整升降号的移调值
    - tempo(BPM = Beats Per Minute) / 速度(BPM = 每分钟节拍数)
    - target instrument / 乐器

    Returns: / 返回：
        tuple[argparse.Namespace, argparse.ArgumentParser]:
            - Parsed argument namespace (`args`) / 解析后的参数对象
            - Parser instance (`parser`) / 解析器实例，用于后续报错时显示帮助信息

    Example: /  举例：
        python player.py songs/花海.json -b 90 -t 2 -i piano
    """
    parser = argparse.ArgumentParser(
        description="PyChordPrompter: A dynamic CLI accompaniment engine for singers. / PyChordPrompter: 为歌手提供动态 CLI 伴奏的引擎。"
    )
    parser.add_argument(
        "config_file",
        nargs="?",
        default="songs/于是.json",
        help="Path to the song JSON configuration file. / 歌曲 JSON 配置文件路径。"
    )
    parser.add_argument(
        "-t", "--transpose",
        type=int,
        help="Override key signature transposition shift (e.g. +2, -3) / 覆盖移调值，例如 +2 或 -3。"
    )
    parser.add_argument(
        "-b", "--tempo",
        type=int,
        help="Override performance speed tempo in BPM / 覆盖演奏速度，单位为 BPM。"
    )
    parser.add_argument(
        "-i", "--instrument",
        type=str,
        help="Override default playback instrument (e.g. piano, cello, flute, violin) / 覆盖默认演奏乐器，例如 piano、cello 等。"
    )

    # Returning both parsed args and parser keeps error-reporting centralized
    # in the loader while still giving users full CLI help text.
    # 返回解析结果和解析器，便于后续在 loader 中统一处理错误并显示帮助信息。
    return parser.parse_args(), parser
