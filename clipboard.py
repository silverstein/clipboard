#!/usr/bin/env python3
"""
Read the current macOS pasteboard in a predictable way.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


IMAGE_MARKERS = (
    "PNG",
    "PNGf",
    "TIFF",
    "JPEG",
    "GIF",
    "BMP",
    "AVIF",
    "jp2",
    "TPIC",
    "8BPS",
)


def run_command(args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(args, capture_output=True, check=False)


def clipboard_info() -> str:
    result = run_command(["osascript", "-e", "clipboard info"])
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(stderr or "Failed to read clipboard info")
    return result.stdout.decode("utf-8", errors="replace").strip()


def clipboard_text() -> str:
    result = run_command(["pbpaste"])
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(stderr or "Failed to read clipboard text")
    return result.stdout.decode("utf-8", errors="replace")


def clipboard_file_path() -> Path | None:
    result = run_command(
        [
            "osascript",
            "-e",
            "try",
            "-e",
            "return POSIX path of (the clipboard as alias)",
            "-e",
            "on error",
            "-e",
            'return ""',
            "-e",
            "end try",
        ]
    )
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(stderr or "Failed to inspect clipboard file reference")

    raw_path = result.stdout.decode("utf-8", errors="replace").strip()
    if not raw_path:
        return None

    path = Path(raw_path)
    return path if path.exists() else None


def detect_clipboard() -> dict[str, object]:
    info = clipboard_info()
    text = clipboard_text()
    trimmed = text.rstrip("\n")

    if trimmed:
        return {
            "kind": "text",
            "text": text,
            "length": len(text),
            "clipboard_info": info,
        }

    if any(marker in info for marker in IMAGE_MARKERS):
        return {
            "kind": "image",
            "clipboard_info": info,
            "image_export_supported": True,
        }

    file_path = clipboard_file_path()
    if file_path is not None:
        return {
            "kind": "file",
            "path": str(file_path),
            "is_directory": file_path.is_dir(),
            "clipboard_info": info,
        }

    return {
        "kind": "empty",
        "clipboard_info": info,
    }


def save_image(output_path: Path) -> dict[str, object]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result = run_command(["pngpaste", str(output_path)])
    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(stderr or "Failed to export clipboard image")
    return {
        "kind": "image",
        "path": str(output_path),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read the current macOS clipboard")
    subparsers = parser.add_subparsers(dest="command", required=True)

    latest = subparsers.add_parser("latest", help="Read the current clipboard item")
    latest.add_argument("--json", action="store_true", help="Return structured JSON")

    save = subparsers.add_parser("save-image", help="Export a clipboard image")
    save.add_argument("--output", required=True, help="Path to write the clipboard image")
    save.add_argument("--json", action="store_true", help="Return structured JSON")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "latest":
            payload = detect_clipboard()
            if args.json:
                json.dump(payload, sys.stdout, indent=2)
                sys.stdout.write("\n")
                return 0

            if payload["kind"] == "text":
                sys.stdout.write(str(payload["text"]))
                return 0

            if payload["kind"] == "image":
                print("Clipboard currently contains an image. Use save-image --output <path>.")
                return 2

            if payload["kind"] == "file":
                print(payload["path"])
                return 0

            print("Clipboard is empty or does not contain readable text.")
            return 1

        if args.command == "save-image":
            payload = save_image(Path(args.output).expanduser())
            if args.json:
                json.dump(payload, sys.stdout, indent=2)
                sys.stdout.write("\n")
            else:
                print(payload["path"])
            return 0
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
