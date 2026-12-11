#!/usr/bin/env python3
"""Compact diagnostic output; never substitutes for a verification result."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

PATTERN = re.compile(r"\b(?:fatal|exception|error|failed|failure|warning|warn|anr)\b|\b[EW]/|\s[EW]\s", re.I)

def summarize(path, limit=20):
    counts = Counter()
    examples = {}
    digest = hashlib.sha256()
    lines = size = 0
    with path.open("rb") as stream:
        for raw in stream:
            digest.update(raw)
            size += len(raw)
            lines += 1
            line = raw.decode("utf-8", errors="replace").rstrip()
            if PATTERN.search(line):
                key = line
                counts[key] += 1
                if len(examples) < limit and key not in examples:
                    examples[key] = lines
    return {"sha256": digest.hexdigest(), "bytes": size, "lines": lines,
            "matched_lines": sum(counts.values()), "distinct_matches": len(counts),
            "omitted_distinct_matches": len(counts)-len(examples),
            "examples": [{"line": n, "count": counts[k], "text": k[:500],
                          "truncated": len(k)>500} for k,n in examples.items()],
            "diagnostic_only": True}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be nonnegative")
    print(json.dumps(summarize(args.log, args.limit), ensure_ascii=True, indent=2))

if __name__ == "__main__":
    main()
