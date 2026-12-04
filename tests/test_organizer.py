from pathlib import Path
import tempfile
import unittest

from folder_tidy.dedupe import clean_duplicates, find_duplicates
from folder_tidy.organizer import (
    apply_organization,
    collect_stats,
    plan_organization,
    undo_last,
)


class TestFolderTidy(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_sort_and_undo(self) -> None:
        (self.root / "photo.png").write_bytes(b"img")
        (self.root / "report.pdf").write_bytes(b"pdf")
        (self.root / "notes.xyz").write_text("hello", encoding="utf-8")

        actions = plan_organization(self.root)
        self.assertEqual(len(actions), 3)
        apply_organization(self.root, actions)

        self.assertTrue((self.root / "images" / "photo.png").exists())
        self.assertTrue((self.root / "documents" / "report.pdf").exists())
        self.assertTrue((self.root / "other" / "notes.xyz").exists())

        restored = undo_last(self.root)
        self.assertEqual(restored, 3)
        self.assertTrue((self.root / "photo.png").exists())
        self.assertFalse((self.root / "images").exists())

    def test_dry_run_does_not_move(self) -> None:
        target = self.root / "script.py"
        target.write_text("print(1)", encoding="utf-8")

        actions = plan_organization(self.root)
        apply_organization(self.root, actions, dry_run=True)
        self.assertTrue(target.exists())
        self.assertFalse((self.root / "code").exists())

    def test_dedupe_and_delete(self) -> None:
        (self.root / "a.txt").write_text("same content", encoding="utf-8")
        (self.root / "b.txt").write_text("same content", encoding="utf-8")
        (self.root / "c.txt").write_text("different", encoding="utf-8")

        groups = find_duplicates(self.root)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]), 2)

        removed, freed = clean_duplicates(groups, delete=True)
        self.assertEqual(removed, 1)
        self.assertGreater(freed, 0)
        self.assertEqual(len(find_duplicates(self.root)), 0)

    def test_stats(self) -> None:
        (self.root / "a.py").write_bytes(b"12345")
        (self.root / "b.jpg").write_bytes(b"1234567890")
        summary = collect_stats(self.root)
        self.assertEqual(summary["code"]["count"], 1)
        self.assertEqual(summary["images"]["bytes"], 10)


if __name__ == "__main__":
    unittest.main()
