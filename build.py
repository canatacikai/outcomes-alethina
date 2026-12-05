import re,html,pathlib,sys
R=pathlib.Path(__file__).parent;C=R/'content';D=R/'docs'
D.mkdir(exist_ok=True)
NAV=[('/','Home'),('/public/','Public entities'),('/philanthropy/','Philanthropic institutions'),('/request/','Request'),('/about/','About')]
DISC="Alethina Impact wrote this program and sells related advisory services. Nothing here is legal, financial or procurement advice. Rules differ by country."
def inline(t):
    t=html.escape(t,quote=False)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',t)
def form():
    return '''<form action="#" method="post" onsubmit="return false">
<p><b>Draft: this form is not connected. Nothing is sent or saved.</b></p>
<label for="aud">Which fits you?</label><select id="aud" name="audience"><option value="public">Public entity</option><option value="philanthropy">Philanthropic institution</option><option value="unsure">Not sure</option></select>
<label for="n">Your name</label><input id="n" name="name" autocomplete="name">
<label for="e">Work email</label><input id="e" name="email" type="email" autocomplete="email">
<label for="o">Organization and country</label><input id="o" name="org">
<label for="p">The outcome you want to work on (two or three sentences)</label><textarea id="p" name="outcome" rows="4"></textarea>
<p><input id="c" type="checkbox" style="width:auto"> <label for="c" style="display:inline">I agree that Alethina Impact may use these details to reply. Draft consent text, pending legal review.</label></p>
<button type="button">Send request</button></form>'''
def render(src):
    head,body=src.read_text().split('\n---\n',1)
    meta=dict(l.split(': ',1) for l in head.splitlines())
    out=[];lst=False;choice=False
    for line in body.splitlines():
        if line=='## choice': choice=True;out.append('<div class="cards">');continue
        if line=='## end': choice=False;out.append('</div>');continue
        if line=='## form': out.append(form());continue
        if choice:
            k,t,d,v,u=[x.strip() for x in line.split('|')]
            out.append(f'<a class="card" href="{u}"><h2>{inline(t)}</h2><p>{inline(d)}</p><p>{inline(v)}</p><span class="go">Go to this route</span></a>');continue
        if line.startswith('- '):
            if not lst: out.append('<ul>');lst=True
            out.append(f'<li>{inline(line[2:])}</li>');continue
        if lst: out.append('</ul>');lst=False
        if line.startswith('## '): out.append(f'<h2>{inline(line[3:])}</h2>')
        elif line.startswith('# '): out.append(f'<h1>{inline(line[2:])}</h1>')
        elif line.strip(): out.append(f'<p>{inline(line)}</p>')
    if lst: out.append('</ul>')
    return meta,'\n'.join(out)
def page(meta,body):
    nav=''.join(f'<a href="{u}">{n}</a>' for u,n in NAV)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>{html.escape(meta["title"])}</title><meta name="description" content="{html.escape(meta["description"])}"><link rel="stylesheet" href="/style.css"></head><body><div class="banner">Draft. Not approved for publication.</div><header><strong>Commissioner's Pathway by Alethina Impact</strong><nav aria-label="Main">{nav}</nav></header><main>{body}</main><footer>{DISC}</footer></body></html>'''
for name,path in [('home','index.html'),('public','public/index.html'),('philanthropy','philanthropy/index.html'),('request','request/index.html'),('about','about/index.html'),('privacy','privacy/index.html')]:
    m,b=render(C/f'{name}.txt');p=D/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(page(m,b))
(D/'style.css').write_text((R/'style.css').read_text())
(D/'CNAME').write_text('outcomes.alethina.com\n');(D/'.nojekyll').write_text('');print('built')
