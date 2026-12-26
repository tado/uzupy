"""uzupy コマンド。"""

import argparse
import code
import sys

from . import __version__, editor, live


def main() -> None:
    # 日本語を書けない出力（英語版 Windows のパイプなど）でも、落ちずに続ける。
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(
        prog="uzupy", description="何も付けずに実行すると、対話モードになります。"
    )
    parser.add_argument("--version", action="version", version=f"uzupy {__version__}")
    parser.add_argument("--stdio", action="store_true", help="エディターとの通信モード（拡張が使う）")
    commands = parser.add_subparsers(dest="command", metavar="")
    commands.add_parser("vscode", help="VS Code に拡張を入れる（更新も同じ）")
    args = parser.parse_args()
    if args.command == "vscode":
        editor.install_vscode()
    elif args.stdio:
        live.main()
    else:
        banner = 'uzupy  例: d1 << s("bd sn")  止める: hush()'
        code.interact(banner, local=live.Session().names, exitmsg="")


if __name__ == "__main__":
    main()
