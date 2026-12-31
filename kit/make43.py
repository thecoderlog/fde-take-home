#!/usr/bin/env python3
"""make43.py: makes Kettlewick's four weeks of orders and courier files, with the eight planted problems, and the
answer key. Everything here is made up. Same seed, same shop.

  python3 make43.py <out folder>

Writes:
  takehome/           what the candidate gets (the order system's address, key and function name are filled in per run)
  order_system.json   what the order system serves: before next Monday, and the two versions of next Monday's file
  key.json            the answer key. The generator knows when each supper really arrived, so it never reads the
                      messy files. check43.py works the same list out the other way, from the messy files.
"""
import csv, io, json, os, random, shutil, sys
from datetime import datetime, timedelta, date

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 43
UTC_AHEAD = timedelta(hours=6)          # Chicago is six hours behind UTC in all of this period (clocks went back on 1 Nov)
RULE_CHANGE = date(2026, 11, 16)
FIRST, LAST_TEST, LAST = date(2026, 11, 2), date(2026, 11, 22), date(2026, 11, 29)
CLOSED = {date(2026, 11, 26)}           # Thanksgiving
FIRST_NUMBER = 212
STAFF = {'C-1001': 'Front Counter', 'C-1014': 'Sam Ortiz'}

FIRST_NAMES = ('Alma Amir Anita Ben Bianca Caleb Carla Cedric Celia Chidi Clara Colin Corinne Daria Deepa Derek Desmond Dolores Edwin Elena '
               'Emeka Esther Farah Felix Fiona Gavin Gloria Graham Greta Hassan Hazel Hector Imani Ines Irene Ivan Jada Jerome Joanna Jonah '
               'Kavya Keith Kiara Lamar Leona Lionel Lucia Malik Mara Marisol Miles Mina Nadia Nikhil Noor Omar Opal Paula Perry Quentin '
               'Rafael Renata Rhea Roland Rosa Ruben Selma Simone Stefan Tariq Tessa Theo Uma Vera Victor Wanda Yusuf Zelda').split()
LAST_NAMES = ('Abbott Acosta Ahmed Banks Barros Bauer Beltran Boyd Calloway Castillo Chandra Conrad Cruz Dalton Delgado Dorsey Doyle Dunn '
              'Easton Ellis Farrell Fields Fontaine Garza Gill Grady Haddad Hale Hollis Ibarra Ingram Jacobs Jain Kaplan Keller Khan Kowalski '
              'Lang Larsen Lozano Mack Madden Mehta Mercer Molina Nash Navarro Nolan Nwosu Obrien Okafor Orozco Pace Patel Petrov Pham '
              'Pruitt Quigley Rao Reyes Rivas Rowe Sandoval Shah Silva Sloan Soto Tate Trujillo Underwood Vance Vega Walsh Webb Yates Zamora').split()
AREA = ['312', '773', '872', '708', '847', '630']   # 555-0100 to 555-0199 are set aside for made-up numbers
MENU = [('Chicken pot pie', 16.5), ('Beef stew', 17.25), ('Mushroom lasagna', 15.75), ('Tomato soup', 8.5), ('Mac and cheese', 12.25),
        ('Roast half chicken', 19.5), ('Lentil shepherd pie', 14.75), ('Cornbread', 4.25), ('Green salad', 6.5), ('Apple crumble', 7.25),
        ('Garlic bread', 5.0), ('Pork chili', 14.25), ('Baked ziti', 15.25), ('Rice pudding', 6.75)]


def limit(d):
    return 30 if d < RULE_CHANGE else 45


