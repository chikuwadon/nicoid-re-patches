#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
bash "$here/../v2.7.3-dev.105/test_current.sh" "$@"
python3 -B "$here/tests/test_current_owner.py"
