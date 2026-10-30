# File Organizer

A dependency-free Python command-line tool that automatically sorts files from a selected directory into organized subfolders based on their file types. 

## 🚀 About the Project

Managing messy directories like `Downloads` can be tedious. This script scans the specified folder and neatly categorizes files without requiring any external third-party libraries. 

*Note: The script operates strictly on the top-level files of the selected directory; it does not recurse into nested subdirectories.*

## 📂 Features

*   **Dry-Run by Default:** Automatically previews all planned moves without altering any files unless explicitly told to apply them.
*   **Automatic Categorization:** Groups files into standard folders such as `Images`, `Documents`, `Audio`, and `Code`.
*   **Safe Handling:** Handles unknown extensions into `Other` and files without an extension into `No Extension`. Designed never to intentionally overwrite existing files.

## 💻 Usage

1. **Preview the changes** (safely view what will be moved without making actual changes):
   ```powershell
   python file_organizer.py "C:\Users\you\Downloads"
