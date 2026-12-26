import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import hashlib

import historical_ci

SPEC = importlib.util.spec_from_file_location("finalizer", Path(__file__).with_name("finalize-private-mpp.py"))
finalizer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(finalizer)


class HistoryTest(unittest.TestCase):
    def test_scope(self):
        def check(rows, tree=b"", wanted=True):
            def git(*args):
                if args[0] == "diff":
                    return rows
                if args[0] == "ls-tree":
                    return tree
                if args[0] == "show":
                    return (b"version = 2.6.4-dev.20\n" if args[1].startswith("old") else
                            b"version = 2.6.4-dev.21\n")
                raise AssertionError(args)
            with patch.object(historical_ci, "git", git):
                self.assertEqual(historical_ci.equivalent("old", "new"), wanted)
        check(b"A\0porting/revisions/v2.6.4-dev.21/reproduce.py\0M\0gradle.properties\0")
        check(b"A\0porting/revisions/v2.6.4-dev.21/reproduce.py\0", b"existing", False)
        check(b"M\0porting/revisions/v2.6.4-dev.20/reproduce.py\0", wanted=False)
        check(b"M\0.github/workflows/private-build.yml\0", wanted=False)
        check(b"M\0patches/build.gradle.kts\0", wanted=False)
        check(b"D\0porting/revisions/v2.6.4-dev.21/reproduce.py\0", wanted=False)

    def test_manual_and_unverified_replay(self):
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "workflow_dispatch"}):
            self.assertIsNone(historical_ci.choose("dev-mpp"))
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/dev",
                                    "GITHUB_SHA": "1"*40, "GITHUB_REPOSITORY": "x/y"}):
            with patch.object(historical_ci, "api", side_effect=OSError):
                self.assertIsNone(historical_ci.choose("dev-mpp"))

    def test_private_parent(self):
        self.assertEqual(finalizer.parent_file("2.6.4-dev.21"), "verified-2.6.4-dev.20.mpp")
        self.assertEqual(finalizer.parent_file("2.6.4-dev.3"), "official-v263.mpp")
        with self.assertRaises(ValueError):
            finalizer.parent_file("2.6.4-dev.2")
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            source, cache = root / "source", root / "cache"
            source.mkdir()
            filename = finalizer.parent_file("2.6.4-dev.21")
            revision = root / "porting/revisions/v2.6.4-dev.20"
            revision.mkdir(parents=True)
            data = b"test-only candidate"
            (revision / "candidate.sha256").write_text(hashlib.sha256(data).hexdigest())
            with patch.object(finalizer, "ROOT", root):
                self.assertFalse(finalizer.import_verified_parent(cache, "2.6.4-dev.21", source))
                (source / filename).write_bytes(data)
                self.assertTrue(finalizer.import_verified_parent(cache, "2.6.4-dev.21", source))
                self.assertEqual((cache / filename).read_bytes(), data)
                (source / filename).write_bytes(b"tampered")
                with self.assertRaises(ValueError):
                    finalizer.import_verified_parent(cache, "2.6.4-dev.21", source)
                self.assertEqual((cache / filename).read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
