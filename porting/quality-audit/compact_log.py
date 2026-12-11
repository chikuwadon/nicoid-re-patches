#!/usr/bin/env python3
"""Compact diagnostic output; never substitutes for a verification result."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

PATTERN = re.compile(r"\b(?:fatal|exception|error|failed|failure|warning|warn|anr)\b|\b[EW]/|\s[EW]\s", re.I)

TIMESTAMP = re.compile(r'^(?:\d{4}-)?\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+\s+')

def summarize(path, limit=20):
    if limit < 0:
        raise ValueError('limit must be nonnegative')
    counts = Counter()
    examples = {}
    digest = hashlib.sha256()
    lines = size = 0
    active = None
    traces = {}
    trace_counts = Counter()
    with path.open("rb") as stream:
        for raw in stream:
            digest.update(raw)
            size += len(raw)
            lines += 1
            line = raw.decode("utf-8", errors="replace").rstrip()
            normalized = TIMESTAMP.sub('', line)
            if active is not None and re.match(r'^\s*(?:at\s+|Caused by:|Suppressed:|\.\.\. \d+ more)', normalized):
                trace_counts[active] += 1
                if len(traces[active]) < 8:
                    traces[active].append({'line': lines, 'text': normalized[:500]})
            else:
                active = None
            if PATTERN.search(line):
                key = TIMESTAMP.sub('', line)
                counts[key] += 1
                if len(examples) < limit and key not in examples:
                    examples[key] = lines
                    traces[key] = []
                if key in examples:
                    active = key
    return {"sha256": digest.hexdigest(), "bytes": size, "lines": lines,
            "matched_lines": sum(counts.values()), "distinct_matches": len(counts),
            "omitted_distinct_matches": len(counts)-len(examples),
            "examples": [{"line": n, "count": counts[k], "text": k[:500],
                          "truncated": len(k)>500, "trace": traces[k], "trace_lines": trace_counts[k]} for k,n in examples.items()],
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
