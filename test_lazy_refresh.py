#!/usr/bin/env python3
from pathlib import Path
import re

root = Path(__file__).parent
panel = (root / 'Panel.qml').read_text()
widget = (root / 'main.qml').read_text()
inject = re.search(r'  function injectPanel\(\) \{.*?\n  \}', widget, re.S).group()
assert 'refresh' not in inject, 'injecting the panel must not refresh the registry'
assert not re.search(r'Component\.onCompleted\s*:\s*(?:\{[^}]*\brefresh\b|(?:Qt\.callLater\()?refresh)', panel, re.S), 'panel load must not refresh the registry'
assert not re.search(r'onRegistryChanged\s*:\s*(?:\{[^}]*\brefresh\b|refresh\s*\()', panel, re.S), 'registry injection must not refresh'
toggle = re.search(r'  function togglePanel\(\) \{.*?\n  \}', widget, re.S).group()
assert 'refresh' in toggle and 'opened' in toggle, 'opening the panel should request a refresh'
print('PASS: registry refresh is deferred until the panel is opened')
