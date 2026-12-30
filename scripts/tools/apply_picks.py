#!/usr/bin/env python3
"""Records the CEO's picks in the proposal files and the index.
   python3 <fit>/tools/apply_picks.py <fit>/picks.txt [run folder]     (or pipe the picks in)
Each line of the picks: "P-003: Approve", "P-002: Approve: look B", "P-004: Approve with changes: bigger button", "P-005: Reject",
"P-006: Skip", "P-007: Later: March". That is the text the deck's pick server writes. Lines that do not look like a pick are ignored.
A "Approve with changes" pick with no note stops the run before anything is written: ask what should change."""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_lib import cells, loop_dir, read_all, read_index  # noqa: E402

PICK = re.compile(r'^\W*(P-\d{3})\s*[:\-]\s*(approved? with changes|approved?|reject(?:ed)?|skip(?:ped)?|later)\s*(?:[:\-]\s*(.*))?$', re.I)


def decision_for(word):
    w = word.lower()
    if 'changes' in w:
        return 'Approved with changes'
    if w == 'later':
        return 'Later'
    return 'Approved' if w.startswith('approve') else 'Rejected' if w.startswith('reject') else 'Skipped'


argv = sys.argv[1:]
files = [a for a in argv if os.path.isfile(a)]
base = loop_dir([a for a in argv if os.path.isdir(a)])
source = open(files[0], encoding='utf-8').read() if files else sys.stdin.read()
picks = {}
for line in source.split('\n'):
    m = PICK.match(line.strip())
    if m:
        picks[m.group(1).upper()] = (decision_for(m.group(2)), (m.group(3) or '').strip())
if not picks:
    sys.exit('No picks found. Expected lines like "P-003: Approve".')
nonote = sorted(pid for pid, (d, note) in picks.items() if d == 'Approved with changes' and not note)
if nonote:
    sys.exit('Approve with changes but no note, so nothing was recorded. Ask what should change for: ' + ', '.join(nonote))

props = read_all(base)
today = datetime.date.today().isoformat()
unknown = [pid for pid in picks if pid not in props]
done = {}
looks_picked = {}
for pid, (decision, note) in sorted(picks.items()):
    p = props.get(pid)
    if not p or p['row_line'] is None:
        continue
    lines = p['lines']
    vals = cells(lines[p['row_line']])
    vals[-1] = decision
    lines[p['row_line']] = '| ' + ' | '.join(vals) + ' |'
    look = re.fullmatch(r'(?i)look ([A-D])', note)
    if decision == 'Approved' and look:
        record = '**Approved, look %s** on %s.' % (look.group(1).upper(), today)
        looks_picked[pid] = look.group(1).upper()
    else:
        record = '**%s** on %s.%s' % (decision, today, (' Note: ' + note) if note else '')
    heads = [i for i, l in enumerate(lines) if l.strip() == '## Decision']
    if heads:
        start = heads[-1] + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith('## ')), len(lines))
        lines[start:end] = ['', record, '']
    else:
        lines += ['', '## Decision', '', record, '']
    open(p['path'], 'w', encoding='utf-8').write('\n'.join(lines).rstrip('\n') + '\n')
    done[pid] = decision

index = os.path.join(base, 'proposals', 'index.md')
rows, _ = read_index(base)
if rows:
    lines = open(index, encoding='utf-8').read().split('\n')
    for r in rows:
        if r['id'] in done:
            vals = cells(lines[r['line']])
            vals[-1] = done[r['id']]
            lines[r['line']] = '| ' + ' | '.join(vals) + ' |'
    open(index, 'w', encoding='utf-8').write('\n'.join(lines))

props = read_all(base)
count = {}
for p in props.values():
    count[p['decision']] = count.get(p['decision'], 0) + 1
print('Recorded %d picks. Now: %s.' % (len(done), ', '.join('%d %s' % (v, k) for k, v in sorted(count.items()))))
for pid in unknown:
    print('Unknown proposal, ignored: ' + pid)
if looks_picked:
    print('Looks picked: ' + ', '.join('%s %s' % (k, v) for k, v in sorted(looks_picked.items())))
    other = [pid for pid, v in sorted(looks_picked.items()) if v != 'A']
    if other:
        print('Picked a look other than the recommended A, rewrite the proposal to build that look: ' + ', '.join(other))
changed = [pid for pid, d in done.items() if d == 'Approved with changes']
if changed:
    print('Approved with changes, rewrite the proposal text to match the note: ' + ', '.join(sorted(changed)))
for pid, p in sorted(props.items()):
    if p['decision'] in ('Approved', 'Approved with changes'):
        for d in p['depends']:
            if d in props and props[d]['decision'] in ('Rejected', 'Skipped', 'Later', 'Pending', 'Cut'):
                print('Dependency break: %s is approved but needs %s, which is %s.' % (pid, d, props[d]['decision']))
