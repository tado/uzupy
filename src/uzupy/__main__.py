"""The uzupy command."""

import argparse
import code

from . import __version__, editor, live


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="uzupy", description="Run without arguments for an interactive session."
    )
    parser.add_argument("--version", action="version", version=f"uzupy {__version__}")
    parser.add_argument("--stdio", action="store_true", help="talk to an editor (used by the extension)")
    commands = parser.add_subparsers(dest="command", metavar="")
    commands.add_parser("vscode", help="install or update the VS Code extension")
    args = parser.parse_args()
    if args.command == "vscode":
        editor.install_vscode()
    elif args.stdio:
        live.main()
    else:
        banner = 'uzupy  try: d1 << s("bd sn")  stop: hush()'
        live.join_link()
        code.interact(banner, local=live.Session().names, exitmsg="")


if __name__ == "__main__":
    main()
