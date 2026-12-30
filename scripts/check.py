#!/usr/bin/env python3
"""
imagine check: the gates between the steps. Each prints its problems and exits 1 if there are any.

  check.py status <fit>             what is done and what comes next
  check.py decided <fit> [<product folder>]  everything that is there or was decided -> fit/decided.md, titles only for the studios -> studio/already.md
  check.py panel <fit>              the brief has its subject and guesses, ten studios, ten different people; makes the light screenshots
  check.py pitches <fit> [--only ines]   every studio brought its wide list, ideas and sketches -> studio/wall.md, wall.png
  check.py table <fit>              gives every idea three studios that must answer it -> studio/talk/assign.json
  check.py talk <fit> [--only ines] every assigned idea was answered
  check.py drafts <fit> [--only ines]    every idea has a state, joins agree on both sides -> wall.md, wall.png again
  check.py blind <fit> [--again]    takes the names off, shuffles, two reviewers per idea -> studio/review/ (--again: the repaired ideas)
  check.py verdicts <fit>           both reviewers' words together: in, out, or one repair -> repair.json, survivors.jsonl, cut.md
  check.py plan <fit>               survivors that are not repeats, and one card of fixes per screen -> fit/plan.json, studio/cut.md
  check.py index <fit>              proposals/index.md and ceo-summary.md
  check.py clear <fit> [--again]    gives every card to a fresh reader -> studio/clear/ (--again: the ones that were not clear, redrawn)
  check.py clear-done <fit>         what the readers did not understand
  check.py dupes|dupes-done|cardlist|clashes|clashes-done <fit>   cards that say the same or clash (cards.py)

<fit> is the folder init_run.py made. The studios' work is in <fit>/studio.
"""
import glob
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cards as ins  # noqa: E402
from cards import bad, cell, dump, finish, lines_of, load, probs  # noqa: E402

FIELDS = ('title', 'what', 'where', 'for', 'weak', 'sketch')
ATTACKS = ('generic', 'useful', 'usable', 'buildable', 'better')
ROUNDS = ('r1', 'r2', 'repair')
WIDE = 12
BATCH = 6


def studios():
    text = open(os.path.join(HERE, '..', 'references', 'studios.md'), encoding='utf-8').read()
    return dict(re.findall(r'^\| `([a-z]+)` \| (\w+) \|', text, re.M))


def rows(path):
    return [o for _, o in lines_of(path)] if os.path.exists(path) else []


def panel(st):
    p = load(os.path.join(st, 'panel.json'))
    if not p:
        sys.exit('No studio/panel.json. Step 1 writes it.')
    return p


def owner(i):
    return str(i).split('-')[0]


def check_idea(st, o, tag):
    for k in FIELDS:
        if not str(o.get(k) or '').strip():
            bad('%s: "%s" is empty' % (tag, k))
    if o.get('sketch') and not os.path.exists(os.path.join(st, 'sketches', str(o['sketch']))):
        bad('%s: no picture at studio/sketches/%s' % (tag, o['sketch']))
    t = o.get('today') or 'none'
    if t != 'none' and not os.path.exists(os.path.join(st, '..', 'screenshots', 'before', t)):
        bad('%s: "today" is not a picture in screenshots/before: %s' % (tag, t))
    if re.search('[–—]', ' '.join(str(o.get(k, '')) for k in FIELDS)):
        bad('%s: em or en dash' % tag)


def latest(st, upto=None):
    """id -> the newest version of every idea, with its state. Later rounds win, field by field."""
    out = {}
    for path in sorted(glob.glob(os.path.join(st, 'pitches', '*.jsonl'))):
        for o in rows(path):
            if o.get('kind') == 'idea' and o.get('id'):
                out[o['id']] = dict(o, state='kept')
    for r in ROUNDS:
        for path in sorted(glob.glob(os.path.join(st, 'drafts', r, '*.jsonl'))):
            for o in rows(path):
                if o.get('id') in out:
                    out[o['id']].update({k: v for k, v in o.items() if v not in (None, '')})
        if r == upto:
            break
    return out


def alive(ideas):
    return {k: o for k, o in ideas.items() if o['state'] not in ('joined', 'dropped')}


def wall(st, ideas, title):
    live = alive(ideas)
    out = ['# The wall: %s' % title, '', 'Every idea on the table. Look at the pictures: four on a sheet in `studio/small/wall-1.jpg` and up, one by one in `studio/small/`. Do not open the big PNG files: too many of them hang a session.', '']
    for k in sorted(live):
        o = live[k]
        out += ['## %s: %s' % (k, o['title']), '', '- Picture: `studio/small/%s.jpg`. Screen: %s' % (os.path.splitext(o['sketch'])[0], o['where']), '- %s' % o['what'],
                '- For: %s' % o['for'], '- Weak side: %s' % o['weak'], '']
    open(os.path.join(st, 'wall.md'), 'w', encoding='utf-8').write('\n'.join(out))
    pics = [os.path.join(st, 'sketches', live[k]['sketch']) for k in sorted(live)]
    if pics:
        subprocess.run([sys.executable, os.path.join(HERE, 'sketch.py'), 'sheet', os.path.join(st, 'wall.png')] + pics, check=True, stdout=subprocess.DEVNULL)
        for old in glob.glob(os.path.join(st, 'small', 'wall-*.jpg')):
            os.remove(old)
        sketch('light', os.path.join(st, 'small'), *pics)
        sketch('fours', os.path.join(st, 'small'), *pics)


def sketch(*a):
    subprocess.run([sys.executable, os.path.join(HERE, 'sketch.py')] + list(a), check=True, stdout=subprocess.DEVNULL)


# --- the studios -------------------------------------------------------------

