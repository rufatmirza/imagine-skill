#!/usr/bin/env python3
"""
Makes the folder of a run and copies the tools into it.

  init_run.py <product folder or worktree> <name> [--dir docs/imagine/2026-01-31-home]

The folder is docs/imagine/<today>-<name>/ unless --dir says otherwise. Files that are there already are never overwritten,
so it is safe to run again.
"""
import datetime
import os
import re
import shutil
import sys

SKILL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TOOLS = ('loop_lib.py', 'check_proposals.py', 'build_ceo_deck.py', 'deck_template.html', 'ceo_server.py', 'apply_picks.py', 'sheet.swift', 'table.swift', 'visual.sh')
FOLDERS = ('screenshots/before', 'screenshots/after', 'screenshots/small', 'visuals/specs', 'proposals', 'fit', 'tools',
           'studio/pitches', 'studio/sketches', 'studio/work', 'studio/talk/r1', 'studio/talk/r2', 'studio/drafts/r1', 'studio/drafts/r2',
           'studio/drafts/repair', 'studio/review')


def main():
    a, rel = sys.argv[1:], None
    if '--dir' in a:
        i = a.index('--dir')
        rel = a[i + 1]
        del a[i:i + 2]
    if not a or not os.path.isdir(a[0]) or not (rel or len(a) > 1):
        sys.exit(__doc__.strip())
    rel = rel or 'docs/imagine/%s-%s' % (datetime.date.today().isoformat(), re.sub(r'[^a-z0-9]+', '-', a[1].lower()).strip('-'))
    fit = os.path.join(os.path.realpath(a[0]), rel)
    for d in FOLDERS:
        os.makedirs(os.path.join(fit, d), exist_ok=True)
    for src, to in [('scripts/tools/' + t, 'tools/' + t) for t in TOOLS] + [('references/proposal-format.md', 'proposals/README.md')]:
        full = os.path.join(fit, to)
        if not os.path.exists(full):
            shutil.copyfile(os.path.join(SKILL, src), full)
    os.chmod(os.path.join(fit, 'tools', 'visual.sh'), 0o755)
    index = os.path.join(fit, 'proposals', 'index.md')
    if not os.path.exists(index):
        with open(index, 'w', encoding='utf-8') as f:
            f.write('# Proposal index\n\nBuilt by check.py index: do not edit by hand.\n')
    print(fit)


if __name__ == '__main__':
    main()
