"""Organize the files in a directory into folders based on file type."""

import argparse
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


_CATEGORIES = {
    "Images": {".bmp", ".gif", ".heic", ".jpeg", ".jpg", ".png", ".svg", ".tif", ".tiff", ".webp"},
    "Documents": {".doc", ".docx", ".md", ".odt", ".pdf", ".rtf", ".txt"},
    "Spreadsheets": {".csv", ".ods", ".xls", ".xlsx"},
    "Presentations": {".odp", ".ppt", ".pptx"},
    "Videos": {".avi", ".mkv", ".mov", ".mp4", ".mpeg", ".mpg", ".webm"},
    "Audio": {".aac", ".flac", ".m4a", ".mp3", ".ogg", ".wav", ".wma"},
    "Archives": {".7z", ".bz2", ".gz", ".rar", ".tar", ".zip"},
    "Code": {
        ".c", ".cc", ".cpp", ".cs", ".css", ".go", ".h", ".hpp", ".html",
        ".java", ".js", ".json", ".jsx", ".kt", ".php", ".py", ".rb",
        ".rs", ".sh", ".sql", ".ts", ".tsx", ".xml", ".yaml", ".yml",
    },
}


@dataclass(frozen=True)
class PlannedMove:
    source: Path
    destination: Path


def _category_for(path: Path) -> str:
    suffix = path.suffix.lower()
    if not suffix:
        return "No Extension"
    for category, extensions in _CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Other"


def _unique_destination(directory: Path, filename: str, reserved: set[str]) -> Path:
    candidate = directory / filename
    stem, suffix = candidate.stem, candidate.suffix
    number = 1
    while candidate.name.casefold() in reserved:
        candidate = directory / f"{stem} ({number}){suffix}"
        number += 1
    reserved.add(candidate.name.casefold())
    return candidate


def plan_organization(directory: Path) -> list[PlannedMove]:
    """Return file moves without changing the filesystem."""
    root = directory.expanduser().resolve()
    if not root.exists():
        raise ValueError(f"Directory does not exist: {root}")
    if not root.is_dir():
        raise ValueError(f"Path is not a directory: {root}")

    files = sorted(
        (item for item in root.iterdir() if item.is_file()),
        key=lambda item: item.name.casefold(),
    )
    reserved_by_category: dict[str, set[str]] = {}
    moves: list[PlannedMove] = []

    for source in files:
        category = _category_for(source)
        destination_directory = root / category
        if destination_directory.exists() and not destination_directory.is_dir():
            raise ValueError(f"Cannot create category folder; a file exists: {destination_directory}")
        reserved = reserved_by_category.setdefault(category, set())
        if destination_directory.is_dir():
            reserved.update(item.name.casefold() for item in destination_directory.iterdir())
        destination = _unique_destination(destination_directory, source.name, reserved)
        moves.append(PlannedMove(source, destination))

    return moves


def organize(directory: Path) -> tuple[int, int]:
    """Apply the planned moves and return the number moved and the number of failures."""
    moves = plan_organization(directory)
    failures = 0
    for move in moves:
        try:
            move.destination.parent.mkdir(exist_ok=True)
            shutil.move(str(move.source), str(move.destination))
        except OSError as error:
            failures += 1
            print(f"Error moving {move.source.name}: {error}", file=sys.stderr)
        else:
            print(f"Moved: {move.source.name} -> {move.destination.parent.name}/{move.destination.name}")
    return len(moves) - failures, failures


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sort files in a directory into folders by file type."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="directory to organize (default: current directory)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="perform the moves (without this flag, only preview them)",
    )
    args = parser.parse_args(argv)

    try:
        moves = plan_organization(args.directory)
        if not args.apply:
            if not moves:
                print("No files to organize.")
            else:
                for move in moves:
                    print(f"Would move: {move.source.name} -> {move.destination.parent.name}/{move.destination.name}")
                print(f"\nPreview only: {len(moves)} file(s). Re-run with --apply to move them.")
            return 0

        moved, failures = organize(args.directory)
        print(f"Finished: {moved} moved, {failures} failed.")
        return 1 if failures else 0
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
