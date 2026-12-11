#!/usr/bin/env python3
"""In-memory diagnostic cache, never used for release or mandatory checks."""
import hashlib
import json
import sys
from pathlib import Path
from compact_log import summarize

class DiagnosticCache:
    def __init__(self):
        self.entries = {}

    def report(self, path, sha, limit=20):
        import re
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ValueError("full commit SHA required")
        path = Path(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        key = (digest, sha, limit, sys.version,
               hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               hashlib.sha256(Path(sys.modules[summarize.__module__].__file__).read_bytes()).hexdigest())
        if key in self.entries:
            return json.loads(self.entries[key]), True
        report = summarize(path, limit)
        if report["sha256"] != digest:
            raise ValueError("input changed during analysis")
        self.entries[key] = json.dumps(report)
        return report, False
