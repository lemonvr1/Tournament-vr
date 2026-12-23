from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json,time,threading,os
rooms={}; lock=threading.Lock()
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/sync': self.send_error(404); return
  try:
   d=json.loads(self.rfile.read(min(int(self.headers['Content-Length']),16000))); now=time.time(); room=str(d['room'])[:32]; uid=str(d['id'])[:64]
   with lock:
    r=rooms.setdefault(room,{'players':{},'start':0,'ai':False}); p=r['players'];
    for k in list(p):
     if now-p[k]['seen']>10: del p[k]
    if uid not in p and len(p)>=30: raise ValueError('Room full')
    p[uid]={'pose':d['pose'],'seen':now}; host=next(iter(p))==uid
    if host and d.get('start'): r['start']=now+2; r['ai']=bool(d.get('ai'))
    result={'players':{k:v['pose'] for k,v in p.items() if k!=uid},'start':r['start'],'now':now,'ai':r['ai'],'host':host}
   body=json.dumps(result).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body)
  except Exception as e: self.send_error(400,str(e))
ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT',8080))),Handler).serve_forever()
