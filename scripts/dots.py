#!/usr/bin/env python3
"""
dots - Script for maintaining a dotfiles repo.

Subcommands:
    add     Save a file or all files within a folder into the dotfiles repo and replace them with symlinks.
    remove  Remove a file from the dotfiles repo, drop it from the manifest, and restore it to its original location.
    sync    Read the manifest file and (re)create symlinks for all tracked dotfiles.

This is a Python port of the original JBang/Java implementation. No third-party
dependencies are required (json/argparse/pathlib are all in the standard library).
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

HOME_PATH = Path.home()
MANIFEST_PATH = HOME_PATH / "dotfiles" / "manifest.json"


def read_manifest() -> list:
    if not MANIFEST_PATH.exists():
        return []
    raw = MANIFEST_PATH.read_text()
    if not raw.strip():
        return []
    return json.loads(raw)


def write_manifest(entries: list) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(entries, indent=2))


def add_single_file(file_path: Path) -> bool:
    """
    Add a single file to the dotfiles repo.
    Returns True on success, False on failure.
    """
    try:
        target_rel = file_path.relative_to(HOME_PATH)
    except ValueError:
        print(f"cannot add {file_path.name}: file is not under home directory ({HOME_PATH})")
        return False

    source_path = HOME_PATH / "dotfiles" / target_rel

    print(f"Source = {source_path} | Target = {file_path}")

    if source_path.exists():
        print(f"cannot add {file_path.name}: file already in dotfiles repo")
        return False

    if not file_path.is_file() or file_path.is_symlink():
        print(f"cannot add {file_path.name}: file is not a regular file")
        return False

    try:
        source_path.parent.mkdir(parents=True, exist_ok=True)

        # move the target file to the source (dotfiles repo)
        shutil.move(str(file_path), str(source_path))

        # create a symlink at the original location pointing to the repo copy
        file_path.symlink_to(source_path)

        entries = read_manifest()
        entries.append({
            "source": str(source_path),
            "target": str(target_rel),
        })
        write_manifest(entries)

        print(f"successfully saved {target_rel}\n")
        return True

    except FileExistsError as e:
        print(f"File already exists: {e.filename}")
        return False
    except FileNotFoundError as e:
        print(f"No such file: {e.filename}")
        return False
    except Exception as e:
        print(str(e))
        return False


def cmd_add(args) -> int:
    input_path = Path(args.file).resolve()

    if not input_path.exists():
        print(f"cannot add {input_path}: no such file or directory")
        return 1

    # If it's a directory, add all files within it
    if input_path.is_dir():
        try:
            input_path.relative_to(HOME_PATH)
        except ValueError:
            print(f"cannot add {input_path}: directory is not under home directory ({HOME_PATH})")
            return 1

        # Collect all regular files (non-symlinks) in the directory
        files = [f for f in input_path.rglob("*") if f.is_file() and not f.is_symlink()]

        if not files:
            print(f"no regular files found in {input_path}")
            return 1

        success_count = 0
        fail_count = 0

        print(f"Adding {len(files)} file(s) from {input_path}\n")

        for f in sorted(files):
            if add_single_file(f):
                success_count += 1
            else:
                fail_count += 1

        print(f"Done: {success_count} succeeded, {fail_count} failed")
        return 0 if fail_count == 0 else 1

    # Otherwise, treat it as a single file
    return 0 if add_single_file(input_path) else 1


def cmd_remove(args) -> int:
    raw_path = Path(os.path.abspath(os.path.expanduser(args.file)))
    resolved_path = raw_path.resolve()

    try:
        entries = read_manifest()
    except Exception as e:
        print(str(e))
        return 1

    is_dir = raw_path.is_dir()

    def matches(entry: dict) -> bool:
        source_abs = Path(os.path.abspath(entry["source"]))
        target_abs = Path(os.path.abspath(HOME_PATH / entry["target"]))

        if is_dir:
            return (
                source_abs == raw_path
                or source_abs.is_relative_to(raw_path)
                or target_abs == raw_path
                or target_abs.is_relative_to(raw_path)
            )

        return (
            raw_path in (source_abs, target_abs)
            or resolved_path in (source_abs, target_abs)
        )

    if not any(matches(entry) for entry in entries):
        print(f"not tracked in manifest: {args.file}")
        return 1

    remaining = []
    removed = 0
    errors = 0

    for entry in entries:
        if not matches(entry):
            remaining.append(entry)
            continue

        source_path = Path(entry["source"])
        target_path = HOME_PATH / entry["target"]

        try:
            if target_path.is_symlink():
                target_path.unlink()
            elif target_path.exists() and not args.delete:
                print(
                    f"cannot remove {entry['target']}: "
                    f"{target_path} exists and is not a symlink"
                )
                errors += 1
                remaining.append(entry)
                continue

            if args.delete:
                if source_path.exists():
                    source_path.unlink()
                print(f"removed {entry['target']} (deleted from dotfiles repo)")
            elif source_path.exists():
                target_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(source_path), str(target_path))
                print(
                    f"removed {entry['target']} from dotfiles repo, "
                    f"restored {target_path}"
                )
            else:
                print(
                    f"removed {entry['target']} from manifest "
                    "(source file already missing)"
                )

            removed += 1
        except Exception as e:
            print(str(e))
            errors += 1
            remaining.append(entry)

    try:
        write_manifest(remaining)
    except Exception as e:
        print(str(e))
        return 1

    print(f"Done: {removed} removed, {errors} failed")
    return 1 if errors else 0


def cmd_sync(args) -> int:
    try:
        entries = read_manifest()
    except Exception as e:
        print(str(e))
        return 1

    errors = 0
    for entry in entries:
        source_path = Path(entry["source"])
        target_rel = entry["target"]
        target_path = HOME_PATH / target_rel

        print(target_path)

        if not source_path.exists():
            print(f"File not found: {source_path}")
            errors += 1
            continue

        if target_path.exists() and not target_path.is_symlink():
            # back up the existing target file before replacing it
            backup_path = Path(str(target_path) + ".bak")
            target_path.rename(backup_path)
            print(f"deleted and created: {target_rel}")
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.symlink_to(source_path)
            continue

        if target_path.is_symlink() or not target_path.exists():
            # remove a stale symlink if present, then (re)create it
            if target_path.is_symlink():
                target_path.unlink()
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.symlink_to(source_path)

    return 1 if errors else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dots",
        description="Script for maintaining dotsfile",
    )
    parser.add_argument("--version", action="version", version="dots 0.1")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser(
        "add", description="Save a file or folder to the dotfiles repo"
    )
    add_parser.add_argument("file", help="Path to a file or folder to save in the dotfiles repo")
    add_parser.set_defaults(func=cmd_add)

    remove_parser = subparsers.add_parser(
        "remove",
        aliases=["rm"],
        description="Remove a file from the dotfiles repo and manifest, restoring it to its original location",
    )
    remove_parser.add_argument(
        "file",
        help="Path to a tracked file (original or repo path) or folder to remove",
    )
    remove_parser.add_argument(
        "--delete",
        action="store_true",
        help="Delete the file instead of restoring it to its original location",
    )
    remove_parser.set_defaults(func=cmd_remove)

    sync_parser = subparsers.add_parser(
        "sync", description="Reads the manifest file and creates symlinks"
    )
    sync_parser.set_defaults(func=cmd_sync)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not hasattr(args, "func"):
        parser.print_help()
        return 0

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
