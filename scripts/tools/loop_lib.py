"""Shared reading of a run's proposal files. Used by the other tools here and by check.py."""
import glob
import os
import re
import sys

FIELDS = ['Area', 'Effort', 'Risk', 'Depends on', 'Seen at', 'Priority', 'Decision']
DECISIONS = ['Pending', 'Approved', 'Approved with changes', 'Rejected', 'Skipped', 'Later', 'Done', 'Cut']
ROW = re.compile(r'^\|\s*(\d+)\s*\|\s*\[(P-\d{3})\]\(([^)]*)\)\s*\|(.*)\|\s*$')


def loop_dir(argv=None):
    """The run's folder: the first argument that is a folder, else the parent of this script's folder."""
    for a in (argv if argv is not None else sys.argv[1:]):
        if os.path.isdir(a):
            return os.path.abspath(a)
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


CARD_LINES = [('question', 'Question'), ('why', 'Why'), ('confidence', 'Confidence'), ('your_part', 'Your part'),
              ('clashes', 'Clashes'), ('moves_date', 'Moves a date'), ('looks', 'Looks'), ('yes', 'Yes'), ('no', 'No'),
              # Questions an owner always asks: answered on the card.
              ('default', 'Default'), ('reached_from', 'Reached from'), ('remote_switch', 'Remote switch'), ('approved_by', 'Approved by')]
CONFIDENCE = re.compile(r'^(High|Medium|Low)\s*:\s*\S')


def parse_looks(line):
    """'A: big card | B: side panel' -> [{'k': 'A', 'label': 'big card'}, ...]. The first look is the recommended one."""
    out = []
    for part in [x.strip() for x in line.split('|') if x.strip()]:
        m = re.match(r'^([A-D])\s*[:.)]\s*(\S.*)$', part)
        out.append({'k': m.group(1), 'label': m.group(2).strip()} if m else {'k': '', 'label': part})
    return out


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def read_proposal(path):
    text = open(path, encoding='utf-8').read()
    lines = text.split('\n')
    name = os.path.basename(path)
    p = {'id': name[:5], 'file': name, 'path': path, 'text': text, 'lines': lines, 'problems': []}
    m = re.match(r'# (P-\d{3})(?: -)? (\S.*)$', lines[0]) if lines else None
    p['title'] = m.group(2).strip() if m and m.group(1) == p['id'] else ''
    if not p['title']:
        p['problems'].append('first line must be "# %s Short title"' % p['id'])
    m = re.search(r'^\*\*TL;DR:\*\* (\S.*)$', text, re.M)
    p['tldr'] = m.group(1).strip() if m else ''
    if not p['tldr']:
        p['problems'].append('TL;DR line missing')
    p['row'], p['row_line'] = {}, None
    for i, l in enumerate(lines):
        if l.startswith('| Area |'):
            head = cells(l)
            if head != FIELDS:
                p['problems'].append('table header must be: ' + ' | '.join(FIELDS))
            elif i + 2 < len(lines):
                vals = cells(lines[i + 2])
                if len(vals) == len(FIELDS):
                    p['row'], p['row_line'] = dict(zip(FIELDS, vals)), i + 2
                else:
                    p['problems'].append('table row has %d cells, needs %d' % (len(vals), len(FIELDS)))
            break
    else:
        p['problems'].append('field table missing')
    p['sections'] = {}
    current = None
    for l in lines:
        if l.startswith('## '):
            current = l[3:].strip()
            p['sections'][current] = []
        elif current is not None:
            p['sections'][current].append(l)
    p['sections'] = {k: '\n'.join(v).strip() for k, v in p['sections'].items()}
    p['depends'] = re.findall(r'P-\d{3}', p['row'].get('Depends on', '').split('(')[0])
    p['decision'] = p['row'].get('Decision', '')
    # The CEO card: a yes or no question, then Why and Confidence.
    for key, label in CARD_LINES:
        m = re.search(r'^\*\*%s:\*\* (\S.*)$' % re.escape(label), text, re.M)
        p[key] = m.group(1).strip() if m else ''
    p['looks_list'] = parse_looks(p['looks']) if p['looks'] else []
    if p['decision'] == 'Pending':
        for key, label in CARD_LINES[:4]:
            if not p[key]:
                p['problems'].append('card line "**%s:**" missing (see proposals/README.md, The card)' % label)
        if p['question'] and not p['question'].endswith('?'):
            p['problems'].append('Question must end with "?"')
        if len(p['question']) > 70:
            p['problems'].append('Question over 70 characters')
        if len(p['why']) > 140:
            p['problems'].append('Why line over 140 characters')
        if p['confidence'] and not CONFIDENCE.match(p['confidence']):
            p['problems'].append('Confidence must start with "High:", "Medium:" or "Low:" and then the reason')
        if len(p['confidence']) > 125:
            p['problems'].append('Confidence line over 125 characters (High, Medium or Low, then the reason in under 110)')
        if re.search(r'P-\d{3}', ' '.join(p[k] for k, _ in CARD_LINES)):
            p['problems'].append('card lines must not name proposal IDs')
        # A choice between looks gets one Approve button per look in the deck.
        if p['looks']:
            looks = p['looks_list']
            if not 2 <= len(looks) <= 4 or any(not x['k'] for x in looks):
                p['problems'].append('Looks line must be "A: label | B: label" with 2 to 4 looks, recommended first')
            elif [x['k'] for x in looks] != list('ABCD'[:len(looks)]):
                p['problems'].append('Looks must be lettered A, B, C, D in order')
            if any(len(x['label']) > 40 for x in looks):
                p['problems'].append('each look label must be under 40 characters (it sits on a button)')
        elif re.match(r'(?i)which\b', p['question']):
            p['problems'].append('a "Which ...?" question needs a **Looks:** line, so the deck shows one Approve button per look')
    return p


def read_all(base):
    props = {}
    for f in sorted(glob.glob(os.path.join(base, 'proposals', 'P-*.md'))):
        p = read_proposal(f)
        props[p['id']] = p
    return props


def read_index(base):
    """Returns (rows, changers). rows: dicts with id, area, decision, line number. changers: the text under
    'Decisions that change others'."""
    path = os.path.join(base, 'proposals', 'index.md')
    rows, changers, area, in_changers = [], [], '', False
    if not os.path.exists(path):
        return rows, ''
    for n, l in enumerate(open(path, encoding='utf-8').read().split('\n')):
        if l.startswith('## '):
            area = l[3:].strip()
            in_changers = area.lower().startswith('decisions that change')
            continue
        if in_changers and l.strip():
            changers.append(l.strip())
        m = ROW.match(l)
        if m:
            rest = cells('|' + m.group(4) + '|')
            rows.append({'id': m.group(2), 'link': m.group(3), 'area': area, 'decision': rest[-1], 'line': n})
    return rows, '\n'.join(changers)
