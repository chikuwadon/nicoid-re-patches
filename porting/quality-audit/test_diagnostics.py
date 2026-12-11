import hashlib
import tempfile
import unittest
from pathlib import Path
from compact_log import summarize
from diagnostic_cache import DiagnosticCache
from ci_summary import summarize as ci_summary

class DiagnosticsTest(unittest.TestCase):
    def test_log_and_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "log"
            raw = b"12-12 01:00:00.001 E/test: error\n12-12 01:00:00.002 E/test: error\n    at example.method(File.java:1)\n"
            path.write_bytes(raw)
            report = summarize(path)
            self.assertEqual(report["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(report["lines"], 3)
            self.assertEqual(report["matched_lines"], 2)
            self.assertEqual(report["distinct_matches"], 1)
            self.assertEqual(report["examples"][0]["trace_lines"], 1)
            self.assertEqual(summarize(path, 0)["omitted_distinct_matches"], 1)
            with self.assertRaises(ValueError):
                summarize(path, -1)
            cache = DiagnosticCache()
            sha = "a" * 40
            self.assertFalse(cache.report(path, sha)[1])
            self.assertTrue(cache.report(path, sha)[1])
            self.assertFalse(cache.report(path, sha, 0)[1])
            self.assertFalse(cache.report(path, "b" * 40)[1])
            path.write_bytes(raw + b"warning\n")
            self.assertFalse(cache.report(path, sha)[1])

    def test_ci(self):
        sha = "a" * 40
        self.assertFalse(ci_summary([], sha)["all_returned_success"])
        run = {"headSha": sha, "status": "in_progress", "conclusion": ""}
        self.assertFalse(ci_summary([run], sha)["all_returned_success"])
        run.update(status="completed", conclusion="success")
        result = ci_summary([run], sha)
        self.assertTrue(result["all_returned_success"])
        self.assertFalse(result["required_checks_verified"])
        run["conclusion"] = "failure"
        self.assertFalse(ci_summary([run], sha)["all_returned_success"])
        with self.assertRaises(ValueError):
            ci_summary([run], "b" * 40)

if __name__ == "__main__":
    unittest.main()
