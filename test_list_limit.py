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

# Run the actual QML parser with a colliding 128-character ID prefix.
parser = re.search(r'  function applyPluginList\(raw\) \{.*?\n  \}', panel, re.S)
assert parser, 'applyPluginList not found'
script = '''
var plugins = [], statusMessage = "", _maxPlugins = 256, _maxField = 160, _maxDesc = 500;
var root = { words: (es, en) => en };
function _trunc(v, n) { var s = String(v == null ? "" : v); return s.length > n ? s.slice(0, n) : s }
''' + parser.group(0) + '''
var prefix = "a".repeat(128);
applyPluginList(JSON.stringify([{id: prefix}, {id: prefix + "x"}]));
if (plugins.length !== 1 || plugins[0].id !== prefix)
  throw new Error("long ID was not rejected: " + JSON.stringify(plugins));
console.log("PASS: long ID collision rejected; exact-length ID preserved");
'''
subprocess.run(['node', '-e', script], check=True)
