#!/usr/bin/env python3
"""The part of the checks that works on finished cards: the index, duplicates and clashes. check.py calls it."""
import glob
import json
import os
import re
import sys

TIERS = ['Quick wins', 'Big bets', 'Worth doing', 'Small touches']
probs = []


def bad(msg):
    probs.append(msg)


def finish(ok):
    if probs:
        print('\n'.join(probs))
        print('%d problem(s)' % len(probs))
        sys.exit(1)
    print(ok)


def load(path, default=None):
    if not os.path.exists(path):
        return default
    return json.load(open(path, encoding='utf-8'))


def lines_of(path):
    """Yields (line number, object) for a JSON lines file. A broken line is a problem, not a crash."""
    rel = os.path.basename(path)
    for n, l in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if not l.strip():
            continue
        try:
            o = json.loads(l)
            if not isinstance(o, dict):
                raise ValueError
            yield n, o
        except ValueError:
            bad('%s line %d: not a JSON object' % (rel, n))


def dump(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))


def cell(s):
    return ' '.join(str(s).replace('|', '/').split())


def tier(o):
    if o['value'] >= 4:
        return 'Quick wins' if o['effort'] == 'S' else 'Big bets'
    return 'Worth doing' if o['value'] == 3 else 'Small touches'


def cmd_index(fit):
    sys.path.insert(0, os.path.join(fit, 'tools'))
    try:
        from loop_lib import read_all
    except ImportError:
        sys.exit('No tools/loop_lib.py in %s. Make the folder with init_run.py first.' % fit)
    plan = load(os.path.join(fit, 'fit', 'plan.json'), [])
    if not plan:
        sys.exit('No fit/plan.json. Run "check.py plan" first.')
    props = read_all(fit)
    order = [p for p in plan if p['p'] in props and props[p['p']]['decision'] != 'Cut']
    missing = [p['p'] for p in plan if p['p'] not in props]
    ids = [p['p'] for p in order]
    for p in list(order):                      # a proposal goes after everything it depends on
        deps = [d for d in props[p['p']]['depends'] if d in ids]
        if deps:
            last = max(ids.index(d) for d in deps)
            if ids.index(p['p']) < last:
                order.remove(p)
                ids.remove(p['p'])
                order.insert(last, p)
                ids.insert(last, p['p'])
                p['tier'] = order[last - 1]['tier']
    out = ['# Proposal index', '', 'Every proposal that is not Cut, best first. Built by check.py index: do not edit by hand.', '',
           '## Decisions that change others', '']
    n = 0
    for t in TIERS:
        rows = [p for p in order if p['tier'] == t]
        if not rows:
            continue
        out += ['## ' + t, '', '| # | ID | Title | TL;DR | Priority | Effort | Risk | Depends on | Decision |', '|---|---|---|---|---|---|---|---|---|']
        for p in rows:
            n += 1
            x = props[p['p']]
            r = x['row']
            out.append('| %d | [%s](%s) | %s | %s | %s | %s | %s | %s | %s |' % (
                n, x['id'], x['file'], cell(x['title']), cell(x['tldr']), r.get('Priority', ''), r.get('Effort', ''), r.get('Risk', ''), r.get('Depends on', 'none'), r.get('Decision', 'Pending')))
        out.append('')
    open(os.path.join(fit, 'proposals', 'index.md'), 'w', encoding='utf-8').write('\n'.join(out))
    nopic = [p['p'] for p in order if not os.path.exists(os.path.join(fit, 'visuals', p['p'] + '.png'))]
    print('index.md: %d cards.' % len(order))
    if missing:
        print('NOT WRITTEN YET (%d): %s' % (len(missing), ' '.join(missing)))
    if nopic:
        print('NO PICTURE YET (%d): %s' % (len(nopic), ' '.join(nopic)))
    # A card that builds on something the owner turned down is not asked.
    orphans = ['%s (needs %s, %s)' % (p['p'], d, props[d]['decision']) for p in order for d in props[p['p']]['depends']
               if d in props and props[d]['decision'] in ('Rejected', 'Skipped', 'Later') and props[p['p']]['decision'] == 'Pending']
    if orphans:
        print('ROOT SAID NO, cut these or make them stand alone (%d): %s' % (len(orphans), ' '.join(orphans)))
    sys.exit(1 if missing or nopic or orphans else 0)


