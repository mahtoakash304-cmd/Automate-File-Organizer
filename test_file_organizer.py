import tempfile
import unittest
from pathlib import Path

from file_organizer import main, organize, plan_organization


class FileOrganizerTests(unittest.TestCase):
    def test_preview_plans_categories_and_preserves_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "photo.JPG").write_text("image")
            (root / "notes.txt").write_text("document")
            (root / "LICENSE").write_text("no extension")
            (root / "unknown.xyz").write_text("other")
            (root / "subfolder").mkdir()

            moves = plan_organization(root)

            self.assertEqual(
                [(move.source.name, move.destination.parent.name) for move in moves],
                [
                    ("LICENSE", "No Extension"),
                    ("notes.txt", "Documents"),
                    ("photo.JPG", "Images"),
                    ("unknown.xyz", "Other"),
                ],
            )
            self.assertTrue((root / "photo.JPG").exists())
            self.assertFalse((root / "Images").exists())
            self.assertTrue((root / "subfolder").is_dir())

    def test_collisions_get_unique_names_and_apply_moves(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            images = root / "Images"
            images.mkdir()
            (images / "photo.jpg").write_text("existing")
            (images / "photo (1).jpg").write_text("also existing")
            (root / "photo.jpg").write_text("first")
            (root / "photo (1).jpg").write_text("second")

            moves = plan_organization(root)
            self.assertEqual(
                [move.destination.name for move in moves],
                ["photo (1) (1).jpg", "photo (2).jpg"],
            )

            moved, failures = organize(root)

            self.assertEqual((moved, failures), (2, 0))
            self.assertEqual((images / "photo.jpg").read_text(), "existing")
            self.assertEqual((images / "photo (1).jpg").read_text(), "also existing")
            self.assertEqual((images / "photo (1) (1).jpg").read_text(), "second")
            self.assertEqual((images / "photo (2).jpg").read_text(), "first")

    def test_running_without_arguments_opens_desktop_interface(self) -> None:
        from unittest.mock import patch

        with patch("file_organizer.run_gui") as run_gui:
            self.assertEqual(main([]), 0)

        run_gui.assert_called_once_with(Path.cwd())

    def test_running_with_folder_opens_desktop_interface(self) -> None:
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as temporary_directory:
            folder = Path(temporary_directory)
            with patch("file_organizer.run_gui") as run_gui:
                self.assertEqual(main([str(folder)]), 0)

        run_gui.assert_called_once_with(folder)

    def test_cli_preview_does_not_move_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            (root / "readme.md").write_text("content")

            self.assertEqual(main(["--cli", str(root)]), 0)

            self.assertTrue((root / "readme.md").exists())
            self.assertFalse((root / "Documents").exists())

    def test_invalid_directory_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            self.assertEqual(main(["--cli", str(root / "missing")]), 2)

    def test_gui_option_opens_desktop_interface(self) -> None:
        from unittest.mock import patch

        with patch("file_organizer.run_gui") as run_gui:
            self.assertEqual(main(["--gui", "--cli"]), 0)

        run_gui.assert_called_once_with(Path.cwd())


if __name__ == "__main__":
    unittest.main()