def subjects():
    text = open(os.path.join(HERE, '..', 'references', 'subjects.md'), encoding='utf-8').read()
    return re.findall(r'^## `([a-z]+)`', text, re.M)


def light_shots(fit):
    shots = sorted(p for e in ('png', 'jpg', 'jpeg') for p in glob.glob(os.path.join(glob.escape(fit), 'screenshots', 'before', '*.' + e)))
    small = os.path.join(fit, 'screenshots', 'small')
    sheets = glob.glob(os.path.join(glob.escape(small), 'all-*.jpg'))
    if shots and not (sheets and min(map(os.path.getmtime, sheets)) > max(map(os.path.getmtime, shots))):
        sketch('light', small, *shots)
        for old in sheets:
            os.remove(old)
        for n in range(0, len(shots), 10):                      # everything at one look: opening 48 pictures one by one was most of a studio's round
            png = os.path.join(small, 'all-%d.png' % (n // 10 + 1))
            sketch('sheet', png, *shots[n:n + 10])
            sketch('light', small, png)
            os.remove(png)
    return len(shots)


def cmd_panel(fit, st, only):
    want, p = studios(), panel(st)
    path = os.path.join(st, 'brief.md')
    brief = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    m = re.search(r'^Subject: *`?([a-z]+)', brief, re.M)
    if not m or m.group(1) not in subjects():
        bad('brief.md needs a line "Subject: <one of %s>"' % ', '.join(subjects()))
    asked = re.search(r'^Asked: *(yes|no)\b', brief, re.M)
    guesses = re.findall(r'^Guess: *\S.*$', brief, re.M)
    if not asked:
        bad('brief.md needs a line "Asked: yes" (the owner answered your questions) or "Asked: no"')
    elif asked.group(1) == 'no' and len(guesses) != 3:
        bad('brief.md: nobody asked the owner, so it needs three lines "Guess: ...", has %d' % len(guesses))
    if not os.path.exists(os.path.join(st, 'already.md')):
        bad('studio/already.md is missing. Run "check.py decided" first: the studios look up their ideas in it')
    also = os.path.join(fit, 'fit', 'also.md')
    if m and m.group(1) == 'social' and not (os.path.exists(also) and re.search(r'^- \S', open(also, encoding='utf-8').read(), re.M)):
        bad('fit/also.md needs the Reels and posts that are already made, one "- " line each. No deck knows about them')
    got = [x.get('studio') for x in p]
    for s in got:
        if s not in want:
            bad('panel.json: %s is not in references/studios.md' % s)
        if got.count(s) > 1:
            bad('panel.json: %s is there twice' % s)
    for s in want:
        if s not in got:
            bad('panel.json: %s is missing' % s)
    seen = {}
    for x in p:
        who = x.get('person', '')
        if len(who.split()) < 8:
            bad('panel.json %s: "person" needs a real person, not a label' % x.get('studio'))
        if not x.get('moment'):
            bad('panel.json %s: "moment" is empty' % x.get('studio'))
        if who in seen:
            bad('panel.json: %s and %s design for the same person' % (seen[who], x.get('studio')))
        seen[who] = x.get('studio')
    shots = light_shots(fit)
    finish('OK: %d studios, %d people, %d light screenshots.' % (len(got), len(seen), shots))


def cmd_pitches(fit, st, only):
    names = [only] if only else [x['studio'] for x in panel(st)]
    n = f = 0
    for s in names:
        wide = os.path.join(st, 'pitches', s + '-wide.md')
        text = open(wide, encoding='utf-8').read() if os.path.exists(wide) else ''
        k = len(re.findall(r'\(obvious: *\d+\)', text))
        if k < WIDE:
            bad('%s: %d directions in pitches/%s-wide.md with "(obvious: N)", needs %d or more' % (s, k, s, WIDE))
        path = os.path.join(st, 'pitches', s + '.jsonl')
        if not os.path.exists(path):
            bad('%s: pitches/%s.jsonl is missing' % (s, s))
            continue
        mine, ids = rows(path), set()
        ideas = [o for o in mine if o.get('kind') == 'idea']
        for o in mine:
            i = str(o.get('id', ''))
            if not re.fullmatch(s + r'-f?\d+', i) or i in ids:
                bad('%s: id "%s" must be %s-1 for an idea or %s-f1 for a fix, once each' % (s, i, s, s))
            ids.add(i)
            if o.get('kind') == 'idea':
                check_idea(st, o, i)
                if not isinstance(o.get('obvious'), int) or o['obvious'] > 3:
                    bad('%s: "obvious" is %s. An idea that 4 or more of ten studios would bring is not on the table: rewrite it' % (i, o.get('obvious')))
            elif o.get('kind') == 'fix':
                for key in ('where', 'see', 'do'):
                    if not o.get(key):
                        bad('%s: "%s" is empty' % (i, key))
            else:
                bad('%s: kind must be idea or fix' % i)
        if not 1 <= len(ideas) <= 3:
            bad('%s: %d ideas, needs 1 to 3' % (s, len(ideas)))
        if len(mine) - len(ideas) > 5:
            bad('%s: more than 5 fixes' % s)
        n, f = n + len(ideas), f + len(mine) - len(ideas)
    if not probs and not only:
        wall(st, latest(st), 'first sketches')
    finish('OK: %d ideas, %d small fixes from %d studio(s).%s' % (n, f, len(names), '' if only else ' Look at studio/wall.png.'))


def cmd_table(fit, st, only):
    names = [x['studio'] for x in panel(st)]
    ids = sorted(alive(latest(st)))
    rnd = random.Random(len(ids))
    rnd.shuffle(ids)
    give = {s: [] for s in names}
    for i in ids:
        others = [s for s in names if s != owner(i)]
        rnd.shuffle(others)
        for s in sorted(others, key=lambda s: len(give[s]))[:3]:      # the ones with the least to do
            give[s].append(i)
    os.makedirs(os.path.join(st, 'talk', 'r1'), exist_ok=True)
    os.makedirs(os.path.join(st, 'talk', 'r2'), exist_ok=True)
    json.dump({s: sorted(v) for s, v in give.items()}, open(os.path.join(st, 'talk', 'assign.json'), 'w'), indent=1)
    print('OK: %d ideas, three studios answer each: %s' % (len(ids), ', '.join('%s %d' % (s, len(v)) for s, v in give.items())))


def cmd_talk(fit, st, only):
    give = load(os.path.join(st, 'talk', 'assign.json'))
    if not give:
        sys.exit('No talk/assign.json. Run "check.py table" first.')
    ideas = latest(st)
    total = 0
    for s in ([only] if only else give):
        path = os.path.join(st, 'talk', 'r1', s + '.jsonl')
        if not os.path.exists(path):
            bad('%s: talk/r1/%s.jsonl is missing' % (s, s))
            continue
        said, notes = set(), rows(path)
        for o in notes:
            on, say = o.get('on'), o.get('say')
            if on not in ideas:
                bad('%s: a note on %s, which is not an idea' % (s, on))
                continue
            if say not in ('build', 'join', 'doubt'):
                bad('%s on %s: "say" must be build, join or doubt' % (s, on))
            if say == 'join' and (o.get('with') not in ideas or o.get('with') == on):
                bad('%s on %s: a join needs "with": another idea' % (s, on))
            if owner(on) == s and say != 'join':
                bad('%s: a note on its own idea %s' % (s, on))
            if len(str(o.get('note', '')).split()) < 6:
                bad('%s on %s: the note says nothing' % (s, on))
            said.update([on, o.get('with')])
        left = [i for i in give.get(s, []) if i not in said]
        if left:
            bad('%s: no answer for %s' % (s, ' '.join(left)))
        if notes and all(o.get('say') == 'doubt' for o in notes):
            bad('%s: only doubts. At least one build or join' % s)
        total += len(notes)
    finish('OK: %d notes.' % total)


def cmd_drafts(fit, st, only):
    first = {o['id']: o for p in glob.glob(os.path.join(st, 'pitches', '*.jsonl')) for o in rows(p) if o.get('kind') == 'idea'}
    rounds = [r for r in ROUNDS if glob.glob(os.path.join(st, 'drafts', r, '*.jsonl'))]
    ideas = latest(st)
    r1 = {o.get('id') for p in glob.glob(os.path.join(st, 'drafts', 'r1', '*.jsonl')) for o in rows(p)}
    for i in first:
        if (not only or owner(i) == only) and i not in r1:
            bad('%s: no line in drafts/r1/%s.jsonl' % (i, owner(i)))
    for r in rounds:
        for path in glob.glob(os.path.join(st, 'drafts', r, '*.jsonl')):
            s = os.path.basename(path)[:-6]
            for o in rows(path):
                if o.get('id') not in first or owner(o['id']) != s:
                    bad('drafts/%s/%s.jsonl: %s is not an idea of this studio' % (r, s, o.get('id')))
    for i, o in ideas.items():
        if only and owner(i) != only:
            continue
        if o['state'] not in ('kept', 'changed', 'joined', 'dropped'):
            bad('%s: state must be kept, changed, joined or dropped' % i)
        elif o['state'] == 'joined':
            home = ideas.get(o.get('into'))
            if not home:
                bad('%s: joined into %s, which is not an idea' % (i, o.get('into')))
            elif not only:                                     # the other studio may still be drawing
                if home['state'] in ('joined', 'dropped'):
                    bad('%s: joined into %s, but %s is %s itself. One of the two must live' % (i, o['into'], o['into'], home['state']))
                elif i not in (home.get('from') or []):
                    bad('%s: joined into %s, but %s does not name it in "from". The two studios must agree' % (i, o['into'], o['into']))
        elif o['state'] == 'dropped':
            if not o.get('left'):
                bad('%s: dropped with no reason in "left"' % i)
        else:
            check_idea(st, o, i)
    if not probs and not only:
        wall(st, ideas, 'redrawn')
    live = alive(ideas)
    finish('OK: %d of %d ideas on the table, %d joined into others, %d dropped by their own studio.%s' % (
        len(live), len(ideas), sum(o['state'] == 'joined' for o in ideas.values()), sum(o['state'] == 'dropped' for o in ideas.values()),
        '' if only else ' Look at studio/wall.png.'))


# --- the review --------------------------------------------------------------

def cmd_blind(fit, st, again):
    rv = os.path.join(st, 'review')
    os.makedirs(os.path.join(rv, 'sketches'), exist_ok=True)
    os.makedirs(os.path.join(rv, 'verdicts'), exist_ok=True)
    ideas = latest(st)
    live = alive(ideas)
    key = load(os.path.join(rv, 'key.json'), {})                # X-01 -> ines-1
    batches = load(os.path.join(rv, 'batches.json'), {})
    if again:
        todo = [x for x in load(os.path.join(rv, 'repair.json'), {}) if key[x] in live]
        for x in load(os.path.join(rv, 'repair.json'), {}):
            if not any(o.get('id') == key[x] for o in rows(os.path.join(st, 'drafts', 'repair', owner(key[x]) + '.jsonl'))):
                bad('%s (%s): not repaired yet' % (x, key[x]))
        rnd = 'r2'
    else:
        if key:
            sys.exit('The ideas already have blind numbers. Use --again for the repaired ones.')
        order = sorted(live)
        random.shuffle(order)
        key = {'X-%02d' % n: i for n, i in enumerate(order, 1)}
        todo, rnd = list(key), 'r1'
    names = '|'.join(list(studios()) + list(studios().values()))
    out = []
    for x, i in key.items():
        if i not in live:
            continue
        o = live[i]
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copyfile(os.path.join(st, 'sketches', o['sketch']), os.path.join(tmp, x + '.png'))
            sketch('light', os.path.join(rv, 'sketches'), os.path.join(tmp, x + '.png'))
        e = {'id': x, 'title': o['title'], 'what': o['what'], 'where': o['where'], 'today': o.get('today', 'none'), 'for': o['for'], 'weak': o['weak']}
        hit = re.search(r'\b(%s)\b' % names, ' '.join(str(v) for k, v in e.items() if k != 'id'), re.I)
        if hit:
            bad('%s: names a studio ("%s"). Its author must take the name out' % (i, hit.group(0)))
        out.append(e)
    if probs:
        finish('')
    light_shots(fit)
    dump(os.path.join(rv, 'ideas.jsonl'), out)
    json.dump(key, open(os.path.join(rv, 'key.json'), 'w'), indent=0)
    for side in 'AB':                                           # two reviewers per idea, never the same neighbours
        random.shuffle(todo)
        parts = max(1, -(-len(todo) // BATCH)) if todo else 0
        for n in range(parts):
            batches['%s-%s%d' % (rnd, side, n + 1)] = todo[n::parts]
    json.dump(batches, open(os.path.join(rv, 'batches.json'), 'w'), indent=1)
    print('OK: %d ideas without names. Batches (one fresh agent each):' % len(todo))
    for b, v in batches.items():
        if b.startswith(rnd):
            print('  %s: %s' % (b, ' '.join(v)))


def cmd_verdicts(fit, st, only):
    rv = os.path.join(st, 'review')
    batches, key = load(os.path.join(rv, 'batches.json')), load(os.path.join(rv, 'key.json'))
    if not batches:
        sys.exit('No review/batches.json. Run "check.py blind" first.')
    said = {'r1': {}, 'r2': {}}
    for b, ids in batches.items():
        path = os.path.join(rv, 'verdicts', b + '.jsonl')
        if not os.path.exists(path):
            bad('%s: the reviewer has not run' % b)
            continue
        got = {}
        for o in rows(path):
            i, v = o.get('id'), o.get('verdict')
            if i not in ids or i in got:
                bad('%s: %s is not in this batch, or is there twice' % (b, i))
                continue
            got[i] = o
            if v not in (('pass', 'fix', 'cut') if b.startswith('r1') else ('pass', 'cut')):
                bad('%s %s: verdict cannot be %s in this round' % (b, i, v))
            for a in ATTACKS:
                if o.get(a) not in ('pass', 'weak', 'fail'):
                    bad('%s %s: "%s" must be pass, weak or fail' % (b, i, a))
            if v == 'pass' and any(o.get(a) == 'fail' for a in ATTACKS):
                bad('%s %s: a pass with a failed attack' % (b, i))
            if not o.get('why') or (v == 'fix' and not o.get('fix')):
                bad('%s %s: "why" (and "fix") is empty' % (b, i))
            if o.get('value') not in (1, 2, 3, 4, 5) or o.get('effort') not in ('S', 'M', 'L'):
                bad('%s %s: value 1 to 5, effort S, M or L' % (b, i))
            said[b[:2]].setdefault(i, []).append(o)
        for i in ids:
            if i not in got:
                bad('%s: no verdict for %s' % (b, i))
    if probs:
        finish('')
    ideas = {o['id']: o for o in rows(os.path.join(rv, 'ideas.jsonl'))}
    now = latest(st)
    survived, repair, cut = [], {}, []
    for x, vs in sorted(said['r1'].items()):
        two = [o['verdict'] for o in vs]
        state = 'in' if two == ['pass', 'pass'] else 'out' if two == ['cut', 'cut'] else 'repair'
        if state == 'repair':
            repair[x] = {'idea': key[x], 'said': [{k: o.get(k, '') for k in ('verdict', 'why', 'fix', 'best')} for o in vs if o['verdict'] != 'pass']}
            if x in said['r2']:
                vs = said['r2'][x]
                state = 'in' if all(o['verdict'] == 'pass' for o in vs) else 'out'
            elif now[key[x]]['state'] in ('dropped', 'joined'):
                cut.append({'id': x, 'idea': key[x], 'title': now[key[x]]['title'], 'why': 'its own studio took it back: ' + str(now[key[x]].get('left', ''))})
                continue
            else:
                continue
        if state == 'in':
            v = sorted(o['value'] for o in vs)
            worst = min(vs, key=lambda o: o['value'])
            survived.append(dict(ideas[x], idea=key[x], value=v[0] if v[1] - v[0] > 1 else v[1], effort=max((o['effort'] for o in vs), key='SML'.index),
                                 best=next((o['best'] for o in vs if o.get('best')), ''), why=worst['why']))
        else:
            cut.append({'id': x, 'idea': key[x], 'title': now[key[x]]['title'], 'why': next(o['why'] for o in vs if o['verdict'] != 'pass')})
    survived.sort(key=lambda o: (-o['value'], 'SML'.index(o['effort']), o['id']))
    dump(os.path.join(rv, 'survivors.jsonl'), survived)
    dump(os.path.join(rv, 'cut.jsonl'), cut)
    json.dump(repair, open(os.path.join(rv, 'repair.json'), 'w'), ensure_ascii=False, indent=1)
    write_cut(st, cut, now, [])
    wait = [x for x in repair if x not in said['r2'] and x not in {c['id'] for c in cut}]
    print('OK: %d in, %d out, %d waiting for a repair.' % (len(survived), len(cut), len(wait)))
    if wait:
        who = {}
        for x in wait:
            who.setdefault(owner(key[x]), []).append(key[x])
        print('Round 6 for: ' + ', '.join('%s (%s)' % (s, ' '.join(v)) for s, v in sorted(who.items())))


def write_cut(st, cut, now, repeats):
    out = ['# Ideas that did not make it', '', 'Say the title to bring one back.', '', '| Idea | Why it is out | Picture |', '|---|---|---|']
    for c in cut:
        out.append('| %s | %s | [picture](sketches/%s) |' % (cell(c['title']), cell(c['why']), now[c['idea']]['sketch']))
    for i, o in sorted(now.items()):
        if o['state'] in ('dropped', 'joined') and i not in {c['idea'] for c in cut}:
            out.append('| %s | %s | [picture](sketches/%s) |' % (cell(o['title']), 'became part of "%s"' % cell(now[o['into']]['title']) if o['state'] == 'joined' else 'dropped by its own studio: ' + cell(o.get('left', '')), o['sketch']))
    for r in repeats:
        out.append('| %s | %s | [picture](sketches/%s) |' % (cell(r['title']), 'already decided (%s): %s' % (cell(r.get('ref', '')), cell(r.get('why', ''))), r['sketch']))
    open(os.path.join(st, 'cut.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')


# --- earlier decisions, the plan, the cards ----------------------------------

SAID = {'Accept': 'Approve', 'Approve with changes': 'Changes', 'Change': 'Changes', 'Approved': 'Approve', 'Approved with changes': 'Changes',
        'Done': 'Approve', 'Rejected': 'Reject', 'Skipped': 'Skip'}
NO_ENTRY = {'node_modules', '.git', '.venv', 'venv', 'Library', 'build', 'dist', 'DerivedData', 'Pods', 'vault', 'worktrees', '.worktrees',
            'proposals', 'studio', 'screenshots', 'visuals', 'tools', 'fit', '__pycache__'}


def deck_folders(root, deep=6):
    """Every folder under root that holds a deck: picks made, or cards that wait for them."""
    for d, subs, files in os.walk(root):
        if 'picks.json' in files or 'picks.txt' in files or ('proposals' in subs and glob.glob(os.path.join(glob.escape(d), 'proposals', 'P-*.md'))) \
                or os.path.exists(os.path.join(d, 'studio', 'review', 'survivors.jsonl')):
            yield d
        subs[:] = [s for s in subs if s not in NO_ENTRY] if d[len(root):].count(os.sep) < deep else []


def deck_cards(d, read_all):
    """id -> (the pick, the card's title, the note). A deck nobody answered yet has the pick "Waiting"."""
    got = {}
    for line in open(os.path.join(d, 'picks.txt'), encoding='utf-8') if os.path.exists(os.path.join(d, 'picks.txt')) else []:
        m = re.match(r'([\w-]+):\s*(Approve with changes|Approve|Accept|Reject|Skip|Later|Changes?)(?::\s*(.*))?$', line.strip())
        if m:
            got[m.group(1)] = (m.group(2), m.group(3) or '', '')
    saved = load(os.path.join(d, 'picks.json'), {}) or {}
    for i, p in saved.items() if isinstance(saved, dict) else []:
        if isinstance(p, dict) and p.get('v'):
            got[i] = (p['v'], p.get('note') or '', p.get('title') or '')
    props = read_all(d)
    blind = {o.get('id'): o.get('title') for o in rows(os.path.join(d, 'studio', 'review', 'ideas.jsonl'))}
    page = {o.get('id'): o.get('title') for o in (load(os.path.join(d, 'deck.json'), {}) or {}).get('ideas') or []}   # a short run with its own picking page
    drawn = {o.get('id'): o.get('title') for p in glob.glob(os.path.join(glob.escape(d), 'studio', 'pitches', '*.jsonl')) for o in rows(p)}
    out = {}
    for i, (v, note, title) in got.items():
        name = (props[i].get('question') or props[i]['title']) if i in props else title or page.get(i) or blind.get(i) or drawn.get(i)
        if name:
            out[i] = (SAID.get(v, v), name, note)
    if not props:                                              # shown and not answered
        left = page or {o.get('id'): o.get('title') for o in rows(os.path.join(d, 'studio', 'review', 'survivors.jsonl'))}
        known = {name for _, name, _ in out.values()}
        out.update({i: ('Waiting', name, '') for i, name in left.items() if i not in out and name and name not in known})
    for i, p in props.items():
        if i not in out and p.get('decision') != 'Cut':
            v = p.get('decision') or 'Pending'
            out[i] = ('Waiting' if v == 'Pending' else SAID.get(v, v), p.get('question') or p['title'], '')
    return out


def cmd_decided(fit, st, repo):
    """Every card of every earlier deck in any worktree of the product, and what fit/also.md adds by hand."""
    def out(*cmd, cwd=None):
        return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd).stdout
    roots = [l[9:] for l in out('git', '-C', repo or fit, 'worktree', 'list', '--porcelain').split('\n') if l.startswith('worktree ')]
    roots = [r for r in dict.fromkeys(([repo] if repo else []) + roots) if os.path.isdir(r)]
    if not roots:
        sys.exit('Give the product folder: check.py decided <fit> <product folder>')
    sys.path.insert(0, os.path.join(fit, 'tools'))
    from loop_lib import read_all
    decks = {}
    for r in roots:
        for d in deck_folders(r):
            if os.path.abspath(d) == fit:
                continue
            key, cards = re.sub(r'(^|/)docs/', r'\1', os.path.relpath(d, r)), deck_cards(d, read_all)  # two objects can have a deck of the same day
            n = sum(1 for v, _, _ in cards.values() if v != 'Waiting')
            if cards and (key not in decks or n > decks[key][1]):  # the same deck in two worktrees: the fuller one
                decks[key] = (cards, n)
    refs, yes, no, wait, titles = [], [], [], [], []
    for key, (cards, _) in sorted(decks.items()):
        for pid, (v, name, note) in sorted(cards.items()):
            ref = '%s:%s' % (key, pid)
            refs.append(ref)
            titles.append(name)
            (no if v in ('Reject', 'Skip') else wait if v == 'Waiting' else yes).append('| %s | %s | %s | %s |' % (ref, v, cell(name), cell(note)))
    also = os.path.join(fit, 'fit', 'also.md')
    also = [l[2:].strip() for l in open(also, encoding='utf-8') if l.startswith('- ') and l[2:].strip()] if os.path.exists(also) else []
    refs += ['also:%d' % n for n in range(1, len(also) + 1)]
    head = '| Ref | Pick | Card | Note |\n|---|---|---|---|\n'
    text = ['# Already decided', '', 'Only an exact repeat of one of these is dropped. Built by check.py decided: do not edit.', '',
            '## Approved or for later', '', head + '\n'.join(yes), '', '## Turned down', '', head + '\n'.join(no), '',
            '## Waiting for a pick', '', head + '\n'.join(wait), '', '## Already there', '',
            '| Ref | What |\n|---|---|\n' + '\n'.join('| also:%d | %s |' % (n, cell(a)) for n, a in enumerate(also, 1))]
    os.makedirs(os.path.join(fit, 'fit'), exist_ok=True)
    open(os.path.join(fit, 'fit', 'decided.md'), 'w', encoding='utf-8').write('\n'.join(text) + '\n')
    json.dump({'refs': refs, 'decks': sorted(decks)}, open(os.path.join(fit, 'fit', 'earlier.json'), 'w'), indent=1)
    # The studios see titles only: not what was picked and not what was said, or they would draw to please the owner.
    titles = sorted({' '.join(str(x).split()) for x in also + titles if x}, key=str.lower)
    open(os.path.join(st, 'already.md'), 'w', encoding='utf-8').write('\n'.join(
        ['# Already there', '', 'Made, planned or answered before, in no order. Look up your idea here before you draw it. The same change in the same place is not new. The same topic or feeling is fine.', '']
        + ['- ' + x for x in titles]) + '\n')
    print('OK: %d earlier decks, %d approved or parked, %d turned down, %d wait for a pick, %d already there -> fit/decided.md, studio/already.md' % (
        len(decks), len(yes), len(no), len(wait), len(also)))


# --- does the owner understand the card? --------------------------------------

def cmd_clear(fit, st, again):
    sys.path.insert(0, os.path.join(fit, 'tools'))
    from loop_lib import read_all
    c = os.path.join(st, 'clear')
    for d in ('said', 'verdicts', 'pics'):
        os.makedirs(os.path.join(c, d), exist_ok=True)
    props = {i: p for i, p in read_all(fit).items() if p['decision'] == 'Pending'}
    if again:
        todo = []
        for path in glob.glob(os.path.join(glob.escape(c), 'verdicts', 'c1-*.jsonl')):
            for o in rows(path):
                if o.get('clear') == 'no' and o['id'] in props:
                    todo.append(o['id'])
                    if max(os.path.getmtime(f) for f in (props[o['id']]['path'], os.path.join(fit, 'visuals', o['id'] + '.png'))) < os.path.getmtime(path):
                        bad('%s: not redrawn yet' % o['id'])
    else:
        todo = list(props)
    for i in todo:
        if not os.path.exists(os.path.join(fit, 'visuals', i + '.png')):
            bad('%s: no picture yet' % i)
    if probs:
        finish('')
    if not todo:
        return print('OK: nothing to read again.')
    rnd = 'c2' if again else 'c1'
    for old in glob.glob(os.path.join(glob.escape(c), rnd + '-*.json')):
        os.remove(old)
    sketch('light', os.path.join(c, 'pics'), *[os.path.join(fit, 'visuals', i + '.png') for i in todo])
    todo.sort()
    parts = -(-len(todo) // 8)
    print('OK: %d cards. One fresh agent each:' % len(todo))
    for n in range(parts):
        mine = todo[n::parts]
        json.dump([{'id': i, 'picture': 'studio/clear/pics/%s.jpg' % i, 'question': props[i]['question'], 'why': props[i]['why']} for i in mine],
                  open(os.path.join(c, '%s-%d.json' % (rnd, n + 1)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('  %s-%d: %s' % (rnd, n + 1, ' '.join(mine)))


def cmd_clear_done(fit, st, only):
    c = os.path.join(st, 'clear')
    names = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(glob.escape(c), 'c[12]-*.json')))
    if not names:
        sys.exit('No studio/clear batches. Run "check.py clear" first.')
    rnd = 'c2' if any(n.startswith('c2') for n in names) else 'c1'
    names, lost, total = [n for n in names if n.startswith(rnd)], [], 0
    for b in names:
        ids = [o['id'] for o in load(os.path.join(c, b + '.json'), [])]
        said = {o.get('id') for o in rows(os.path.join(c, 'said', b + '.jsonl')) if o.get('change') and o.get('yes')}
        ver = {o.get('id'): o for o in rows(os.path.join(c, 'verdicts', b + '.jsonl'))}
        for i in ids:
            total += 1
            v = ver.get(i, {})
            if i not in said:
                bad('%s: %s was not read the way the owner reads it (said/%s.jsonl)' % (b, i, b))
            if v.get('clear') not in ('yes', 'no') or (v.get('clear') == 'no' and not (v.get('wrong') and v.get('fix'))):
                bad('%s: %s needs clear yes, or no with "wrong" and "fix"' % (b, i))
            elif v['clear'] == 'no':
                lost.append(v)
    if probs:
        finish('')
    for v in lost:
        print('%s: %s FIX: %s' % (v['id'], v['wrong'], v['fix']))
    print('OK: %d of %d cards are clear.' % (total - len(lost), total) + (
        '' if not lost else ' Redraw the rest, then "check.py clear --again".' if rnd == 'c1' else ' The rest stays in the deck with a line in gaps.md.'))


def cmd_plan(fit, st, only):
    rv = os.path.join(st, 'review')
    ideas, fixes = rows(os.path.join(rv, 'survivors.jsonl')), rows(os.path.join(rv, 'fixes.jsonl'))
    if not os.path.exists(os.path.join(rv, 'survivors.jsonl')):
        sys.exit('No survivors.jsonl. Run "check.py verdicts" first.')
    raw = {o['id'] for p in glob.glob(os.path.join(st, 'pitches', '*.jsonl')) for o in rows(p) if o.get('kind') == 'fix'}
    used = [i for f in fixes for i in f.get('from', []) + f.get('drop', [])]
    for i in raw:
        if used.count(i) != 1:
            bad('fixes.jsonl: %s must appear once, is there %d times' % (i, used.count(i)))
    fixes = [f for f in fixes if f.get('from')]
    ver = {o.get('id'): o for o in rows(os.path.join(rv, 'repeats.jsonl'))}
    refs = set(load(os.path.join(fit, 'fit', 'earlier.json'), {}).get('refs', []))
    for i in [o['id'] for o in ideas] + [f['from'][0] for f in fixes]:
        v = ver.get(i)
        if not v or v.get('verdict') not in ('new', 'repeat'):
            bad('repeats.jsonl: %s needs "new" or "repeat"' % i)
        elif v['verdict'] == 'repeat' and (not v.get('why') or not (v.get('ref') == 'built' or v.get('ref') in refs)):
            bad('repeats.jsonl: %s needs a "why" and a ref from decided.md, or "built"' % i)
    if probs:
        finish('')
    if load(os.path.join(fit, 'fit', 'plan.json')):
        sys.exit('fit/plan.json is already there: its numbers are on cards. Delete it only if no card is written yet.')
    now = latest(st)
    new = [o for o in ideas if ver[o['id']]['verdict'] == 'new']
    extra = rows(os.path.join(rv, 'extra.jsonl')) if os.path.exists(os.path.join(rv, 'extra.jsonl')) else []
    plan = [{'idea': o['id'], 'value': o['value'], 'effort': o['effort'], 'where': o['where'], 'tier': ins.tier(o)} for o in new]
    plan = [dict({'idea': o['id'], 'value': o['value'], 'effort': o['effort'], 'where': o['where'], 'tier': ins.tier(o)},
                 **({'kind': o['kind']} if o.get('kind') else {})) for o in extra] + plan      # already chosen by the owner, or a bundle made by hand
    listed = [{'id': o['id'], 'title': o['title']} for o in extra + ideas]
    by = {}
    for f in fixes:
        if ver[f['from'][0]]['verdict'] == 'new':
            by.setdefault(f['where'], []).append(f)
    for n, (where, fs) in enumerate(sorted(by.items(), key=lambda x: -len(x[1])), 1):
        plan.append({'idea': 'F-%02d' % n, 'kind': 'bundle', 'value': 2, 'effort': 'S', 'where': where, 'tier': 'Small touches',
                     'fixes': [{'see': f['see'], 'do': f['do']} for f in fs]})
        listed.append({'id': 'F-%02d' % n, 'title': 'Small fixes: ' + where})
    for n, p in enumerate(plan, 1):
        p['p'] = 'P-%03d' % n
    os.makedirs(os.path.join(fit, 'fit'), exist_ok=True)
    json.dump(plan, open(os.path.join(fit, 'fit', 'plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    dump(os.path.join(st, 'ideas', 'ideas.jsonl'), listed)      # the two files cards.py reads
    dump(os.path.join(fit, 'fit', 'verdicts.jsonl'), [
        {'idea': p['idea'], 'verdict': 'fits', 'why': 'survived the review', 'value': p['value'], 'effort': p['effort'], 'where': p['where']} for p in plan] + [
        {'idea': o['id'], 'verdict': 'not-for-us', 'why': ver[o['id']]['why']} for o in ideas if ver[o['id']]['verdict'] == 'repeat'])
    write_cut(st, rows(os.path.join(rv, 'cut.jsonl')), now, [dict(ver[o['id']], title=o['title'], sketch=now[o['idea']]['sketch']) for o in ideas if ver[o['id']]['verdict'] == 'repeat'])
    groups = {}
    for p in plan:
        groups.setdefault(p['where'], []).append(p['p'])
    print('Work groups (one agent each, by screen):')
    for where, ps in groups.items():
        for i in range(0, len(ps), 3):
            print('  %s: %s' % (where, ' '.join(ps[i:i + 3])))
    print('OK: %d ideas and %d cards of small fixes -> fit/plan.json. The rest is in studio/cut.md' % (len(new), len(by)))


def cmd_index(fit, st, only):
    code = 0
    try:
        ins.cmd_index(fit)
    except SystemExit as e:                                     # it ends with 1 while cards or pictures are missing
        if isinstance(e.code, str):
            raise
        code = e.code or 0
    ideas, live = latest(st), len(rows(os.path.join(st, 'review', 'ideas.jsonl')))
    ids = [m for m in re.findall(r'^\| (\d+) \| \[(P-\d+)', open(os.path.join(fit, 'proposals', 'index.md'), encoding='utf-8').read(), re.M)]
    kind = {p['p']: p.get('kind') or 'idea' for p in load(os.path.join(fit, 'fit', 'plan.json'), [])}
    names = {'chosen': 'the ones you chose earlier, better now', 'surprises': 'tiny surprises, one card for each place', 'base': 'what several ideas stand on',
             'idea': 'new ideas, best first', 'bundle': 'small fixes, one card for each screen'}
    parts = []                                                  # runs of the same kind, by the number shown in the deck
    for num, pid in ids:
        k = kind.get(pid, 'idea')
        if parts and parts[-1][0] == k:
            parts[-1][2] = num
        else:
            parts.append([k, num, num])
    out = ['# CEO summary', ''] + ['- %s: %s.' % ('Card ' + a if a == b else 'Cards %s to %s' % (a, b), names.get(k, k)) for k, a, b in parts[:7]] + [
        '- The studios put %d new ideas on the table, %d went to the strict review. What was cut, and why: studio/cut.md.' % (len(ideas), live)]
    open(os.path.join(fit, 'ceo-summary.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    sys.exit(code)


def cmd_status(fit, st, only):
    n = lambda *p: len(glob.glob(os.path.join(st, *p)))
    s = len(load(os.path.join(st, 'panel.json'), []))
    b = load(os.path.join(st, 'review', 'batches.json'), {})
    left = [x for x in b if not os.path.exists(os.path.join(st, 'review', 'verdicts', x + '.jsonl'))]
    rep = load(os.path.join(st, 'review', 'repair.json'), {})
    plan = load(os.path.join(fit, 'fit', 'plan.json'), [])
    cards = sum(1 for p in plan if glob.glob(os.path.join(fit, 'proposals', p['p'] + '-*.md')) and os.path.exists(os.path.join(fit, 'visuals', p['p'] + '.png')))
    c = glob.glob(os.path.join(glob.escape(st), 'clear', 'c1-*.json'))
    steps = [('1 decided', os.path.exists(os.path.join(st, 'already.md')), 'check.py decided'),
             ('1 panel', s == len(studios()), '%d studios' % s),
             ('2 alone', s and n('pitches', '*.jsonl') >= s and n('wall.png'), '%d of %d studios' % (n('pitches', '*.jsonl'), s)),
             ('3 talk', s and n('talk', 'r1', '*.jsonl') >= s, '%d of %d studios' % (n('talk', 'r1', '*.jsonl'), s)),
             ('3 redraw', s and n('drafts', 'r1', '*.jsonl') >= s, '%d of %d studios' % (n('drafts', 'r1', '*.jsonl'), s)),
             ('3 last look', n('talk', 'r2', '*.jsonl') >= s or bool(b), 'skipped in a short run'),
             ('4 review', bool(b) and not left, '%d of %d batches' % (len(b) - len(left), len(b))),
             ('4 repair', bool(b) and not left and n('review', 'survivors.jsonl') and (not rep or any(x.startswith('r2') for x in b)), '%d ideas' % len(rep)),
             ('4 fixes', n('review', 'fixes.jsonl') > 0, ''),
             ('5 repeats', n('review', 'repeats.jsonl') > 0, 'check.py decided, then agents/repeats.md'),
             ('5 plan', bool(plan), '%d cards' % len(plan)),
             ('6 cards', bool(plan) and cards == len(plan), '%d of %d with a picture' % (cards, len(plan))),
             ('6 clear', bool(c) and n('clear', 'verdicts', 'c1-*.jsonl') >= len(c), 'check.py clear, then agents/clear.md'),
             ('6 deck', os.path.exists(os.path.join(fit, 'deck.html')), '')]
    for name, done, note in steps:
        print('%s %-12s %s' % ('done' if done else '....', name, note))
    print('NEXT: ' + next((x[0] for x in steps if not x[1]), 'duplicates and clashes if not run yet, then the picks'))


def main():
    a, only = sys.argv[1:], None
    if '--only' in a:
        i = a.index('--only')
        only = a[i + 1]
        del a[i:i + 2]
    again = '--again' in a
    a = [x for x in a if x != '--again']
    if len(a) < 2:
        print(__doc__.strip())
        sys.exit(1)
    fit = os.path.abspath(os.path.expanduser(a[1]))
    st = os.path.join(fit, 'studio')
    if not os.path.isdir(st):
        sys.exit('No studio folder in ' + fit)
    mine = {'status': cmd_status, 'panel': cmd_panel, 'pitches': cmd_pitches, 'table': cmd_table, 'talk': cmd_talk, 'drafts': cmd_drafts,
            'verdicts': cmd_verdicts, 'plan': cmd_plan, 'index': cmd_index, 'clear-done': cmd_clear_done}
    theirs = {'dupes': ins.cmd_dupes, 'dupes-done': ins.cmd_dupes_done, 'cardlist': ins.cmd_cardlist, 'clashes': ins.cmd_clashes, 'clashes-done': ins.cmd_clashes_done}
    if a[0] in mine:
        mine[a[0]](fit, st, only)
    elif a[0] == 'blind':
        cmd_blind(fit, st, again)
    elif a[0] == 'clear':
        cmd_clear(fit, st, again)
    elif a[0] == 'decided':
        cmd_decided(fit, st, os.path.abspath(os.path.expanduser(a[2])) if len(a) > 2 else None)
    elif a[0] in theirs:
        theirs[a[0]](fit)
    else:
        sys.exit(__doc__.strip())


if __name__ == '__main__':
    main()
