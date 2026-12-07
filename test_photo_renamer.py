from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("photo_renamer.py")


class PhotoRenamerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "originals"
        self.source.mkdir()
        self.output = self.root / "renamed"
        (self.source / "zebra.PNG").write_bytes(b"second photo")
        (self.source / "Apple.jpg").write_bytes(b"first photo")
        (self.source / "notes.txt").write_text("skip me", encoding="utf-8")

    def call_tool(self, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.source), str(self.output),
             "--prefix", "trip", *options],
            capture_output=True, text=True, check=False
        )

    def test_preview_leaves_files_untouched(self):
        result = self.call_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Apple.jpg -> trip-001.jpg", result.stdout)
        self.assertIn("zebra.PNG -> trip-002.png", result.stdout)
        self.assertFalse(self.output.exists())

    def test_apply_creates_numbered_copies_and_preserves_originals(self):
        result = self.call_tool("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({file.name for file in self.output.iterdir()},
                         {"trip-001.jpg", "trip-002.png"})
        self.assertEqual((self.output / "trip-001.jpg").read_bytes(), b"first photo")
        self.assertEqual((self.source / "zebra.PNG").read_bytes(), b"second photo")

    def test_existing_output_blocks_batch_before_copying(self):
        self.output.mkdir()
        (self.output / "trip-002.png").write_bytes(b"keep this")
        result = self.call_tool("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.output / "trip-002.png").read_bytes(), b"keep this")
        self.assertFalse((self.output / "trip-001.jpg").exists())


if __name__ == "__main__":
    unittest.main()