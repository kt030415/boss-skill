#!/usr/bin/env python3
"""Set a stop flag when F8 is pressed during Boss batch application."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


DEFAULT_FLAG = Path(r"C:\tmp\boss-apply-stop.flag")


def is_stop_requested(flag: Path = DEFAULT_FLAG) -> bool:
    return Path(flag).exists()


def request_stop(flag: Path = DEFAULT_FLAG) -> None:
    flag = Path(flag)
    flag.parent.mkdir(parents=True, exist_ok=True)
    flag.write_text("Stop requested by F8.\n", encoding="utf-8")


def clear_stop(flag: Path = DEFAULT_FLAG) -> None:
    flag = Path(flag)
    if flag.exists():
        flag.unlink()


def run_status(args):
    flag = Path(args.flag)
    return {"ok": True, "stopRequested": is_stop_requested(flag), "flag": str(flag)}


def run_clear(args):
    flag = Path(args.flag)
    clear_stop(flag)
    return {"ok": True, "stopRequested": False, "flag": str(flag)}


def run_listen(args):
    try:
        import keyboard
    except ImportError as exc:
        raise RuntimeError(
            "Python package 'keyboard' is required for F8 listening. "
            "Install it or use `status`/`clear` with a manually managed stop flag."
        ) from exc

    flag = Path(args.flag)
    clear_stop(flag)
    print(f"Listening for F8. Stop flag: {flag}", flush=True)
    keyboard.wait("F8")
    request_stop(flag)
    return {"ok": True, "stopRequested": True, "flag": str(flag)}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    listen = subparsers.add_parser("listen", help="Block until F8 is pressed, then set the stop flag.")
    listen.add_argument("--flag", type=Path, default=DEFAULT_FLAG)
    listen.set_defaults(func=run_listen)

    status = subparsers.add_parser("status", help="Report whether the stop flag exists.")
    status.add_argument("--flag", type=Path, default=DEFAULT_FLAG)
    status.set_defaults(func=run_status)

    clear = subparsers.add_parser("clear", help="Clear the stop flag before a new batch run.")
    clear.add_argument("--flag", type=Path, default=DEFAULT_FLAG)
    clear.set_defaults(func=run_clear)

    return parser


def write_json(value):
    payload = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(payload.encode("utf-8"))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except Exception as exc:
        write_json({"ok": False, "error": str(exc)})
        return 1
    write_json(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
