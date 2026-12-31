#!/usr/bin/env python3
"""shop.py: runs Kettlewick's old order system on your own machine. No AWS, nothing to install.

  python3 shop.py                      the first three weeks (do the test with this one)
  python3 shop.py --monday             next Monday has come, and one courier has renamed a column
  python3 shop.py --monday --old-name  the same new week, with the column's old name

It answers at http://127.0.0.1:8043 with the key "practice". Stop it with Ctrl+C.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = 'practice'

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', type=int, default=8043)
    ap.add_argument('--monday', action='store_true', help="add next Monday's two files, orders and refunds")
    ap.add_argument('--old-name', action='store_true', help='with --monday: keep the old column name')
    ap.add_argument('--log', action='store_true', help='print every request your app makes')
    a = ap.parse_args()
    if a.old_name and not a.monday:
        ap.error('--old-name goes with --monday')
    if a.monday:
        os.environ['MONDAY'] = json.dumps({'me': 'clean' if a.old_name else 'renamed'})
    sys.path.insert(0, os.path.join(HERE, 'kit', 'order_system'))
    import app
    if not a.log:
        app.print = lambda *x, **k: print(*x, **k) if not str(x[:1]).startswith("('{") else None
    print("next Monday's files are in" + (', with the old column name' if a.old_name else '') if a.monday else 'the first three weeks, 2 to 22 November 2026', flush=True)
    try:
        app.serve(a.port, KEY)
    except KeyboardInterrupt:
        print()
    except OSError as e:
        sys.exit(f"can't use port {a.port} ({e.strerror}). Is shop.py already running? Stop it first, or pick another with --port.")
