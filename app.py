"""EDVO HTTP service; Python standard library, no secrets or dependencies."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from pathlib import Path
import json,os
from engine import DATA,search,chat,status
ROOT=Path(__file__).parent/'static'
class Handler(BaseHTTPRequestHandler):
    def send(self,code,data,kind='application/json; charset=utf-8'):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        u=urlparse(self.path); q={k:v[0] for k,v in parse_qs(u.query).items()}
        if u.path=='/api/health':return self.send(200,{'ok':True,'records':len(DATA),'assistant':'local retrieval'})
        if u.path=='/api/opportunities':
            p={k:q.pop(k) for k in ['location','interests','skills','goals','district','board','stream','course','specialization','income','institution','institution_type','age','stream','class_year','girl_student','disability','xii_pass_year','xii_percentile','regular_course','xii_gap','other_scholarship','pm_usp_awardee','renewal_marks','attendance_75','previous_marks_55','nationality'] if k in q};p['category']=q.pop('student_category','') if 'student_category' in q else '';q['archive']=q.get('archive')=='true';return self.send(200,search(p,q))
        if u.path.startswith('/api/opportunities/'):
            r=next((r for r in DATA if r['id']==u.path.rsplit('/',1)[-1]),None);return self.send(200,dict(r,application_status=status(r))) if r else self.send(404,{'error':'Record not found'})
        files={'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/app.js':('app.js','text/javascript'),'/edvo-hero.svg':('edvo-hero.svg','image/svg+xml')}
        if u.path in files:
            name,kind=files[u.path];return self.send(200,(ROOT/name).read_bytes(),kind+'; charset=utf-8')
        self.send(404,{'error':'Not found'})
    def do_POST(self):
        if self.path!='/api/chat':return self.send(404,{'error':'Not found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=20000:raise ValueError()
            b=json.loads(self.rfile.read(n));m=b.get('message','');p=b.get('profile',{})
            if not isinstance(m,str) or not isinstance(p,dict) or len(m)>2000:raise ValueError()
            self.send(200,chat(m,p,b.get('selected')))
        except (ValueError,TypeError,AttributeError):self.send(400,{'error':'Invalid request'})
if __name__=='__main__':
    port=int(os.environ.get('PORT','8000'));print(f'EDVO: http://localhost:{port}',flush=True);ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
