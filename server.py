import json, os, re, time, threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, urlsplit
from urllib.error import HTTPError

PAGE = Path(__file__).with_name('index.html').read_bytes()
lock = threading.Lock()
next_batch = 0.0
blocked_until = 0.0
pool = ThreadPoolExecutor(max_workers=10)

def check(name):
    url = 'https://auth.roblox.com/v1/usernames/validate?' + urlencode({'request.username':name,'request.context':'UsernameChange','request.birthday':'2000-01-01T00:00:00.000Z'})
    try:
        with urlopen(Request(url, headers={'Accept':'application/json','User-Agent':'PersonalUsernameChecker/1.0'}), timeout=12) as res:
            data = json.load(res)
        code = data.get('code'); message = str(data.get('message') or '')
        if type(code) is int and code == 0: status = 'available'
        elif code == 1 or 'already in use' in message.lower() or 'already taken' in message.lower(): status = 'taken'
        elif type(code) is int and code in (2,3,4,5,6,7,8,9,10): status = 'invalid'
        else: status = 'unknown'
        return {'name':name,'status':status,'message':message}
    except HTTPError as e:
        if e.code == 429:
            try: delay = max(60, int(e.headers.get('Retry-After','60')))
            except ValueError: delay = 60
            return {'name':name,'status':'unknown','message':'Roblox rate limit','retryAfter':delay}
        return {'name':name,'status':'unknown','message':f'Roblox HTTP {e.code}'}
    except Exception:
        return {'name':name,'status':'unknown','message':'Could not reach Roblox'}

class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body, kind='application/json'):
        if not isinstance(body, bytes): body = json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers()
        if self.command != 'HEAD': self.wfile.write(body)
    def do_HEAD(self):
        self.do_GET()
    def do_GET(self):
        if urlsplit(self.path).path == '/': self.respond(200,PAGE,'text/html; charset=utf-8')
        elif self.path == '/health': self.respond(200,{'ok':True})
        else: self.respond(404,{'error':'Not found'})
    def do_POST(self):
        global next_batch, blocked_until
        if self.path != '/api/check': return self.respond(404,{'error':'Not found'})
        try:
            n = int(self.headers.get('Content-Length','0'))
            if not 0 < n <= 2048: raise ValueError()
            names = json.loads(self.rfile.read(n))['names']
            if not isinstance(names,list) or not 1 <= len(names) <= 10 or any(not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9]+(?:_[A-Za-z0-9]+)?',x) or not 3 <= len(x) <= 20 for x in names): raise ValueError()
            if len(set(x.lower() for x in names)) != len(names): raise ValueError()
        except Exception: return self.respond(400,{'error':'Send 1–10 distinct valid usernames'})
        with lock:
            now = time.monotonic()
            if now < max(next_batch, blocked_until):
                return self.respond(429,{'error':'Rate limit / cooldown','retryAfter':max(1,int(max(next_batch,blocked_until)-now)+1)})
            next_batch = now + 1
        results = list(pool.map(check,names))
        delay = max((x.get('retryAfter',0) for x in results),default=0)
        if delay:
            with lock: blocked_until = max(blocked_until,time.monotonic()+delay)
        self.respond(200,{'results':results,'retryAfter':delay})

if __name__ == '__main__':
    port = int(os.environ.get('PORT','8000'))
    host = os.environ.get('HOST','0.0.0.0')
    print(f'Open http://localhost:{port}',flush=True)
    ThreadingHTTPServer((host,port), Handler).serve_forever()
