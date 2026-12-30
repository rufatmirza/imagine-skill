#!/usr/bin/env python3
"""Builds <fit>/deck.html: the CEO review as a deck of cards, one proposal per screen, picture first,
with big Accept, Reject, Skip and Change buttons. Picks are saved by tools/ceo_server.py
into picks.json and picks.txt (the format apply_picks.py reads).
   python3 <fit>/tools/build_ceo_deck.py [run folder] [--title "the product"] [--pending]
A proposal with **Question:** lines shows as a yes or no card (question, Why, Confidence, Clashes, Your part, Moves a date;
old proposals with Yes and No lines and no Why show those instead);
a **Looks:** line splits Approve into one button per look (Approve A, Approve B, ...);
older proposals without them fall back to the title, TL;DR and chips. --pending shows only Pending proposals."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_lib import loop_dir, read_all, read_index  # noqa: E402

args = sys.argv[1:]
title = 'the product'
pending_only = '--pending' in args
if pending_only:
    args.remove('--pending')
if '--title' in args:
    i = args.index('--title')
    title = args[i + 1]
    del args[i:i + 2]
base = loop_dir(args)
props = read_all(base)
rows, changers = read_index(base)

SIZE = {'S': 'Small', 'M': 'Medium', 'L': 'Large'}


def clean(s):
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'\1', s)
    return re.sub(r'`([^`]*)`', r'\1', s).strip()


def first_line(text):
    for l in text.split('\n'):
        if l.strip() and not l.startswith('!['):
            return clean(l.strip().lstrip('- '))
    return ''


change_of = {}
for l in changers.split('\n'):
    ids = re.findall(r'\*\*(.+?)\*\*', l)
    if ids:
        text = clean(re.sub(r'^\s*-\s*\*\*.+?\*\*\s*', '', l))
        for i in re.findall(r'P-\d{3}', ids[0]):
            change_of.setdefault(i, text)

cards = []
for r in rows:
    p = props.get(r['id'])
    if not p:
        continue
    if pending_only and p.get('decision', 'Pending') != 'Pending':
        continue
    row = p['row']
    dep = row.get('Depends on', 'none')
    conf = re.match(r'^(High|Medium|Low)\s*:\s*(.*)$', p.get('confidence', ''))
    cards.append({
        'id': p['id'], 'title': clean(p['title']), 'tldr': clean(p['tldr']),
        'area': re.sub(r':.*', '', r['area']).strip(), 'effort': SIZE.get(row.get('Effort', ''), row.get('Effort', '')),
        'risk': row.get('Risk', ''), 'priority': row.get('Priority', ''),
        'needs': '' if dep.lower() == 'none' else dep, 'why': first_line(p['sections'].get('Why it matters', '')),
        'changes': change_of.get(p['id'], ''), 'file': 'proposals/' + p['file'],
        'question': clean(p.get('question', '')), 'yes': clean(p.get('yes', '')), 'no': clean(p.get('no', '')),
        'why_line': clean(p.get('why', '')), 'clashes': clean(p.get('clashes', '')),
        'conf_level': conf.group(1) if conf else '', 'conf_reason': clean(conf.group(2)) if conf else '',
        'your_part': clean(p.get('your_part', '')), 'moves_date': clean(p.get('moves_date', '')),
        'default': clean(p.get('default', '')), 'reached_from': clean(p.get('reached_from', '')),
        'remote_switch': clean(p.get('remote_switch', '')), 'approved_by': clean(p.get('approved_by', '')),
        'looks': [{'k': x['k'], 'label': clean(x['label'])} for x in p.get('looks_list', [])],
        'img': 'visuals/%s.png' % p['id'] if os.path.exists(os.path.join(base, 'visuals', p['id'] + '.png')) else '',
    })

summary = []
path = os.path.join(base, 'ceo-summary.md')
if os.path.exists(path):
    summary = [clean(re.sub(r'^\s*(\d+\.|-)\s*', '', l)) for l in open(path, encoding='utf-8').read().split('\n')
               if l.strip() and not l.startswith('#')]
chart = 'visuals/value-effort.png' if os.path.exists(os.path.join(base, 'visuals', 'value-effort.png')) else ''

page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deck_template.html'), encoding='utf-8').read()
page = page.replace('__TITLE__', title.replace('<', '')).replace('/*@DATA*/', 'const CARDS = %s;\nconst SUMMARY = %s;\nconst CHART = %s;' % (
    json.dumps(cards, ensure_ascii=False), json.dumps(summary, ensure_ascii=False), json.dumps(chart)))
open(os.path.join(base, 'deck.html'), 'w', encoding='utf-8').write(page)
print('wrote deck.html (%d cards)' % len(cards))