# --- clashes: every card left in the deck must be safe to approve on its own ---

CLASH_KINDS = ['same', 'either', 'against', 'order']
CLASH_RESULTS = ['merged', 'looks', 'flagged', 'ordered', 'aligned', 'dropped', 'not-a-clash']
SHARD = 50


def loop_props(fit):
    sys.path.insert(0, os.path.join(fit, 'tools'))
    try:
        from loop_lib import read_all
    except ImportError:
        sys.exit('No tools/loop_lib.py in %s. Make the folder with init_run.py first.' % fit)
    return read_all(fit)


def picked(fit):
    """Cards already picked in the deck. They are never cut."""
    return set(load(os.path.join(fit, 'picks.json'), {}) or {})


def clash_round(fit):
    """(number, folder) of the open round, or of the next one if the last is closed."""
    done = sorted(glob.glob(os.path.join(fit, 'fit', 'clash', 'r*')))
    n = len(done)
    if n and not os.path.exists(os.path.join(done[-1], 'closed.json')):
        return n, done[-1]
    return n + 1, os.path.join(fit, 'fit', 'clash', 'r%d' % (n + 1))


def frozen_now(fit):
    """sha256 of every proposal file already marked in the deck. Those files must not change."""
    import hashlib
    out = {}
    for k in load(os.path.join(fit, 'picks.json'), {}) or {}:
        for f in glob.glob(os.path.join(fit, 'proposals', k + '-*.md')):
            out[os.path.basename(f)] = hashlib.sha256(open(f, 'rb').read()).hexdigest()
    return out


def live(props, fit=None):
    """Cards still in play: not Cut, Rejected or Done, and not rejected in the deck (picks.json) yet."""
    rej = {k for k, v in (load(os.path.join(fit, 'picks.json'), {}) or {}).items() if v.get('v') == 'Reject'} if fit else set()
    return {k: p for k, p in props.items() if p['decision'] not in ('Cut', 'Rejected', 'Done') and k not in rej}


