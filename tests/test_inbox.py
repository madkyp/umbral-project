import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from umbral import engines, integration

XBEL = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xbel>
<xbel xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks">
 <bookmark href="file:///home/x">
  <title>Home</title>
 </bookmark>
</xbel>
"""


class TestRomInbox(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def test_counts_roms_not_yet_in_the_library(self):
        self.assertEqual(engines.inbox_pending(self.root), 0)            # sin carpeta
        d = engines.inbox_dir(self.root)
        (d / "Sub").mkdir(parents=True)
        for f in ("a.gba", "Sub/b.cue", "Sub/b.bin", "c.chd", "notes.txt", "d.zip"):
            (d / f).write_bytes(b"x")
        self.assertEqual(engines.inbox_pending(self.root), 3)            # .gba, .cue, .chd (no .bin suelto, txt ni zip)
        self.assertEqual(engines.inbox_pending(self.root, {(d / "a.gba").resolve()}), 2)


class TestPlacesShortcut(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.tmp / "config"),
                                                "XDG_DATA_HOME": str(self.tmp / "data")})
        self.env.start()
        self.addCleanup(self.env.stop)
        (self.tmp / "data").mkdir()
        (self.tmp / "data/user-places.xbel").write_text(XBEL)

    def test_adds_once_to_gtk_and_dolphin(self):
        folder = self.tmp / "Games/ROMs nuevas"
        self.assertFalse(integration.has_places_shortcut(folder))
        self.assertTrue(integration.add_places_shortcut(folder, "ROMs nuevas"))
        self.assertTrue(folder.is_dir())
        self.assertTrue(integration.has_places_shortcut(folder))
        gtk = (self.tmp / "config/gtk-3.0/bookmarks").read_text()
        self.assertIn(folder.as_uri() + " ROMs nuevas", gtk)
        xbel = (self.tmp / "data/user-places.xbel").read_text()
        self.assertIn(f'<bookmark href="{folder.as_uri()}">', xbel)
        self.assertTrue(xbel.rstrip().endswith("</xbel>"))
        self.assertIn("<title>Home</title>", xbel)                          # lo que había sigue
        self.assertFalse(integration.add_places_shortcut(folder, "ROMs nuevas"))   # no duplica
        self.assertEqual(xbel.count(folder.as_uri()), (self.tmp / "data/user-places.xbel").read_text().count(folder.as_uri()))

    def test_without_dolphin_only_gtk(self):
        (self.tmp / "data/user-places.xbel").unlink()
        folder = self.tmp / "R"
        self.assertTrue(integration.add_places_shortcut(folder, "R"))
        self.assertFalse((self.tmp / "data/user-places.xbel").exists())


if __name__ == "__main__":
    unittest.main()
