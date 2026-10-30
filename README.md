# File Organizer

A dependency-free Python command-line tool that sorts files from one directory
into folders by file type. It only examines files directly inside the selected
directory; it does not recurse into subdirectories.

## Usage

Preview the changes first (the default):

```powershell
python file_organizer.py "C:\Users\you\Downloads"
```

Apply the moves:

```powershell
python file_organizer.py "C:\Users\you\Downloads" --apply
```

If no directory is provided, the current directory is used. Known formats are
sorted into categories such as `Images`, `Documents`, `Audio`, and `Code`.
Unknown extensions go into `Other`, and files without an extension go into
`No Extension`. Existing files are never intentionally overwritten; conflicting
names receive a numbered suffix.

## Tests

```powershell
python -m unittest -v
```
