from flask import Flask, request, render_template, jsonify, abort, send_file, Response
import sqlite3, secrets, os, json, time, re, hmac
from pathlib import Path
from contextlib import contextmanager
BASE=Path(__file__).resolve().parent
DATA=BASE/'private'; DATA.mkdir(exist_ok=True)
app=Flask(__name__); app.config['MAX_CONTENT_LENGTH']=150*1024*1024
password=os.environ.get('RECRUITER_PASSWORD') or secrets.token_urlsafe(18)
@contextmanager
def db():
    c=sqlite3.connect(DATA/'sessions.db'); c.row_factory=sqlite3.Row
    try:
        with c: yield c
    finally: c.close()
with db() as c: c.execute('CREATE TABLE IF NOT EXISTS interviews (id TEXT PRIMARY KEY, expires REAL, name TEXT, email TEXT, started REAL, finished REAL, recording TEXT, events TEXT, consent TEXT, questions TEXT)')
def admin():
    a=request.authorization
    if not a or a.username!='recruiter' or not hmac.compare_digest(a.password or '',password):
        abort(Response('Recruiter authentication required',401,{'WWW-Authenticate':'Basic realm="Matchpoint"'}))
def row(c,token):
    r=c.execute('SELECT * FROM interviews WHERE id=?',(token,)).fetchone()
    if not r: abort(404)
    return r
@app.get('/')
def home():
    admin()
    with db() as c: rows=c.execute('SELECT * FROM interviews ORDER BY expires DESC').fetchall()
    return render_template('dashboard.html',rows=rows)
@app.post('/invite')
def invite():
    admin(); token=secrets.token_urlsafe(24)
    with db() as c: c.execute('INSERT INTO interviews(id,expires) VALUES (?,?)',(token,time.time()+7*86400))
    return jsonify(url=request.host_url.rstrip('/')+'/interview/'+token)
@app.get('/interview/<token>')
def interview(token):
    with db() as c: r=row(c,token)
    if r['finished'] or r['started'] or r['expires']<time.time(): return 'This invitation is no longer available. Contact your recruiter.',410
    questions=json.loads((BASE/'questions.json').read_text())
    return render_template('interview.html',token=token,questions=questions)
@app.post('/interview/<token>/start')
def start(token):
    d=request.get_json(); name=str(d.get('name','')).strip(); email=str(d.get('email','')).strip()
    if not name or len(name)>150 or len(email)>254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or d.get('consent') is not True: abort(400)
    with db() as c:
        r=row(c,token)
        if r['started'] or r['expires']<time.time(): abort(409)
        q=(BASE/'questions.json').read_text(); now=time.time()
        result=c.execute('UPDATE interviews SET name=?,email=?,started=?,consent=?,questions=? WHERE id=? AND started IS NULL',(name,email,now,'Explicit recording consent',q,token))
        if result.rowcount!=1: abort(409)
    return jsonify(deadline=now+600,questions=json.loads(q))
@app.post('/interview/<token>/finish')
def finish(token):
    f=request.files.get('recording'); events=request.form.get('events','[]')
    if not f or len(events)>30000: abort(400)
    try: json.loads(events)
    except ValueError: abort(400)
    ext={'video/webm':'.webm','video/mp4':'.mp4'}.get(f.mimetype)
    if not ext: abort(400)
    with db() as c:
        r=row(c,token)
        if r['finished']: return jsonify(ok=True)
        if not r['started']: abort(409)
        path=DATA/(token+ext); f.save(path)
        if not path.stat().st_size: path.unlink(); abort(400)
        c.execute('UPDATE interviews SET finished=?,recording=?,events=? WHERE id=?',(time.time(),path.name,events,token))
    return jsonify(ok=True)
@app.get('/recording/<token>')
def recording(token):
    admin()
    with db() as c: r=row(c,token)
    if not r['recording']: abort(404)
    return send_file(DATA/r['recording'],conditional=True)
@app.post('/delete/<token>')
def delete(token):
    admin()
    with db() as c:
        r=row(c,token)
        if r['recording']: (DATA/r['recording']).unlink(missing_ok=True)
        c.execute('DELETE FROM interviews WHERE id=?',(token,))
    return jsonify(ok=True)
if __name__=='__main__':
    print('Recruiter username: recruiter\nRecruiter password: '+password,flush=True)
    app.run(host='127.0.0.1',port=8502,debug=False)
