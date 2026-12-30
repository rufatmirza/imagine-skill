#!/usr/bin/env python3
"""Serves the run's folder and saves the CEO's picks from deck.html.
   python3 <fit>/tools/ceo_server.py [port]   (binds 127.0.0.1 only)
GET /api/picks -> picks.json. POST /api/pick {id, pick:{v, note}|null} -> updates picks.json and rewrites
picks.txt in index order, in the lines apply_picks.py reads ("P-###: Approve with changes: <note>")."""
import http.server
import json
import os
import re
import sys

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loop_lib import read_index  # noqa: E402

JSON_PATH, TXT_PATH = os.path.join(BASE, 'picks.json'), os.path.join(BASE, 'picks.txt')
NAMES = {'Approve': 'Approve', 'Changes': 'Approve with changes', 'Reject': 'Reject', 'Skip': 'Skip', 'Later': 'Later'}


def load():
    if os.path.exists(JSON_PATH):
        return json.load(open(JSON_PATH, encoding='utf-8'))
    picks = {}
    if os.path.exists(TXT_PATH):  # picks made in chat before the deck existed
        for l in open(TXT_PATH, encoding='utf-8'):
            m = re.match(r'(P-\d{3}):\s*(Approve with changes|Approve|Reject|Skip|Later)(?::\s*(.*))?$', l.strip())
            if m:
                v = {v: k for k, v in NAMES.items()}[m.group(2)]
                note = m.group(3) or ''
                look = re.fullmatch(r'look ([A-D])', note.strip())
                if v == 'Approve' and look:
                    picks[m.group(1)] = {'v': v, 'look': look.group(1)}
                else:
                    picks[m.group(1)] = {'v': v, 'note': note} if note else {'v': v}
    return picks


def write(picks):
    json.dump(picks, open(JSON_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    order = [r['id'] for r in read_index(BASE)[0]]
    lines = []
    for i in order + sorted(set(picks) - set(order)):
        p = picks.get(i)
        if not p or p.get('v') not in NAMES:
            continue
        note = ' '.join((p.get('note') or '').split())
        extra = ': ' + note if p['v'] in ('Changes', 'Later') and note else ': look ' + p['look'] if p['v'] == 'Approve' and p.get('look') else ''
        lines.append('%s: %s%s' % (i, NAMES[p['v']], extra))
    open(TXT_PATH, 'w', encoding='utf-8').write('\n'.join(lines) + ('\n' if lines else ''))


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=BASE, **k)

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        if self.path.split('?')[0] == '/api/picks':
            return self.send_json(load())
        return super().do_GET()

    def do_POST(self):
        if self.path != '/api/pick':
            return self.send_json({'error': 'not found'}, 404)
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0)) or 0) or b'{}')
        pid, pick = body.get('id', ''), body.get('pick')
        if not re.fullmatch(r'P-\d{3}', pid):
            return self.send_json({'error': 'bad id'}, 400)
        picks = load()
        if pick and pick.get('v') in NAMES:
            picks[pid] = {'v': pick['v'], **({'note': str(pick.get('note', ''))[:2000]} if pick['v'] in ('Changes', 'Later') else {})}
            if pick['v'] == 'Approve' and re.fullmatch(r'[A-D]', str(pick.get('look', ''))):
                picks[pid]['look'] = pick['look']
        else:
            picks.pop(pid, None)
        write(picks)
        return self.send_json({'ok': True})


port = int(sys.argv[1]) if len(sys.argv) > 1 else 5243
http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
