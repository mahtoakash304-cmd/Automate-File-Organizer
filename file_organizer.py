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


def run_gui(directory: Path | None = None) -> None:
    """Open a desktop window to choose a folder, preview it, and organize its files."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("File Organizer")
    root.geometry("860x520")
    root.minsize(640, 360)

    selected_directory = tk.StringVar(value=str((directory or Path.cwd()).expanduser()))
    status = tk.StringVar(value="Choose a folder to preview the files inside it.")
    planned_moves: list[PlannedMove] = []

    container = ttk.Frame(root, padding=16)
    container.pack(fill="both", expand=True)
    ttk.Label(container, text="File Organizer", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    ttk.Label(
        container,
        text="Select a folder, review the proposed moves, then click Organize Files.",
    ).pack(anchor="w", pady=(2, 12))

    folder_row = ttk.Frame(container)
    folder_row.pack(fill="x", pady=(0, 12))
    folder_entry = ttk.Entry(folder_row, textvariable=selected_directory)
    folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    columns = ("file", "category", "destination")
    file_list = ttk.Treeview(container, columns=columns, show="headings", selectmode="browse")
    file_list.heading("file", text="File")
    file_list.heading("category", text="Category")
    file_list.heading("destination", text="New name")
    file_list.column("file", width=360, anchor="w")
    file_list.column("category", width=150, anchor="w")
    file_list.column("destination", width=260, anchor="w")
    scroll_bar = ttk.Scrollbar(container, orient="vertical", command=file_list.yview)
    file_list.configure(yscrollcommand=scroll_bar.set)
    file_list.pack(side="left", fill="both", expand=True)
    scroll_bar.pack(side="left", fill="y")

    ttk.Label(container, textvariable=status).pack(anchor="w", pady=(10, 0))

    def refresh_preview() -> None:
        nonlocal planned_moves
        try:
            planned_moves = plan_organization(Path(selected_directory.get()))
        except (OSError, ValueError) as error:
            planned_moves = []
            file_list.delete(*file_list.get_children())
            status.set(f"Could not preview folder: {error}")
            messagebox.showerror("Could not preview folder", str(error), parent=root)
            return

        file_list.delete(*file_list.get_children())
        for move in planned_moves:
            file_list.insert(
                "",
                "end",
                values=(move.source.name, move.destination.parent.name, move.destination.name),
            )
        if planned_moves:
            status.set(f"{len(planned_moves)} file(s) ready to organize. No files have been moved.")
        else:
            status.set("No files to organize in this folder.")

    def choose_folder() -> None:
        chosen = filedialog.askdirectory(
            title="Choose a folder to organize",
            initialdir=selected_directory.get(),
            parent=root,
        )
        if chosen:
            selected_directory.set(chosen)
            refresh_preview()

    def apply_organization() -> None:
        if not planned_moves:
            return
        confirmed = messagebox.askyesno(
            "Organize files?",
            f"Move {len(planned_moves)} file(s) into category folders inside:\n"
            f"{selected_directory.get()}",
            parent=root,
        )
        if not confirmed:
            return

        moved = 0
        errors: list[str] = []
        for move in planned_moves:
            try:
                move.destination.parent.mkdir(exist_ok=True)
                shutil.move(str(move.source), str(move.destination))
            except OSError as error:
                errors.append(f"{move.source.name}: {error}")
            else:
                moved += 1

        refresh_preview()
        if errors:
            details = "\n".join(errors[:10])
            if len(errors) > 10:
                details += f"\n…and {len(errors) - 10} more."
            messagebox.showwarning(
                "Some files could not be moved",
                f"{moved} moved; {len(errors)} failed.\n\n{details}",
                parent=root,
            )
        else:
            messagebox.showinfo("Organization complete", f"Moved {moved} file(s).", parent=root)

    ttk.Button(folder_row, text="Browse...", command=choose_folder).pack(side="left", padx=(0, 8))
    ttk.Button(folder_row, text="Preview", command=refresh_preview).pack(side="left", padx=(0, 8))
    organize_button = ttk.Button(
        folder_row,
        text="Organize Files",
        command=apply_organization,
        style="Accent.TButton",
    )
    organize_button.pack(side="left")
    folder_entry.bind("<Return>", lambda _event: refresh_preview())
    refresh_preview()
    root.mainloop()


def main(argv: Sequence[str] | None = None) -> int:
    command_line = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(
        description="Preview and organize files in a desktop window."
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
        help="move files immediately in command-line mode",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="open the desktop interface (the default)",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="use command-line mode instead of opening the desktop interface",
    )
    args = parser.parse_args(command_line)

    if not args.cli or args.gui:
        run_gui(args.directory)
        return 0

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
