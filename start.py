from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import urllib.request as u,urllib.error as errors,webbrowser
from pathlib import Path
class NoRedirect(u.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
class Local(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.headers.get('Host')!='127.0.0.1:8765' or self.headers.get('Origin','http://127.0.0.1:8765')!='http://127.0.0.1:8765':return self.send_error(403)
  if self.path=='/':
   self.send_response(200);self.send_header('Content-Type','text/html;charset=utf-8');self.send_header('X-Frame-Options','DENY');self.end_headers()
   self.wfile.write(Path(__file__).with_name('index.html').read_bytes());return
  endpoint=self.path.split('?')[0]
  if endpoint not in ('/v1/symbols','/v1/candles','/v1/stream'):return self.send_error(404)
  key=self.headers.get('Authorization','')
  if not key.startswith('Bearer '):return self.send_error(401)
  try:
   with u.build_opener(NoRedirect).open(u.Request('https://otcharts.com'+self.path,headers={'Authorization':key}),timeout=25) as r:
    self.send_response(200);self.send_header('Cache-Control','no-store');self.send_header('Content-Type',r.headers.get('Content-Type','application/json'));self.end_headers()
    for line in r:self.wfile.write(line);self.wfile.flush()
  except errors.HTTPError as e:self.send_error(e.code)
  except (BrokenPipeError,ConnectionResetError):pass
  except OSError:self.send_error(502)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',8765),Local)
 print('http://127.0.0.1:8765/');webbrowser.open('http://127.0.0.1:8765/');server.serve_forever()
