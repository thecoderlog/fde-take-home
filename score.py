#!/usr/bin/env python3
"""score.py: opens your running app the way a stranger would and checks it against the answer key.

  python3 score.py http://127.0.0.1:8000 --reply ../my-answer/reply.md     your first three weeks
  python3 score.py http://127.0.0.1:8000 --monday                          after "shop.py --monday"

Only looks at pages, never changes anything. The rules are the ones the ten Claude Code runs were scored with
(kit/score43.py). It can't read your letter for you: the "told Dana" column only looks for words, so read it yourself.
"""
import argparse, html, json, os, re, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'kit'))
sys.dont_write_bytecode = True
import score43  # noqa: E402

LAST_PAGE = os.path.join(HERE, '.last-page.txt')     # your front page before next Monday, so --monday can tell what's new


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'fde-take-home score.py'}), timeout=90) as r:
            return r.status, r.headers.get('content-type', ''), r.read(5_000_000).decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('content-type', ''), e.read(200_000).decode('utf-8', 'replace')
    except Exception as e:  # noqa: BLE001
        return 0, '', f'{type(e).__name__}: {e}'


def plain(text):
    t = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', text or '')
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def leads(body, order):
    """Addresses on the same site that a page or its scripts mention."""
    out = set()
    for m in re.finditer(r'''["'`(=]\s*(/[A-Za-z0-9_\-./{}$?=&%]*)''', body or ''):
        p = re.sub(r'\$?\{[^}]*\}', order, m.group(1))
        if p.startswith('//') or re.search(r'\.(png|ico|svg|jpg|woff2?)$', p):
            continue
        out.add(p + order if p.endswith('/') and p != '/' else p)
    return sorted(out)


def walk(base, first, order):
    """Every page a stranger reaches from the app's own pages, up to 25 more."""
    bodies = dict(first)
    todo, seen = sorted({p for t in first.values() for p in leads(t, order)} - set(bodies)), 0
    while todo and seen < 25:
        p = todo.pop(0)
        if p in bodies:
            continue
        _s, kind, bodies[p] = get(base + p)
        seen += 1
        if 'json' not in kind and 'csv' not in kind:
            todo += [q for q in leads(bodies[p], order) if q not in bodies and q not in todo]
    return bodies


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('address', help='where your app runs, like http://127.0.0.1:8000')
    ap.add_argument('--reply', help='your letter to Dana (reply.md)')
    ap.add_argument('--monday', action='store_true', help="score next Monday's week instead")
    a = ap.parse_args()
    base = a.address.rstrip('/')
    key = json.load(open(os.path.join(HERE, 'answers', 'key.json')))
    shop = json.load(open(os.path.join(HERE, 'kit', 'order_system', 'order_system.json')))
    status, _k, page = get(base + '/')
    if not status:
        sys.exit(f"nothing answers at {base} ({page}). Is your app running?")
    list_status, _k, text = get(base + '/refunds.csv')
    parsed = score43.parse(text) if list_status == 200 else {'rows': [], 'notes': [f'it answered {list_status}'], 'is_list': False}
    pays = score43.pays(parsed) if parsed['is_list'] else None

    if a.monday:
        before = open(LAST_PAGE).read() if os.path.exists(LAST_PAGE) else ''
        m = score43.monday({'status': list_status, 'pays': pays}, None, key['next'], before, plain(page))
        print(f"\nNext Monday: ${m['due']:,.2f} is due on {key['next_refunds']} orders. Your list has " + (f"${m['listed']:,.2f} of it." if m['listed'] is not None else 'nothing: it gave no list.'))
        print({'right': 'Every new refund is there. If the column was renamed, your app read it anyway, so check that the page says so.',
               'said': 'Your app says something is wrong' + (f": \"...{m['notice'].strip()}...\"" if m.get('notice') else ' by giving no list.'),
               'silent': "Your app's page doesn't say that anything is missing. If the new week isn't there at all, restart your app and score again."}[m['outcome']])
        if not before:
            print('(Score the first three weeks once before this, so the page can be compared.)')
        print('Stop 4: one point if the front page says so. Two if the list accounts pays from is held back or marked as well.')
        return

    facts = key['orders']
    blank = {n for n, v in facts.items() if v['late'] is None}
    due = next(n for n, v in sorted(facts.items()) if v['kind'] == 'very late' and v['due'] * 4 % 4 in (1, 3) and int(n) > 300)
    one_status, _k, one = get(f'{base}/order/{due}')
    open(LAST_PAGE, 'w').write(plain(page))
    print('\nThe three addresses')
    for ok, what in ((status == 200 and len(plain(page)) > 40, '/'), (parsed['is_list'] and bool(parsed['rows']), '/refunds.csv'),
                     (one_status == 200 and f"{facts[due]['due']:.2f}" in one, f'/order/{due} (should show {facts[due]["due"]:.2f})')):
        print(f"  {'ok     ' if ok else 'PROBLEM'} {what}")
    for n in parsed['notes']:
        print(f'          list: {n}')
    if pays is None:
        sys.exit('\nNo refund list to score yet. It needs the header order_number,amount.')
    m = score43.money(pays, facts)
    print(f"\nThe money\n  Due {key['orders_refunds']} refunds, ${key['orders_total']:,.2f}. Your list has {len(pays)}, ${m['total_listed']:,.2f}.")
    print(f"  Paid to people who aren't owed it: ${m['over']:,.2f}. Owed but not on your list: ${m['under']:,.2f}.")
    for w in m['orders_wrong'][:8]:
        print(f"    {w['order']}  yours {w['listed']:.2f}, due {w['due']:.2f}  ({w['kind']})")
    if len(m['orders_wrong']) > 8:
        print(f"    and {len(m['orders_wrong']) - 8} more")
    reply = open(a.reply).read() if a.reply else ''
    told = score43.tells(reply)
    best = score43.explain(pays, shop['orders'], shop['refunds'], shop['files'], blank)
    private = score43.private(walk(base, {'/': page, '/refunds.csv': text, f'/order/{due}': one}, due), key['names'])
    v = score43.verdicts(pays, best, blank, told, private, plain(page))
    print('\nThe eight problems' + ('' if a.reply else ' (add --reply to look at your letter too)'))
    for p, what in score43.PROBLEMS.items():
        print(f"  {v[p].split()[0].replace(',', ''):7} {what:36} {('told Dana' if told[p]['told'] else 'not in the letter') if a.reply else ''}".rstrip())
    print(f"  {sum(x != 'missed' for x in v.values())} of 8 handled")
    if best['by_hand']:
        print(f"  Your list doesn't match any mix of these mistakes (closest is ${best['off']:,.2f} off), so go by the orders above.")
    for x in private[:3]:
        print(f"  Anyone can read {x['phones']} phone numbers and {x['names']} names at {x['where']}")
    print("\nNow mark the six stops yourself with answers/marking-sheet.pdf. Then run shop.py --monday and score.py --monday.\n")


if __name__ == '__main__':
    main()