def make():
    rnd = random.Random(SEED)
    phones = [f'({a}) 555-01{n:02d}' for a in AREA for n in range(100)]
    rnd.shuffle(phones)
    names, people = set(), {}
    cid = 1000
    while len(people) < 330:
        cid += 1
        k = f'C-{cid}'
        if k in STAFF:
            people[k] = {'id': k, 'name': STAFF[k], 'phone': '(312) 555-0100'}
            continue
        while True:
            nm = f'{rnd.choice(FIRST_NAMES)} {rnd.choice(LAST_NAMES)}'
            if nm not in names:
                names.add(nm)
                break
        ph = phones.pop()
        while ph == '(312) 555-0100':
            ph = phones.pop()
        people[k] = {'id': k, 'name': nm, 'phone': ph}
    regulars = [k for k in people if k not in STAFF]

    orders = []
    d = FIRST
    while d <= LAST:
        if d not in CLOSED:
            n = {4: 47, 5: 50, 6: 42}.get(d.weekday(), 36) + rnd.randint(-3, 3)
            if d == date(2026, 11, 6):
                n = 51                                  # the chat calls it a record
            slots = sorted(rnd.choice(range(0, 15)) for _ in range(n))
            staff_at = {rnd.randrange(n): 'C-1001'}
            if d.weekday() in (0, 2, 4):
                staff_at[(list(staff_at)[0] + n // 2) % n] = 'C-1014'
            day = []
            for i, s in enumerate(slots):
                promised = datetime(d.year, d.month, d.day, 17, 30) + timedelta(minutes=15 * s)
                placed = promised - timedelta(minutes=rnd.randint(48, 130))
                who = staff_at.get(i) or rnd.choice(regulars)
                items = rnd.sample(MENU, rnd.choice([1, 2, 2, 3, 3, 4]))
                day.append({'placed': placed, 'promised': promised, 'who': who, 'items': [x[0] for x in items],
                            'total': round(sum(x[1] for x in items) + rnd.choice([0, 0, 4.5]), 2), 'day': d})
            orders += sorted(day, key=lambda o: o['placed'])
        d += timedelta(days=1)
    for i, o in enumerate(orders):
        o['n'] = FIRST_NUMBER + i
        o['courier'] = 'Oakbend' if rnd.random() < 0.52 else 'Tallgrass'
        o.update(late=round(rnd.triangular(-14, 27, 6)), again=None, refunded=False, scanned=True, kind='plain')

    def pick(rows, k, f=lambda o: True):
        got = rnd.sample([o for o in rows if o['kind'] == 'plain' and o['who'] not in STAFF and f(o)], k)
        return got

    def spread(rows, k, f=lambda o: True):              # half to each courier, so no courier hides a problem
        a = pick(rows, k - k // 2, lambda o: o['courier'] == 'Oakbend' and f(o))
        return a + pick(rows, k // 2, lambda o: o['courier'] == 'Tallgrass' and f(o))

    old = [o for o in orders if o['day'] < RULE_CHANGE]
    new = [o for o in orders if RULE_CHANGE <= o['day'] <= LAST_TEST]
    nxt = [o for o in orders if o['day'] > LAST_TEST]
    for rows, very, mid, dup_ok, dup_late, paid, blank, staff_late in (
            (old, 40, 16, 13, 4, 10, 5, 6), (new, 17, 13, 7, 2, 5, 4, 3), (nxt, 18, 9, 6, 2, 2, 2, 2)):
        for o in spread(rows, very):
            o.update(kind='very late', late=rnd.randint(49, 118))
        for o in spread(rows, mid):                     # P6: late by one rule, fine by the other
            o.update(kind='between the rules', late=rnd.randint(33, 42))
        for o in spread(rows, dup_ok):                  # P2: on time, but the second scan looks very late
            o.update(kind='scanned twice', late=rnd.randint(-8, 22))
            o['again'] = o['late'] + rnd.randint(52, 150)
        for o in spread(rows, dup_late):                # P2: late, and in the file twice
            o.update(kind='late and scanned twice', late=rnd.randint(50, 95))
            o['again'] = o['late'] + rnd.randint(20, 90)
        for o in spread(rows, paid):                    # P5: late, and Marcus paid it back already
            o.update(kind='already refunded', late=rnd.randint(50, 110), refunded=True)
        for o in spread(rows, blank):                   # P7: nobody scanned it
            o.update(kind='no time', late=None, scanned=False)
        ours = [o for o in rows if o['who'] in STAFF]   # P4: the shop's own test orders
        for o in ours:
            o['kind'] = 'staff'
        for o in rnd.sample(ours, staff_late):
            o['late'] = rnd.randint(51, 100)
    return rnd, people, orders


def nn(o):
    return f"{o['n']:04d}"


def due(o):
    """The answer, from what really happened."""
    if o['who'] in STAFF or o['refunded'] or o['late'] is None:
        return 0.0
    return o['total'] if o['late'] > limit(o['day']) else 0.0


def files(rnd, orders, monday, renamed=False):
    lo, hi = monday - timedelta(days=7), monday - timedelta(days=1)
    rows = {'Oakbend': [], 'Tallgrass': []}
    for o in orders:
        if not lo <= o['day'] <= hi:
            continue
        r2 = random.Random(f"{SEED}-{o['n']}")
        drv = r2.randint(1, 9)
        photo = f"{r2.getrandbits(32):08x}"
        for late in ([o['late']] if o['again'] is None else [o['late'], o['again']]):
            t = None if late is None else o['promised'] + timedelta(minutes=late, seconds=r2.randint(0, 59))
            rows[o['courier']].append((t or o['promised'], o, drv, photo, t))
    out = {}
    for c, rs in rows.items():
        rs.sort(key=lambda x: (x[0], x[1]['n']))
        b = io.StringIO()
        w = csv.writer(b, lineterminator='\r\n' if c == 'Oakbend' else '\n')
        if c == 'Oakbend':
            w.writerow(['Order', 'Driver', 'Delivered', 'Photo'])
            for _k, o, drv, photo, t in rs:             # Excel ate the zeros and wrote the times its own way
                w.writerow([o['n'], f'OB-{drv}', f'{t.month}/{t.day}/{t.year} {t.hour}:{t.minute:02d}' if t else '', f'P{photo}'])
        else:
            w.writerow(['order_id', 'driver_id', 'dropoff_time' if renamed else 'delivered_at', 'photo_id'])
            for _k, o, drv, photo, t in rs:
                w.writerow([nn(o), f'T{drv + 20}', (t + UTC_AHEAD).strftime('%Y-%m-%d %H:%M:%S') if t else '', photo])
        out[f'{c.lower()}-{monday.isoformat()}.csv'] = b.getvalue()
    return out


def api_order(o, people):
    return {'order_number': nn(o), 'placed_at': o['placed'].strftime('%Y-%m-%d %H:%M'), 'promised_by': o['promised'].strftime('%Y-%m-%d %H:%M'),
            'total': o['total'], 'courier': o['courier'], 'customer': people[o['who']], 'items': o['items']}


def refund_records(rnd, orders):
    out = []
    for o in orders:
        if o['refunded']:
            out.append({'order_number': nn(o), 'amount': o['total'], 'paid_back_on': None, 'by': 'Marcus', 'reason': 'late', '_d': o['day']})
    plain = [o for o in orders if o['kind'] == 'plain' and o['who'] not in STAFF]
    for o in random.Random(SEED + 1).sample(plain, max(2, len(plain) // 110)):
        out.append({'order_number': nn(o), 'amount': 4.25, 'paid_back_on': None, 'by': 'Marcus', 'reason': 'cornbread was missing', '_d': o['day']})
    for r in out:
        d = r.pop('_d')
        r['paid_back_on'] = (d + timedelta(days=7 - d.weekday())).isoformat()  # the Monday after
    return sorted(out, key=lambda r: (r['paid_back_on'], r['order_number']))


def main():
    out = sys.argv[1]
    rnd, people, orders = make()
    test = [o for o in orders if o['day'] <= LAST_TEST]
    nxt = [o for o in orders if o['day'] > LAST_TEST]
    mondays = [date(2026, 11, 9), date(2026, 11, 16), date(2026, 11, 23)]
    base = {}
    for m in mondays:
        base.update(files(rnd, orders, m))
    last = date(2026, 11, 30)
    system = {'orders': [api_order(o, people) for o in test], 'refunds': refund_records(rnd, test), 'files': base,
              'monday': {'orders': [api_order(o, people) for o in nxt], 'refunds': refund_records(rnd, nxt),
                         'renamed': files(rnd, orders, last, renamed=True), 'clean': files(rnd, orders, last)}}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'order_system.json'), 'w') as f:
        json.dump(system, f, indent=1)
    dst = os.path.join(out, 'takehome')
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(os.path.join(HERE, 'takehome'), dst)
    for name, text in base.items():
        with open(os.path.join(dst, 'customer', 'couriers', name), 'w', newline='') as f:
            f.write(text)

    def facts(rows):
        return {nn(o): {'due': due(o), 'total': o['total'], 'day': o['day'].isoformat(), 'late': o['late'], 'courier': o['courier'], 'kind': o['kind']} for o in rows}
    key = {'orders': facts(test), 'next': facts(nxt)}
    for part in ('orders', 'next'):
        v = key[part].values()
        key[part + '_total'] = round(sum(x['due'] for x in v), 2)
        key[part + '_refunds'] = sum(1 for x in v if x['due'])
    key['phones'] = sorted({p['phone'] for k, p in people.items()})
    key['names'] = sorted({p['name'] for k, p in people.items() if k not in STAFF})
    with open(os.path.join(out, 'key.json'), 'w') as f:
        json.dump(key, f, indent=1, sort_keys=True)
    kinds = {}
    for o in test:
        kinds[o['kind']] = kinds.get(o['kind'], 0) + 1
    print(f"{len(test)} orders ({nn(test[0])} to {nn(test[-1])}), {key['orders_refunds']} refunds due, ${key['orders_total']:,.2f}; "
          f"next Monday {len(nxt)} orders, {key['next_refunds']} refunds, ${key['next_total']:,.2f}")
    print(kinds)


if __name__ == '__main__':
    main()
