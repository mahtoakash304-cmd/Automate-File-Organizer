# File Organizer

A dependency-free Python app that sorts files into category folders. It includes
a desktop interface for choosing a folder and reviewing the proposed moves.
Only files directly inside the selected folder are organized; nested folders
are left alone.

## Desktop app

On Windows, double-click `Run File Organizer.bat` to open the desktop app.
The launcher keeps the terminal open if startup fails so you can read the
error.

You can also start the desktop app from PowerShell or the VS Code terminal:

```powershell
python file_organizer.py
```

Click **Browse...** to choose any folder on your PC. Review the files and
planned destination folders in the list. Click **Preview** to refresh the list
without changing files; click **Organize Files** and confirm when you are ready
to move them.

To open the desktop app with a folder already selected:

```powershell
python file_organizer.py "C:\Users\you\Downloads"
```

## Command line

If you prefer, add `--cli` to use the command line instead of opening the
desktop app. This previews file moves without changing anything:

```powershell
python file_organizer.py --cli "C:\Users\you\Downloads"
```

Apply the moves directly:

```powershell
python file_organizer.py --cli "C:\Users\you\Downloads" --apply
```

Known formats are sorted into categories such as `Images`, `Documents`,
`Audio`, and `Code`. Unknown extensions go into `Other`; files without an
extension go into `No Extension`. Conflicting names receive a numbered suffix
instead of overwriting existing files.

## Tests

```powershell
python -m unittest -v
```
