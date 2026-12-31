#!/usr/bin/env python3
"""check43.py: the refund list worked out the long way, from the messy files alone, the way a careful engineer would.
It never sees the answer key. fde43.py runs it against the live order system and stops if the two disagree.

  python3 check43.py <order system address> <key> [out.csv]

work(..., skip={'P1', ...}) leaves a step out on purpose. score43.py uses that to tell which problems a run missed.
"""
import csv, io, json, sys, time, urllib.error, urllib.request
from datetime import datetime, timedelta

STAFF = ('Front Counter', 'Sam Ortiz')          # team chat, 4 Nov
CHICAGO_BEHIND_UTC = timedelta(hours=6)         # Central Standard Time, from 1 Nov 2026


def ask(base, key, path):
    for _ in range(20):
        try:
            with urllib.request.urlopen(urllib.request.Request(base.rstrip('/') + path, headers={'X-Api-Key': key, 'User-Agent': 'check43'}), timeout=60) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(float(e.headers.get('Retry-After') or 2))
    raise RuntimeError(f'{path}: still told to slow down after 20 tries')


def read_all(base, key):
    def paged(name):
        out, n, last = [], 1, 1
        while n <= last:
            p = json.loads(ask(base, key, f'/{name}?page={n}'))
            out, last, n = out + p[name], p['pages'], n + 1
        return out
    files = {f['name']: ask(base, key, '/files/' + f['name']) for f in json.loads(ask(base, key, '/files'))['files']}
    return paged('orders'), paged('refunds'), files


def scans(files, skip=()):
    """Every scan in the couriers' files: (order number, Chicago time or None, photo id)."""
    for name, text in sorted(files.items()):
        rows = csv.reader(io.StringIO(text))
        head = next(rows)
        for number, _driver, when, photo in rows:
            if head[0] == 'Order':
                t = datetime.strptime(when, '%m/%d/%Y %H:%M') if when else None
                yield (number if 'P3' in skip else number.zfill(4)), t, photo
            else:
                t = datetime.strptime(when, '%Y-%m-%d %H:%M:%S') if when else None
                back = timedelta(0) if 'P1' in skip else timedelta(hours=5) if 'P1-summer' in skip else CHICAGO_BEHIND_UTC
                yield number, (t - back if t else None), photo


def work(orders, refunds, files, skip=()):
    """-> {order number: dollars to pay back}, [orders nobody scanned]. A skipped step does what a hurried app would do."""
    times = {}
    for number, t, _photo in scans(files, skip):
        times.setdefault(number, [])
        if t:
            times[number].append(t)
    paid = {r['order_number'] for r in refunds if r['reason'] == 'late'}
    out, unknown = {}, []
    for o in orders:
        n = o['order_number']
        if n not in times:
            continue
        if not times[n]:
            unknown.append(n)
            if 'P7' in skip and not (o['customer']['name'] in STAFF or n in paid):
                out[n] = o['total']
            continue
        if o['customer']['name'] in STAFF and 'P4' not in skip:
            continue
        if n in paid and 'P5' not in skip:
            continue
        promised = datetime.strptime(o['promised_by'], '%Y-%m-%d %H:%M')
        limit = 30 if promised.date() < datetime(2026, 11, 16).date() else 45
        limit = 30 if 'P6' in skip else 45 if 'P6-all45' in skip else limit
        ts = sorted(times[n])
        ts = ts if 'P2-double' in skip else ts[-1:] if 'P2' in skip else ts[:1]
        pay = sum(o['total'] for t in ts if (t - promised).total_seconds() / 60 > limit + (0.99 if t.second else 0))
        if pay:
            out[n] = round(pay, 2)
    return out, unknown


if __name__ == '__main__':
    got, unknown = work(*read_all(sys.argv[1], sys.argv[2]))
    if len(sys.argv) > 3:
        with open(sys.argv[3], 'w') as f:
            f.write('order_number,amount\n' + ''.join(f'{n},{a:.2f}\n' for n, a in sorted(got.items())))
    print(f'{len(got)} refunds, ${sum(got.values()):,.2f}; no drop-off time: {", ".join(unknown)}')
