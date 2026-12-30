#!/usr/bin/env python3
"""Checks every proposal file, its visual, the index order and the writing rules.
   python3 <fit>/tools/check_proposals.py [run folder]
Prints the problems and exits 1 if there are any. Run it after every group of cards."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_lib import DECISIONS, loop_dir, read_all, read_index  # noqa: E402

base = loop_dir()
probs = []
props = read_all(base)
rows, _ = read_index(base)

# Questions owners ask again and again, so the card answers them. A run can add rules of its own in card-rules.json:
# [{"line": "Approved by", "when": "regex over question, TL;DR and proposal", "why": "medical content needs a doctor"}].
RULES = [
    {'line': 'Reached from', 'area': r'(?i)^new screen', 'why': 'a new screen says where it is opened from'},
    {'line': 'Default', 'when': r'(?i)\b(add|new|let)\b.*\b(switch|toggle|options?|choices?|preferences?)\b', 'scope': 'card',
     'why': 'a new switch or choice states its default'},
    {'line': 'Remote switch', 'when': r'(?i)\b(paywall|trial|free week|prices?|pricing|discount)\b', 'scope': 'card',
     'why': 'a paywall or price change can be turned off from the server (Apple may object)'},
]
extra = os.path.join(base, 'card-rules.json')
if os.path.exists(extra):
    RULES += json.load(open(extra, encoding='utf-8'))
BASIS = re.compile(r'(?i)\b(HIG|Apple|Google|Material|NN/?g|Baymard|study|studies|research|guideline|standard|you said|your words|you asked|you approved|approved in|your data|reviews?|\d)')


def card_rules(p, bad):
    card = ' '.join([p['question'], p['tldr']])
    full = card + ' ' + p['sections'].get('Proposal', '')
    for r in RULES:
        hit = re.search(r['area'], p['row'].get('Area', '')) if r.get('area') else re.search(r['when'], card if r.get('scope') == 'card' else full)
        if hit and not p.get(r['line'].lower().replace(' ', '_')) and not re.search(r'^\*\*%s:\*\* \S' % re.escape(r['line']), p['text'], re.M):
            bad('needs a "**%s:**" line: %s' % (r['line'], r['why']))
    conf = re.match(r'^(High|Medium|Low)\s*:\s*(.*)$', p['confidence'])
    if conf and re.search(r'(?i)\btaste\b', conf.group(2)) and not p['looks']:
        bad('a taste call is asked as a pick between looks: make it a "Which ...?" card with a **Looks:** line, today\'s look as one of them')
    if conf and conf.group(1) == 'High':
        reason = conf.group(2)
        seen = p['row'].get('Seen at', '')
        if seen and seen.lower() != 'none':
            reason = re.sub(re.escape(seen), '', reason, flags=re.I)
        if not BASIS.search(reason):
            bad('High confidence needs a basis beyond the product that showed it: words of the owner, numbers or a named source')

for pid, p in props.items():
    def bad(msg, pid=pid):
        probs.append('%s: %s' % (pid, msg))
    for m in p['problems']:
        bad(m)
    row = p['row']
    if row:
        if row['Effort'] not in ('S', 'M', 'L'):
            bad('Effort must be S, M or L, is "%s"' % row['Effort'])
        if row['Risk'] not in ('low', 'med', 'high'):
            bad('Risk must be low, med or high, is "%s"' % row['Risk'])
        if row['Priority'] not in ('High', 'Medium', 'Low'):
            bad('Priority must be High, Medium or Low, is "%s"' % row['Priority'])
        if row['Decision'] not in DECISIONS:
            bad('Decision "%s" is not one of: %s' % (row['Decision'], ', '.join(DECISIONS)))
        if not row['Area']:
            bad('Area is empty')
    if p['decision'] != 'Cut':
        if '![%s](../visuals/%s.png)' % (pid, pid) not in p['text']:
            bad('visual not embedded as ![%s](../visuals/%s.png)' % (pid, pid))
        elif not os.path.exists(os.path.join(base, 'visuals', pid + '.png')):
            bad('visual PNG missing: visuals/%s.png' % pid)
        for s in ('Problem', 'Proposal', 'Why it matters', 'Cost and risks', 'Decision'):
            if s not in p['sections']:
                bad('section missing: ## ' + s)
        for s in ('Problem', 'Proposal', 'Why it matters'):
            if s in p['sections'] and not p['sections'][s]:
                bad('section is empty: ## ' + s)
    elif not p['sections'].get('Decision'):
        bad('a Cut proposal needs a line under ## Decision saying why or where it was merged')
    if p['decision'] == 'Pending':
        card_rules(p, bad)
    for d in p['depends']:
        if d not in props:
            bad('depends on %s, which does not exist' % d)
        elif props[d]['decision'] == 'Cut' and p['decision'] != 'Cut':
            bad('depends on %s, which was cut' % d)

# Dependency cycles.
state = {}


def visit(n, path):
    state[n] = 1
    for d in props[n]['depends']:
        if d in props and state.get(d) == 1:
            probs.append('dependency cycle: ' + ' > '.join(path + [n, d]))
        elif d in props and not state.get(d):
            visit(d, path + [n])
    state[n] = 2


for n in props:
    if not state.get(n):
        visit(n, [])

# The index: every live proposal once, same decision as the file, dependencies first.
if props or rows:
    order = [r['id'] for r in rows]
    live = sorted(pid for pid, p in props.items() if p['decision'] != 'Cut')
    for pid in live:
        if pid not in order:
            probs.append('index: %s has no row' % pid)
    for pid in sorted(set(order)):
        if order.count(pid) > 1:
            probs.append('index: %s has more than one row' % pid)
        if pid not in props:
            probs.append('index: %s has a row but no file' % pid)
        elif props[pid]['decision'] == 'Cut':
            probs.append('index: %s is Cut and must leave the index' % pid)
    pos = {pid: i for i, pid in enumerate(order)}
    for r in rows:
        p = props.get(r['id'])
        if not p:
            continue
        if r['decision'] != p['decision']:
            probs.append('index: %s says "%s", its file says "%s"' % (r['id'], r['decision'], p['decision']))
        if r['link'] != p['file']:
            probs.append('index: %s links to "%s", the file is "%s"' % (r['id'], r['link'], p['file']))
        for d in p['depends']:
            if d in pos and pos[d] > pos[r['id']]:
                probs.append('index order: %s comes after %s, which depends on it' % (d, r['id']))

# Writing rules.
texts = [os.path.join('proposals', p['file']) for p in props.values()]
texts += ['proposals/index.md', 'ceo-summary.md']
for rel in texts:
    path = os.path.join(base, rel)
    if not os.path.exists(path):
        continue
    hits = [str(i + 1) for i, l in enumerate(open(path, encoding='utf-8').read().split('\n')) if re.search('[–—]', l)]
    if hits:
        probs.append('%s: em or en dash on line %s' % (rel, ', '.join(hits[:8])))

if probs:
    print('\n'.join(probs))
    print('%d problem(s)' % len(probs))
    sys.exit(1)
count = {}
for p in props.values():
    count[p['decision']] = count.get(p['decision'], 0) + 1
print('OK: %d proposals (%s), index in dependency order' % (len(props), ', '.join('%d %s' % (v, k) for k, v in sorted(count.items())) or 'none yet'))
