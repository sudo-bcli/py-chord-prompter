# PyChordPrompter

![showcase](showcase.gif)

[English README](README.md)

PyChordPrompter 是一个命令行练歌小工具：
它会在控制台里同步显示和弦与歌词提示，并播放伴奏和弦，帮助你边唱边练。

如果你手边有带移调功能的电子键盘，可以直接按屏幕显示的和弦走，同时调整移调值适应自己的音高，适合个人练习或小型排练。

## 功能特点

- 终端实时显示和弦与歌词
- 按和弦进行播放 MIDI 伴奏
- 基于 JSON 的歌曲配置，易于修改扩展
- 支持命令行覆盖速度与移调
- 循环播放，方便反复练习
- 播放前提供 3-2-1 可视倒计时与提示音

## 使用流程

1. 在 `songs/` 下准备歌曲 JSON 文件（或创建你自己的文件夹）
2. 运行播放器
3. 根据终端提示练习：
	- 当前和弦
	- 对应歌词
	- 持续拍数
4. 跟唱/跟弹并循环巩固

## 环境要求

- Python 3.9+
- 系统可用的音频/MIDI 后端（由 `scamp` 支持）
- Windows/macOS/Linux（目前只在Windows11系统上测试过，但理论上能在其他系统上运行）

依赖库：

- `scamp`
- `music21`

开发工具：

- 默认 linter 为 `ruff`

## 快速开始

### 1. 推荐方式：运行安装向导

```bash
python setup.py
```

该命令会自动完成：

- 创建 `.venv`（若不存在）
- 升级虚拟环境内 pip
- 按 `requirements.txt` 安装依赖

### 2. 运行示例歌曲

```bash
.venv\Scripts\python player.py songs/于是.json
```

或：

```bash
.venv\Scripts\python player.py songs/花海.json
```

### 3. 手动安装（进阶）

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## 命令行参数

```bash
python player.py [config_file] [-t TRANSPOSE] [-b TEMPO] [-i INSTRUMENT]
```

参数说明：

- `config_file`：歌曲 JSON 路径（默认 `songs/于是.json`）
- `-t, --transpose`：覆盖移调值，如 `-3`、`+2`
- `-b, --tempo`：覆盖速度（BPM）
- `-i, --instrument`：覆盖乐器音色，如 `piano`、`cello`、`flute`、`violin`

示例：

```bash
python player.py songs/于是.json -b 82 # 练习郑润泽的《于是》并设置速度为 82 BPM
python player.py songs/花海.json -t -2 -i cello # 练习周杰伦的《花海》，移调 -2，并使用大提琴音色
python player.py songs/APT.json -b 65 -i piano # 练习 APT 并指定速度与音色
```

## 歌曲 JSON 格式

最小结构示例（注意：JSON 中的注释仅用于说明，实际文件中请删除注释）：

```json
{
	"metadata": { // 歌曲信息数据
		"title": "歌曲名", // 歌曲标题
		"artist": "歌手名", // 歌手
		"language": "zh-CN", // 歌词语言，建议使用 BCP 47 语言标签
		"transcriber": { // JSON文件创作者和联系方式
			"name": "制谱人", 
			"email": "you@example.com"
		}
	},
	"transpose_shift": 0, // 移调值，整数，正数表示升，负数表示降
	"tempo_bpm": 80, // 速度，单位 BPM
	"count_in_note": "C6", // 可选，播放前 3-2-1 倒计时提示音所用音高
	"default_instrument": "piano", // 默认乐器音色，可选 piano、cello、flute、violin 等
	"backing_progression": [ // 和弦进程（重要），按顺序列出每个和弦及其持续拍数
		{ 
			"chord": "C", // 和弦名称，必须在对应 chord_library 中的定义
			"length": 4.0,  // 持续拍数，浮点数
			"lyric": "一闪一闪亮晶晶",  // 该和弦对应的歌词
			"group": 1  // 同样 group 的和弦会显示在同一行歌词上方，应使用整数（如 1、2、3、4）表示，便于输入
		}, 
		{ "chord": "F", "length": 4.0, "lyric": "满天都是小星星", "group": 1 }
	],
	"chord_library": { // 和弦库，定义每个和弦对应的音符
		"C": ["C3", "E3", "G3", "C4"], // C和弦包含的音符（从低到高do-mi-so-do，你也可以设置三个或者更多的音符）
		"F": ["F3", "A3", "C4", "F4"] // F和弦包含的音符（从低到高fa-la-do-fa）
	}
}
```

说明：

- `backing_progression` 中的 `chord` 必须在 `chord_library` 中有定义。
- `length` 表示该和弦持续的拍数。
- 可选 `group` 字段可把多个和弦合并显示在同一行歌词上方。
- 建议 `group` 直接使用整数（如 `1`、`2`、`3`、`4`），更省输入。
- `count_in_note` 为可选字段，用于播放前倒计时提示音的音高。
- 程序会在每轮循环开始时重新读取 JSON，运行中改谱面可在下一轮生效。

## 项目结构

```text
player.py
lib/
	cli.py       # 命令行参数解析
	loader.py    # JSON 加载与校验
	engine.py    # 终端显示与播放循环
songs/
	于是.json
	花海.json
	APT.json
tests/
	test_cli.py
	test_engine.py
	test_loader.py
```

## 常见问题

- 没有声音输出：
	- 检查系统音频设备是否正常。
	- 确认 `scamp` 相关 MIDI/音频后端可用。
- 找不到配置文件：
	- 确认路径正确，并在项目根目录运行命令。
- 退出播放：
	- 运行中按 `Ctrl+C` 可安全停止。

## 开发说明

开发过程中常用命令：

```bash
python -m pip install -e .[dev]
python -m unittest discover -s tests -p "test_*.py" -q
python -m ruff check .
```

项目元数据与开发工具配置存放在 `pyproject.toml` 中。

## 开源许可

MIT
