from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import json
from checker import check
ROOT=Path(__file__).parent
class App(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/':data=(ROOT/'index.html').read_bytes();kind='text/html'
  elif self.path in ['/fixtures/clean.json','/fixtures/review.json']:data=(ROOT/self.path.lstrip('/')).read_bytes();kind='application/json'
  else:self.send_error(404);return
  self.send_response(200);self.send_header('Content-Type',kind+'; charset=utf-8');self.end_headers();self.wfile.write(data)
 def do_POST(self):
  if self.path!='/check':self.send_error(404);return
  n=int(self.headers.get('Content-Length','0'))
  if n>200000:self.send_error(413);return
  try:result=check(json.loads(self.rfile.read(n)))
  except (ValueError,TypeError):self.send_error(400,'Invalid JSON');return
  data=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data)
if __name__=='__main__':HTTPServer(('127.0.0.1',8765),App).serve_forever()
