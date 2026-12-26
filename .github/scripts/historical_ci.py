#!/usr/bin/env python3
"""Select historical replay. Unknown or unverified inputs always replay.

Only the dev push route may reuse an earlier successful historical check.
No private artifact, cache marker or user-controlled commit message is trusted.
"""
import json
import os
from pathlib import Path
import re
import subprocess

PRIVATE = re.compile(r"porting/revisions/v2\.6\.4-dev\.([3-9]|[1-9][0-9]+)/.+")
VERSION = re.compile(rb"(?m)^version\s*=\s*2\.6\.4-dev\.(?:[3-9]|[1-9][0-9]+)[ \t]*$")
SHA = re.compile(r"[a-f0-9]{40}")


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def equivalent(base, head):
    """Only brand-new private revision directories and version-only edits are isolated."""
    rows = git("diff", "--no-renames", "--name-status", "-z", base, head).decode().split("\0")
    rows.pop()
    if len(rows) % 2:
        return False
    for status, path in zip(rows[::2], rows[1::2]):
        match = PRIVATE.fullmatch(path)
        if status == "A" and match:
            # Never treat additions to an existing revision as isolated.
            directory = path.split("/", 3)[:3]
            if git("ls-tree", base, "--", "/".join(directory)).strip():
                return False
        elif status == "M" and path == "gradle.properties":
            old, new = (git("show", f"{ref}:{path}") for ref in (base, head))
            if not VERSION.search(old) or not VERSION.search(new):
                return False
            if VERSION.sub(b"version = PRIVATE", old) != VERSION.sub(b"version = PRIVATE", new):
                return False
        else:
            return False
    return True


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", path], timeout=20))


def choose(job):
    head = os.environ.get("GITHUB_SHA", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if (os.environ.get("GITHUB_EVENT_NAME") != "push" or
            os.environ.get("GITHUB_REF") != "refs/heads/dev" or not SHA.fullmatch(head)):
        return None
    try:
        runs = api(f"repos/{repo}/actions/workflows/private-build.yml/runs?branch=dev&event=push&status=success&per_page=5")
        for run in runs["workflow_runs"]:
            base = run["head_sha"]
            if not SHA.fullmatch(base) or base == head or run["head_repository"]["full_name"] != repo:
                continue
            jobs = api(f"repos/{repo}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs?per_page=100")
            if not any(j["name"] == job and j["conclusion"] == "success" for j in jobs["jobs"]):
                continue
            subprocess.run(["git", "fetch", "--no-tags", "--depth=1", "origin", base],
                           check=True, timeout=30, stdout=subprocess.DEVNULL)
            if equivalent(base, head):
                return base, run["id"]
        return None
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


if __name__ == "__main__":
    import sys
    proof = choose(sys.argv[1])
    if proof:
        message = f"Historical replay not required: isolated inputs unchanged from {proof[0]}, successful run {proof[1]}."
    else:
        message = "Historical replay required: manual run, changed/unknown inputs, or no verified prior run."
    print(message)
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        print(f"replay={'false' if proof else 'true'}", file=f)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        print(message, file=f)
