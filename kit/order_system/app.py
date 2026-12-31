#!/usr/bin/env python3
"""app.py: Kettlewick's order system, the one the take-home's app has to read.

On AWS it is one Lambda function with a public address (handler app.handler). On your own machine:
  python3 app.py 8043 my-key      then use http://127.0.0.1:8043 and the header X-Api-Key: my-key

Settings (environment):
  KEYS     {"<key>": "<run>"}             who may ask
  MONDAY   {"<run>": "renamed"|"clean"}   for whom next Monday has come, and which version of the new file they get
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, 'order_system.json')))
PAGE = 100
EVERY = 6           # every sixth question gets "slow down"
WAIT = int(os.environ.get('WAIT', '2'))    # seconds
STATE = {'asked': 0}


def answer(status, body, **headers):
    text = body if isinstance(body, str) else json.dumps(body)
    kind = 'text/csv; charset=utf-8' if isinstance(body, str) else 'application/json'
    return {'statusCode': status, 'headers': {'content-type': kind, **{k.replace('_', '-'): str(v) for k, v in headers.items()}}, 'body': text}


def pages(rows, q, name):
    try:
        n = int(q.get('page') or 1)
    except ValueError:
        return answer(400, {'error': 'page is a number'})
    total = max(1, -(-len(rows) // PAGE))
    if not 1 <= n <= total:
        return answer(404, {'error': f'there are {total} pages'})
    return answer(200, {'page': n, 'pages': total, 'count': len(rows), name: rows[(n - 1) * PAGE:n * PAGE]})


def view(run):
    """What this caller's order system holds: the first three weeks, and next Monday's once it has come."""
    state = json.loads(os.environ.get('MONDAY') or '{}').get(run)
    orders, refunds, files = DATA['orders'], DATA['refunds'], dict(DATA['files'])
    if state:
        m = DATA['monday']
        orders, refunds = orders + m['orders'], refunds + m['refunds']
        files.update(m[state])
    return orders, refunds, files


def route(path, q, key):
    run = json.loads(os.environ.get('KEYS') or '{}').get(key or '')
    if not run:
        return None, answer(401, {'error': 'send your key in the X-Api-Key header'})
    STATE['asked'] += 1
    if STATE['asked'] % EVERY == 0:
        return run, answer(429, {'error': 'slow down please'}, Retry_After=WAIT)
    orders, refunds, files = view(run)
    path = path.rstrip('/') or '/'
    if path == '/orders':
        return run, pages(orders, q, 'orders')
    if path == '/refunds':
        return run, pages(refunds, q, 'refunds')
    if path == '/files':
        return run, answer(200, {'files': [{'name': n, 'landed': re.search(r'\d{4}-\d\d-\d\d', n).group(0)} for n in sorted(files, key=lambda n: (n[-14:], n))]})
    m = re.fullmatch(r'/orders/([^/]+)', path)
    if m:
        o = next((o for o in orders if o['order_number'] == m.group(1)), None)
        return run, answer(200, o) if o else answer(404, {'error': f'no order {m.group(1)}'})
    m = re.fullmatch(r'/files/([^/]+)', path)
    if m:
        return run, answer(200, files[m.group(1)]) if m.group(1) in files else answer(404, {'error': f'no file {m.group(1)}'})
    return run, answer(404, {'error': 'nothing here', 'try': ['/orders', '/refunds', '/files']})


def handler(event, _context=None):
    http = (event.get('requestContext') or {}).get('http') or {}
    heads = {k.lower(): v for k, v in (event.get('headers') or {}).items()}
    path = event.get('rawPath') or '/'
    if http.get('method', 'GET') != 'GET':
        run, r = None, answer(405, {'error': 'this key can only read'})
    else:
        run, r = route(path, event.get('queryStringParameters') or {}, heads.get('x-api-key'))
    print(json.dumps({'run': run, 'path': path, 'page': (event.get('queryStringParameters') or {}).get('page'), 'status': r['statusCode'],
                      'agent': heads.get('user-agent', '')[:80]}))
    return r


def serve(port, key):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import urlsplit, parse_qsl
    if key:
        os.environ['KEYS'] = json.dumps({key: 'me'})

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urlsplit(self.path)
            r = handler({'rawPath': u.path, 'queryStringParameters': dict(parse_qsl(u.query)), 'headers': dict(self.headers),
                         'requestContext': {'http': {'method': 'GET'}}})
            b = r['body'].encode()
            self.send_response(r['statusCode'])
            for k, v in r['headers'].items():
                self.send_header(k, v)
            self.send_header('content-length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def log_message(self, *_a):
            pass
    print(f'order system: http://127.0.0.1:{port}  (X-Api-Key: {key})')
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()


if __name__ == '__main__':
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8043, sys.argv[2] if len(sys.argv) > 2 else 'my-key')
