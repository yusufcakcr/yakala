"""python -m yakala <command>

  install [--lang tr|en]  add to Windows startup and start the listener
  uninstall               remove from startup and stop the listener (cards are kept)
  restart                 restart the listener (after editing config.json)
  status                  is the listener running, how many cards are waiting
  install-skill           copy the Claude Code skill to ~/.claude/skills
  listen                  run the hotkey listener (used by the startup shortcut)
"""
import argparse
import sys

if sys.platform != "win32":
    sys.exit("Yakala currently supports Windows only.")

from . import listener, startup  # noqa: E402
from .config import load_config  # noqa: E402


def main() -> int:
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="python -m yakala", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["install", "uninstall", "restart", "status",
                                            "install-skill", "listen"])
    parser.add_argument("--lang", choices=["tr", "en"], default="tr",
                        help="interface language for a new config (install only)")
    args = parser.parse_args()

    if args.command == "install":
        return startup.install(args.lang)
    if args.command == "listen":
        return listener.run(load_config())
    return {"uninstall": startup.uninstall, "restart": startup.restart,
            "status": startup.status, "install-skill": startup.install_skill}[args.command]()


if __name__ == "__main__":
    sys.exit(main())