def cmd_cardlist(fit):
    props = live(loop_props(fit), fit)
    n, d = clash_round(fit)
    os.makedirs(d, exist_ok=True)
    marks = load(os.path.join(fit, 'picks.json'), {}) or {}
    json.dump(frozen_now(fit), open(os.path.join(d, 'frozen.json'), 'w'), indent=0)
    plan = {p['p']: p for p in load(os.path.join(fit, 'fit', 'plan.json'), [])}
    lines = ['# Live cards, clash round %d' % n, '', 'id | area | where | question | why', '']
    areas = {}
    for k in sorted(props):
        p = props[k]
        area = re.sub(r':.*', '', p['row'].get('Area', '')).strip() or 'Other'
        where = plan.get(k, {}).get('where', '')
        why = p['why'] or p['yes'] or p['tldr']
        mark = marks.get(k, {}).get('v')
        lines.append(' | '.join(cell(x) for x in (k + (' (%s, frozen)' % mark if mark else ''), area, where, p['question'] or p['title'], why)))
        areas.setdefault(area, []).append(k)
    open(os.path.join(d, 'cards.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    shards, small = [], []
    for area, ids in sorted(areas.items(), key=lambda x: -len(x[1])):
        if len(ids) < 8:
            small += ids
            continue
        parts = -(-len(ids) // SHARD)
        for i in range(parts):
            shards.append({'shard': 'S%02d' % (len(shards) + 1), 'area': area, 'ids': ids[i * len(ids) // parts:(i + 1) * len(ids) // parts]})
    for i in range(0, len(small), SHARD):
        shards.append({'shard': 'S%02d' % (len(shards) + 1), 'area': 'Small areas', 'ids': small[i:i + SHARD]})
    shards.append({'shard': 'ALL', 'area': 'every card, one line each', 'ids': sorted(props)})
    json.dump(shards, open(os.path.join(d, 'shards.json'), 'w'), indent=1)
    print('Round %d: %d live cards, %d shards -> %s' % (n, len(props), len(shards), os.path.relpath(d, fit)))
    for s in shards:
        print('  %s  %-28s %d cards' % (s['shard'], s['area'][:28], len(s['ids'])))


def cmd_clashes(fit):
    props = loop_props(fit)
    n, d = clash_round(fit)
    shards = load(os.path.join(d, 'shards.json'))
    if not shards:
        sys.exit('No open clash round. Run "check.py cardlist" first.')
    found = []
    for s in shards:
        path = os.path.join(d, s['shard'] + '.jsonl')
        if not os.path.exists(path):
            bad('%s: finder has not run (%s.jsonl missing)' % (s['shard'], s['shard']))
            continue
        rows = list(lines_of(path))
        if not rows or not rows[-1][1].get('done'):
            bad('%s.jsonl: last line must be {"done": true, "checked": <cards read>}' % s['shard'])
        for ln, o in rows:
            if o.get('done'):
                continue
            cards = o.get('cards') or []
            if o.get('kind') not in CLASH_KINDS:
                bad('%s.jsonl line %d: kind must be one of %s' % (s['shard'], ln, ', '.join(CLASH_KINDS)))
            elif len(set(cards)) < 2 and not (o.get('kind') == 'against' and o.get('rule') and len(cards) == 1):
                bad('%s.jsonl line %d: a clash needs 2 or more cards (or one "against" card with a "rule")' % (s['shard'], ln))
            elif any(c not in props for c in cards):
                bad('%s.jsonl line %d: unknown card %s' % (s['shard'], ln, ' '.join(c for c in cards if c not in props)))
            elif not o.get('why'):
                bad('%s.jsonl line %d: no "why"' % (s['shard'], ln))
            else:
                found.append(dict(o, cards=sorted(set(cards)), shard=s['shard']))
    if probs:
        finish('')
    # Groups: each finding is its own group (the finder chose its cards); the same card set found twice is one group.
    # Chaining findings by shared cards made 20 to 30 card groups in the first test, so it is not done.
    by_set = {}
    for o in found:
        by_set.setdefault(tuple(o['cards']), []).append(o)
    out = []
    for cards, items in sorted(by_set.items()):
        out.append({'g': 'G%02d' % (len(out) + 1), 'cards': list(cards), 'kinds': sorted({o['kind'] for o in items}), 'items': items})
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    # Batches: groups that share a card go to the same fixer (two fixers never edit one file); small sets are packed.
    parent = {}
    for g in out:
        for c in g['cards']:
            parent[root(c)] = root(g['g'])
    comps = {}
    for g in out:
        comps.setdefault(root(g['g']), []).append(g)
    # A big set (more than 10 groups that share cards) is split into parts B07a, B07b, ... that run one after
    # another, never at the same time, so two fixers never edit one card file at once.
    batches, cur = [], []
    for comp in sorted(comps.values(), key=lambda c: c[0]['g']):
        if len(comp) > 10:
            if cur:
                batches.append(cur)
                cur = []
            batches.append([comp[i:i + 8] for i in range(0, len(comp), 8)])
            continue
        if cur and (len(cur) + len(comp) > 8 or sum(len(x['cards']) for x in cur + comp) > 24):
            batches.append(cur)
            cur = []
        cur += comp
    if cur:
        batches.append(cur)
    for i, b in enumerate(batches, 1):
        if b and isinstance(b[0], list):
            for j, part in enumerate(b):
                for g in part:
                    g['batch'] = 'B%02d%s' % (i, 'abcdefghijklmnop'[j])
        else:
            for g in b:
                g['batch'] = 'B%02d' % i
    json.dump(out, open(os.path.join(d, 'groups.json'), 'w'), ensure_ascii=False, indent=1)
    if not out:
        json.dump({'groups': 0, 'changed': 0}, open(os.path.join(d, 'closed.json'), 'w'))
        print('Round %d: no clashes found. The deck is clean.' % n)
        return
    print('Round %d: %d findings -> %d groups in %d fix batches (groups.json)' % (n, len(found), len(out), len({g['batch'] for g in out})))
    by_batch = {}
    for g in out:
        by_batch.setdefault(g['batch'], []).append(g)
    for k in sorted(by_batch):
        print('  %s: %s' % (k, ' '.join(g['g'] for g in by_batch[k])))
    if any(k[-1].isalpha() for k in by_batch):
        print('Batches with a letter (B07a, B07b, ...) share cards: run them one after another, in letter order.')


def cmd_clashes_done(fit):
    props = loop_props(fit)
    picks = picked(fit)
    n, d = clash_round(fit)
    groups = load(os.path.join(d, 'groups.json'))
    if groups is None:
        sys.exit('No groups.json in the open round. Run "check.py clashes" first.')
    fixed = {}
    for path in sorted(glob.glob(os.path.join(d, 'fixed-*.jsonl'))):
        for ln, o in lines_of(path):
            if o.get('g') in fixed:
                bad('%s: group %s fixed twice' % (os.path.basename(path), o.get('g')))
            fixed[o.get('g')] = o
    frozen = load(os.path.join(d, 'frozen.json'), {}) or {}
    now = frozen_now(fit)
    for f, h in frozen.items():
        if now.get(f) != h:
            bad('%s was marked in the deck before this round and its file changed. Undo that change.' % f)
    changed = 0
    report = []
    for g in groups:
        o = fixed.get(g['g'])
        if not o:
            bad('%s (%s): no fix line' % (g['g'], ' '.join(g['cards'])))
            continue
        r, keep, cut = o.get('result'), o.get('keep', ''), o.get('cut') or []
        tag = '%s %s' % (g['g'], r)
        if r not in CLASH_RESULTS:
            bad('%s: result must be one of %s' % (g['g'], ', '.join(CLASH_RESULTS)))
            continue
        if not o.get('note'):
            bad('%s: no "note" (one plain line for the owner)' % tag)
        for c in cut:
            p = props.get(c)
            if c not in g['cards'] or not p:
                bad('%s: cut card %s is not in the group' % (tag, c))
            elif c in picks:
                bad('%s: %s was already marked in the deck and must not be cut' % (tag, c))
            elif p['decision'] != 'Cut':
                bad('%s: %s is in "cut" but its Decision is %s, not Cut' % (tag, c, p['decision']))
            elif keep and keep not in p['sections'].get('Decision', ''):
                bad('%s: %s: the Decision section must name the card it went into (%s)' % (tag, c, keep))
        # settled: every card of the group other than keep is already cut or marked (an earlier group did it)
        settled = all(c == keep or c in picks or (props.get(c) or {}).get('decision') == 'Cut' for c in g['cards'])
        if r in ('merged', 'looks'):
            kp = props.get(keep)
            if not kp or (keep not in g['cards'] and not settled and not any(
                    keep in (props.get(c) or {}).get('sections', {}).get('Decision', '') for c in cut)):
                bad('%s: "keep" must be a card of the group, or the card its cut cards went into' % tag)
            elif kp['decision'] == 'Cut':
                bad('%s: the kept card %s is Cut' % (tag, keep))
            elif r == 'looks' and not kp['looks']:
                bad('%s: %s needs a **Looks:** line (A, B, C) and a "Which ...?" question' % (tag, keep))
            elif kp['problems'] and keep not in picks:
                bad('%s: %s: %s' % (tag, keep, '; '.join(kp['problems'])))
            if not cut and not settled and not (r == 'looks' and kp and kp['looks']):
                bad('%s: nothing cut and the group is not settled, so it is not %s (use aligned?)' % (tag, r))
        if r == 'dropped':
            if not cut and not settled:
                bad('%s: nothing cut, so nothing was dropped' % tag)
            marks = load(os.path.join(fit, 'picks.json'), {}) or {}
            rejected = keep in marks and (marks.get(keep) or {}).get('v') == 'Reject'
            if not rejected and (props.get(keep) or {}).get('decision') != 'Rejected':
                bad('%s: "keep" must name the rejected card that the dropped cards build on' % tag)
        if r == 'flagged':
            open_ = [c for c in g['cards'] if c not in picks and props.get(c) and props[c]['decision'] != 'Cut']
            if open_ and not any(props[c]['clashes'] for c in open_):
                bad('%s: no open card of the group has a **Clashes:** line' % tag)
        if r == 'ordered' and not any(set(props[c]['depends']) & set(g['cards']) for c in g['cards'] if c in props):
            bad('%s: no card of the group depends on another (Depends on column); reworded only? use aligned' % tag)
        if r != 'not-a-clash':
            changed += 1
        report.append('| %s | %s | %s | %s |' % (', '.join(g['cards']), r, ', '.join(cut) or '', cell(o.get('note', ''))))
    if probs:
        finish('')
    json.dump({'groups': len(groups), 'changed': changed}, open(os.path.join(d, 'closed.json'), 'w'))
    path = os.path.join(fit, 'clashes.md')
    head = '' if os.path.exists(path) else '# Clash check\n\nCards that clashed and what was done. A cut card is not in the deck; its file says where it went.\n'
    with open(path, 'a', encoding='utf-8') as f:
        f.write(head + '\n## Round %d\n\n| Cards | Done | Cut | What |\n|---|---|---|---|\n%s\n' % (n, '\n'.join(report)))
    more = changed >= 5 and n < 3
    print('Round %d closed: %d groups, %d changed. clashes.md updated.' % (n, len(groups), changed))
    print('NEXT: ' + ('another round (check.py cardlist)' if more else 'clash check done, rebuild index and deck'))


# --- duplicates: runs before the clash check. A script finds the candidates across every screen, agents judge them ---

DUPE_RESULTS = ['inside', 'combined', 'trimmed', 'different']
DUPE_HI, DUPE_LO, DUPE_MAX = 0.30, 0.24, 4   # always a candidate / a card's closest neighbour above this / partners per card
STOP = set(('the a an and or of to in on for with is it its at as by be this that from your you their they we our not no '
            'only one each when what which who how more less new same than then so but if into out up down over under all '
            'any can will would should get set show shows see make keep stays there here like just also both every add '
            'app card cards people user users screen page tap button').split())


def dupe_round(fit):
    done = sorted(glob.glob(os.path.join(fit, 'fit', 'dupes', 'r*')))
    n = len(done)
    if n and not os.path.exists(os.path.join(done[-1], 'closed.json')):
        return n, done[-1]
    return n + 1, os.path.join(fit, 'fit', 'dupes', 'r%d' % (n + 1))


def card_text(p, where=''):
    return ' '.join([p['title'], p['question'], p['why'] or p['yes'] or p['tldr'], where,
                     p['sections'].get('Proposal', '')[:1200], p['sections'].get('Problem', '')[:400]])


def similar_pairs(props, plan):
    """Every pair of live cards whose words overlap (tf-idf cosine), across all areas. Returns [(score, a, b)]."""
    import math
    from collections import Counter
    docs = {}
    for k, p in props.items():
        words = [w for w in re.findall(r'[a-z]{3,}', card_text(p, plan.get(k, {}).get('where', '')).lower()) if w not in STOP]
        docs[k] = Counter(words)
    df = Counter(w for c in docs.values() for w in c)
    n = len(docs) or 1
    vec = {}
    for k, c in docs.items():
        v = {w: (1 + math.log(x)) * math.log(n / df[w]) for w, x in c.items() if df[w] < n}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vec[k] = {w: x / norm for w, x in v.items()}
    ks = sorted(vec)
    score = {}
    for i, a in enumerate(ks):
        va = vec[a]
        for b in ks[i + 1:]:
            vb = vec[b]
            if len(va) > len(vb):
                s = sum(x * va.get(w, 0) for w, x in vb.items())
            else:
                s = sum(x * vb.get(w, 0) for w, x in va.items())
            if s >= DUPE_LO:
                score[(a, b)] = s
    mine = {}
    for pr, s in score.items():
        for k in pr:
            mine.setdefault(k, []).append((s, pr))
    top = {k: {pr for s, pr in sorted(v, reverse=True)[:DUPE_MAX]} for k, v in mine.items()}
    # a pair stays when it is among the closest few of either card: above HI, or the closest one above LO
    keep = {pr for pr, s in score.items() if s >= DUPE_HI and (pr in top[pr[0]] or pr in top[pr[1]])}
    for k, v in mine.items():
        keep.add(max(v)[1])
    return sorted(((score[pr],) + pr for pr in keep), reverse=True)


def cmd_dupes(fit):
    props = live(loop_props(fit), fit)
    marks = load(os.path.join(fit, 'picks.json'), {}) or {}
    n, d = dupe_round(fit)
    os.makedirs(d, exist_ok=True)
    plan_list = load(os.path.join(fit, 'fit', 'plan.json'), [])
    plan = {p['p']: p for p in plan_list}
    json.dump(frozen_now(fit), open(os.path.join(d, 'frozen.json'), 'w'), indent=0)
    # both cards already marked: the call is made, the pair is not judged (the frozen rule)
    pairs = [x for x in similar_pairs(props, plan) if not (x[1] in marks and x[2] in marks)]
    # batches: pairs that share a card go to one judge; a big set is split into parts B03a, B03b run in order
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for s, a, b in pairs:
        parent[root(a)] = root(b)
    comps = {}
    for x in pairs:
        comps.setdefault(root(x[1]), []).append(x)
    batches, cur = [], []
    for comp in sorted(comps.values(), key=lambda c: -c[0][0]):
        if len(comp) > 15:
            if cur:
                batches.append(cur)
                cur = []
            comp.sort(key=lambda x: (min(x[1], x[2]), -x[0]))
            batches.append([comp[i:i + 12] for i in range(0, len(comp), 12)])
            continue
        if cur and (len(cur) + len(comp) > 15 or len({c for x in cur + comp for c in x[1:]}) > 22):
            batches.append(cur)
            cur = []
        cur += comp
    if cur:
        batches.append(cur)
    nums = [int(k[2:]) for k in loop_props(fit)] + [int(p['p'][2:]) for p in plan_list]
    nxt = max(nums or [0]) + 1
    out = []
    for i, b in enumerate(batches, 1):
        parts = b if b and isinstance(b[0], list) else [b]
        for j, part in enumerate(parts):
            name = 'B%02d%s' % (i, 'abcdefghijklmnop'[j] if len(parts) > 1 else '')
            cards = sorted({c for x in part for c in x[1:]})
            new_ids = ['P-%03d' % (nxt + k) for k in range(max(1, len(cards) // 2))]
            nxt += len(new_ids)
            out.append({'batch': name, 'pairs': [{'a': a, 'b': b2, 'score': round(s, 2)} for s, a, b2 in part],
                        'cards': cards, 'new_ids': new_ids})
    json.dump(out, open(os.path.join(d, 'batches.json'), 'w'), ensure_ascii=False, indent=1)
    lines = ['# Duplicate candidates, round %d' % n, '', 'batch | score | card | card', '']
    for b in out:
        for x in b['pairs']:
            lines.append('%s | %.2f | %s%s: %s | %s%s: %s' % (
                b['batch'], x['score'], x['a'], ' (%s, frozen)' % marks[x['a']]['v'] if x['a'] in marks else '', cell(props[x['a']]['question'] or props[x['a']]['title']),
                x['b'], ' (%s, frozen)' % marks[x['b']]['v'] if x['b'] in marks else '', cell(props[x['b']]['question'] or props[x['b']]['title'])))
    open(os.path.join(d, 'candidates.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    if not out:
        json.dump({'pairs': 0, 'changed': 0}, open(os.path.join(d, 'closed.json'), 'w'))
        print('Round %d: no duplicate candidates among %d live cards.' % (n, len(props)))
        return
    print('Round %d: %d live cards, %d candidate pairs in %d judge batches (batches.json, candidates.md)' % (
        n, len(props), sum(len(b['pairs']) for b in out), len(out)))
    for b in out:
        print('  %s: %d pairs, %d cards, new ids %s' % (b['batch'], len(b['pairs']), len(b['cards']), ' '.join(b['new_ids'])))
    if any(b['batch'][-1].isalpha() for b in out):
        print('Batches with a letter (B03a, B03b, ...) share cards: run them one after another, in letter order.')


def cmd_dupes_done(fit):
    props = loop_props(fit)
    marks = load(os.path.join(fit, 'picks.json'), {}) or {}
    n, d = dupe_round(fit)
    batches = load(os.path.join(d, 'batches.json'))
    if batches is None:
        sys.exit('No batches.json in the open round. Run "check.py dupes" first.')
    frozen = load(os.path.join(d, 'frozen.json'), {}) or {}
    now = frozen_now(fit)
    for f, h in frozen.items():
        if now.get(f) != h:
            bad('%s was marked in the deck before this round and its file changed. Undo that change.' % f)
    plan_path = os.path.join(fit, 'fit', 'plan.json')
    plan = load(plan_path, [])
    in_plan = {p['p'] for p in plan}
    decided, changed, report, new_cards = [], 0, [], []
    for b in batches:
        path = os.path.join(d, 'judged-%s.jsonl' % b['batch'])
        if not os.path.exists(path):
            bad('%s: judge has not run (judged-%s.jsonl missing)' % (b['batch'], b['batch']))
            continue
        rows = list(lines_of(path))
        if not rows or not rows[-1][1].get('done'):
            bad('judged-%s.jsonl: last line must be {"done": true}' % b['batch'])
        for ln, o in rows:
            if o.get('done'):
                continue
            tag = '%s line %d %s' % (b['batch'], ln, o.get('result'))
            r, cards, keep, new = o.get('result'), o.get('cards') or [], o.get('keep', ''), o.get('new', '')
            if r not in DUPE_RESULTS:
                bad('%s: result must be one of %s' % (tag, ', '.join(DUPE_RESULTS)))
                continue
            if len(set(cards)) < 2 or any(c not in props for c in cards):
                bad('%s: "cards" must list 2 or more known cards' % tag)
                continue
            if not o.get('note'):
                bad('%s: no "note" (one plain line for the owner)' % tag)
            decided.append(set(cards))
            gone = [c for c in cards if c != keep]
            if r == 'inside':
                if keep not in cards or (props[keep]['decision'] == 'Cut'):
                    bad('%s: "keep" must be a card of the line that is not Cut' % tag)
                for c in gone:
                    if c in marks:
                        bad('%s: %s was already marked in the deck and must not be cut (keep it, or use trimmed)' % (tag, c))
                    elif props[c]['decision'] != 'Cut' or keep not in props[c]['sections'].get('Decision', ''):
                        bad('%s: %s must be Cut, with "Cut: inside %s" under ## Decision' % (tag, c, keep))
            elif r == 'combined':
                p = props.get(new)
                if new not in b['new_ids']:
                    bad('%s: "new" must be one of this batch\'s ids: %s' % (tag, ' '.join(b['new_ids'])))
                elif not p:
                    bad('%s: no proposal file for the new card %s' % (tag, new))
                else:
                    if p['problems']:
                        bad('%s: %s: %s' % (tag, new, '; '.join(p['problems'])))
                    if not os.path.exists(os.path.join(fit, 'visuals', new + '.png')):
                        bad('%s: %s has no picture (visuals/%s.png)' % (tag, new, new))
                    if any(c not in p['text'] for c in cards):
                        bad('%s: %s must name every card it combines (%s)' % (tag, new, ' '.join(cards)))
                    new_cards.append((new, cards))
                for c in cards:
                    if c in marks:
                        bad('%s: %s was already marked in the deck: a combined card may only take open cards' % (tag, c))
                    elif props[c]['decision'] != 'Cut' or new not in props[c]['sections'].get('Decision', ''):
                        bad('%s: %s must be Cut, with "Cut: combined into %s" under ## Decision' % (tag, c, new))
            elif r == 'trimmed':
                if keep not in cards:
                    bad('%s: "keep" must be the card that covers the other' % tag)
                for c in gone:
                    if c in marks:
                        bad('%s: %s is marked and frozen: trim the open card, keep the marked one' % (tag, c))
                    elif keep not in props[c]['depends']:
                        bad('%s: %s was trimmed to its extra part, so it must depend on %s (Depends on column)' % (tag, c, keep))
            if r != 'different':
                changed += 1
            report.append('| %s | %s | %s | %s |' % (', '.join(cards), r, new or keep, cell(o.get('note', ''))))
        for x in b['pairs']:
            pair = {x['a'], x['b']}
            if not any(pair <= s for s in decided) and not any((props.get(c) or {}).get('decision') == 'Cut' for c in pair):
                bad('%s: pair %s %s was not judged' % (b['batch'], x['a'], x['b']))
    if probs:
        finish('')
    # a combined card takes the best plan place of the cards it replaces
    pos = {p['p']: i for i, p in enumerate(plan)}
    for new, cards in new_cards:
        if new in in_plan:
            continue
        src = min((c for c in cards if c in pos), key=lambda c: pos[c], default=None)
        entry = dict(plan[pos[src]]) if src else {'idea': '', 'value': 0, 'effort': '', 'where': '', 'tier': TIERS[-1]}
        entry['p'] = new
        entry['combines'] = cards
        plan.insert(pos[src] if src else len(plan), entry)
        pos = {p['p']: i for i, p in enumerate(plan)}
    json.dump(plan, open(plan_path, 'w'), ensure_ascii=False, indent=1)
    json.dump({'pairs': sum(len(b['pairs']) for b in batches), 'changed': changed}, open(os.path.join(d, 'closed.json'), 'w'))
    path = os.path.join(fit, 'duplicates.md')
    head = '' if os.path.exists(path) else '# Duplicate check\n\nCards that said the same thing at the core, and what was done. A cut card is not in the deck; its file says where it went.\n'
    with open(path, 'a', encoding='utf-8') as f:
        f.write(head + '\n## Round %d\n\n| Cards | Done | Card that stays | What |\n|---|---|---|---|\n%s\n' % (n, '\n'.join(report)))
    more = changed >= 5 and n < 2
    print('Round %d closed: %d candidate pairs, %d changed, %d new combined cards. duplicates.md updated.' % (
        n, sum(len(b['pairs']) for b in batches), changed, len(new_cards)))
    print('NEXT: ' + ('another round (check.py dupes): combined cards can repeat others' if more else 'duplicate check done, now the clash check (check.py cardlist)'))
