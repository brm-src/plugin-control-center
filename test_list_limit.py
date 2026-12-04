#!/usr/bin/env python3
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

panel = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('Panel.qml')).read_text()
match = re.search(r'id: listProcess\s+(?://[^\n]*\n\s*)?command: (\[[^\n]+\])', panel)
assert match, 'listProcess command not found'
command = json.loads(match.group(1))
with tempfile.TemporaryDirectory() as tmp:
    fake = Path(tmp) / 'omarchy-shell'
    fake.write_text('#!/bin/sh\nprintf \'[{"name":"\'\nhead -c 2000000 /dev/zero | tr "\\0" x\nprintf \'"}]\'\n')
    fake.chmod(0o755)
    env = dict(os.environ, PATH=tmp + os.pathsep + os.environ['PATH'])
    result = subprocess.run(command, env=env, capture_output=True)
    assert len(result.stdout) <= 1048576, len(result.stdout)
    try:
        json.loads(result.stdout)
    except (ValueError, UnicodeDecodeError):
        pass
    else:
        raise AssertionError('truncated JSON was accepted')
    print(f'PASS: oversized JSON capped at {len(result.stdout)} bytes and rejected')
