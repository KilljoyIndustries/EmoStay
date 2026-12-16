"""Build a compact English catalog from Unicode emoji-test.txt on stdin."""
import sys, json, re
entries = []
for line in sys.stdin:
    if line.startswith('# group:'):
        group = line.split(': ',1)[1].strip()
    elif '; fully-qualified' in line:
        glyph, name = re.search(r'# (\S+) E[\d.]+ (.+)', line).groups()
        entries.append([glyph, name, group])
assert len(entries)>3000
json.dump(entries, sys.stdout, ensure_ascii=False)
