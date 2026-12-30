from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from umbral import updates, prefixes
from umbral.config import Config, Game


class Collection(TestCase):
    def test_preferences(self):
        cfg = Config(games=[Game("a", "A", "custom", "", "")])
        cfg.games[0].favorite = cfg.settings.list_view = True
        copy = Config.from_dict(cfg.to_dict())
        self.assertTrue(copy.games[0].favorite and copy.settings.list_view)

    def test_missing_keys(self):
        for key in ("", "abcd"):
            self.assertEqual(updates.compare({"Build Key": key}, [{"Region": "us"}], "us").state, "unknown")

    def test_missing_product(self):
        with patch.dict(updates._retry_after, clear=True), patch.object(updates, "fetch_remote") as get:
            get.side_effect = HTTPError("url", 404, "", {}, None)
            for _i in range(2):
                self.assertEqual(updates.check("", "test", background=True).state, "unknown")
            self.assertEqual(get.call_count, 1)
            updates.check("", "test")
            self.assertEqual(get.call_count, 2)

    def test_backup(self):
        with TemporaryDirectory() as tmp, patch.object(prefixes, "backup_dir", return_value=Path(tmp)/"copies"):
            root = Path(tmp)/"prefix"
            root.mkdir()
            (root/"sample").write_text("ok")
            original = prefixes.backup(root)
            with patch("subprocess.run") as run:
                run.return_value.returncode = 1
                run.return_value.stderr = "changed"
                with self.assertRaises(prefixes.PrefixError):
                    prefixes.backup(root)
            self.assertEqual(prefixes.latest_backup(root), original)
