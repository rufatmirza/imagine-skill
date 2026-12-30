#!/usr/bin/env python3
"""
Keeps a deck reachable. The desktop app stops the servers it started when nobody uses them, and then the link is dead.
This server runs on its own and always has the same address.

  deck.py open <fit> [page.html] [--browser]   starts the server if it is not running, checks the page loads, prints the link
  deck.py stop <fit>                           stops this deck's server (after the picks are built)

It also puts "Open the deck.command" in the folder: a double click opens the deck, also after a restart of the Mac.
It listens on this Mac only (127.0.0.1).
"""
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zlib

STATE = 'deck-server.json'


def get(port, path):
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d/%s' % (port, path), timeout=3) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b''
    except (OSError, ValueError):
        return 0, b''


def ours(fit, port):
    """The server on this port serves this folder, not another run's."""
    code, body = get(port, STATE)
    try:
        return code == 200 and json.loads(body).get('fit') == fit
    except ValueError:
        return False


def free(port):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(('127.0.0.1', port))
            return True
        except OSError:
            return False


def save(fit, state):
    with open(os.path.join(fit, STATE), 'w', encoding='utf-8') as f:
        json.dump(state, f)


def saved(fit):
    try:
        with open(os.path.join(fit, STATE), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def start(fit, page):
    server = os.path.join(fit, 'tools', 'ceo_server.py')
    if not os.path.exists(server):
        sys.exit('No tools/ceo_server.py in %s. Make the folder with init_run.py first.' % fit)
    port = saved(fit).get('port')
    if not (port and ours(fit, port)):
        first = port or 5500 + zlib.crc32(fit.encode()) % 400      # the same folder gets the same port again
        port = next((p for p in [first] + list(range(5500, 5900)) if free(p)), None)
        if not port:
            sys.exit('No free port between 5500 and 5900.')
        save(fit, {'fit': fit, 'port': port})
        p = subprocess.Popen([sys.executable, server, str(port)], cwd=fit, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        save(fit, {'fit': fit, 'port': port, 'pid': p.pid})
        for _ in range(40):
            if ours(fit, port):
                break
            time.sleep(0.15)
        else:
            sys.exit('The server did not start on port %d.' % port)
    code, _ = get(port, page)
    if code != 200:
        sys.exit('The server runs on port %d, but %s gives %s.' % (port, page, code or 'no answer'))
    click = os.path.join(fit, 'Open the deck.command')
    with open(click, 'w', encoding='utf-8') as f:
        f.write('#!/bin/bash\nexec /usr/bin/env python3 "%s" open "$(cd "$(dirname "$0")" && pwd)" %s --browser\n' % (os.path.abspath(__file__), page))
    os.chmod(click, 0o755)
    return 'http://127.0.0.1:%d/%s' % (port, page)


def stop(fit):
    s = saved(fit)
    pid, port = s.get('pid'), s.get('port')
    if not (pid and port and ours(fit, port)):
        return print('Not running.')
    cmd = subprocess.run(['ps', '-o', 'command=', '-p', str(pid)], capture_output=True, text=True).stdout
    if os.path.join(fit, 'tools', 'ceo_server.py') not in cmd:
        sys.exit('Process %d is not this deck\'s server. Nothing stopped.' % pid)
    os.kill(pid, signal.SIGTERM)
    print('Stopped.')


def main():
    a = [x for x in sys.argv[1:] if x != '--browser']
    if len(a) < 2 or a[0] not in ('open', 'stop'):
        sys.exit(__doc__.strip())
    fit = os.path.realpath(os.path.expanduser(a[1]))
    if a[0] == 'stop':
        return stop(fit)
    link = start(fit, a[2] if len(a) > 2 else 'deck.html')
    print(link)
    if '--browser' in sys.argv:
        subprocess.run(['open', link])


if __name__ == '__main__':
    main()
