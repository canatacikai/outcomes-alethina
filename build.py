import re,html,pathlib,hashlib
R=pathlib.Path(__file__).parent;C=R/'content';D=R/'docs'
D.mkdir(exist_ok=True)
NAV=[('https://learn.outcomesbasedfinance.org/','Free online course'),('/public/','Public entities'),('/philanthropy/','Grant makers'),('/workshops/','Workshops'),('/request/','Request')]
CSSV=hashlib.md5((R/'style.css').read_bytes()).hexdigest()[:8]  # new address with every style change, so browsers never mix old and new
DISC="Alethina Impact wrote this program and sells related advisory services. Nothing here is legal, financial or procurement advice. Rules differ by country."
def T(x,y,t,w='400',s=15,a='middle',f='#133144'):
    return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" font-weight="{w}" fill="{f}">{t}</text>'
def box(x,y,w,h,fill,stroke,lines,tc='#133144'):
    out=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    n=len(lines);
    for i,l in enumerate(lines): out+=T(x+w/2,y+h/2+5+(i-(n-1)/2)*18,l,'700' if i==0 else '400',15,'middle',tc)
    return out
def arrow(x1,y1,x2,y2,c='#DCFF96'):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="3" fill="none" marker-end="url(#ah)"/>'
DEFS='<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#DCFF96"/></marker></defs>'
def svg(label,body,h):
    return f'<svg class="diagram" viewBox="0 0 520 {h}" role="img" aria-label="{label}">{DEFS}{body}</svg>'
DIAGRAMS={
'shift':svg('Today money flows to inputs and activities. With outcomes-based contracts, payment follows the outcome.',
 T(10,26,'TODAY','700',13,'start','#D8E6EB')+box(10,40,140,64,'#1d4560','#D8E6EB',['Inputs','staff, supplies'],'#fff')+arrow(150,72,190,72)+box(190,40,140,64,'#1d4560','#D8E6EB',['Activities','hours, projects'],'#fff')+arrow(330,72,370,72,'#7f97a6')+box(370,40,140,64,'#133144','#7f97a6',['Outcomes','not rewarded'],'#b8c9d3')
 +T(10,162,'PAYING FOR OUTCOMES','700',13,'start','#D8E6EB')+box(10,176,200,76,'#DCFF96','#DCFF96',['Outcomes','defined and verified'])+arrow(210,214,270,214)+box(270,176,240,76,'#1d4560','#D8E6EB',['Payment follows','providers choose the method'],'#fff'),270),
'recycle':svg('Capital finances a delivery organization. Outcomes are achieved. An outcome funder pays. Capital returns and is used again.',
 box(10,20,200,70,'#1d4560','#D8E6EB',['Your capital','finances delivery'],'#fff')+arrow(210,55,300,55)+box(300,20,210,70,'#1d4560','#D8E6EB',['Delivery partners','work toward outcomes'],'#fff')
 +arrow(405,90,405,150)+box(300,150,210,70,'#DCFF96','#DCFF96',['Outcomes achieved','and verified'])+arrow(300,185,210,185)
 +box(10,150,200,70,'#1d4560','#D8E6EB',['Outcome funder','pays for outcomes'],'#fff')+arrow(110,150,110,95)
 +T(260,262,'Repaid capital can be used again','400',14,'middle','#D8E6EB'),280)}
def inline(t):
    t=html.escape(t,quote=False)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)\{button\}',r'<a class="btn" href="\2">\1</a>',t)
    t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)\{button2\}',r'<a class="btn ghost" href="\2">\1</a>',t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',t)
def blocks(lines):
    out=[];i=0
    while i<len(lines):
        l=lines[i]
        if l.startswith('- '):
            items=[]
            while i<len(lines) and lines[i].startswith('- '): items.append(lines[i][2:]);i+=1
            if all(x.startswith('**') for x in items):
                cards=''.join('<div class="card2">'+re.sub(r'^\*\*(.+?)\.?\*\*\s*',r'<h3>\1</h3><p>',inline(x).replace('<b>','**').replace('</b>','**'))+'</p></div>' for x in items)
                out.append(f'<div class="grid">{cards}</div>')
            else: out.append('<ul>'+''.join(f'<li>{inline(x)}</li>' for x in items)+'</ul>')
            continue
        if re.match(r'\d\. ',l):
            items=[]
            while i<len(lines) and re.match(r'\d\. ',lines[i]): items.append(lines[i][3:]);i+=1
            out.append('<ol class="steps">'+''.join('<li>'+re.sub(r'^<b>(.+?)\.?</b>\s*',r'<h3>\1</h3><p>',inline(x))+'</p></li>' for x in items)+'</ol>');continue
        if l.startswith('> '): out.append(f'<blockquote>{inline(l[2:])}</blockquote>')
        elif l.startswith('route: '):
            rs=[]
            while i<len(lines) and lines[i].startswith('route: '): rs.append([x.strip() for x in lines[i][7:].split('|')]);i+=1
            out.append('<div class="routes">'+''.join(f'<div class="route"><div class="rh"><span class="rtag">{inline(g)}</span><h3>{inline(t)}</h3></div><div class="rb"><p>{inline(d)}</p><div class="rsec"><span class="rl">Best fit</span><p>{inline(b)}</p></div><div class="rsec"><span class="rl">Example</span><p>{inline(e)}</p></div></div></div>' for t,g,d,b,e in rs)+'</div>');continue
        elif l.strip()=='::steps': out.append(STEPS)
        elif l.strip()=='::form': out.append(FORM)
        elif l.strip()=='::experience': out.append(experience_html())
        elif l.startswith('::diagram '): out.append(DIAGRAMS[l.split()[1]])
        elif l.strip():
            if l.startswith('[') and ('{button}' in l or '{button2}' in l): out.append(f'<p class="cta">{inline(l)}</p>')
            else: out.append(f'<p>{inline(l)}</p>')
        i+=1
    return '\n'.join(out)
def choice(lines):
    cards=''
    for line in lines:
        k,t,d,v,u=[x.strip() for x in line.split('|')]
        cards+=f'<a class="choice {k}" href="{u}"><span class="tag">{"Public sector" if k=="public" else "Grant makers"}</span><h2>{inline(t)}</h2><p>{inline(d)}</p><p class="v">{inline(v)}</p><span class="go">Enter this route <span aria-hidden="true">&rarr;</span></span></a>'
    return f'<div class="choices">{cards}</div>'
EXPERIENCE=[
('World Bank','world-bank','Supported the World Bank in a feasibility study on impact-linked finance (ILF) in Egypt, working alongside its project team.'),
('National Treasury of South Africa','national-treasury','Supported its Cities Support Programme since 2022, helping metropolitan municipalities use impact investing and innovative finance.'),
('City of eThekwini','ethekwini',"Initiated and supported the design and structuring of South Africa's first municipal outcomes-based contract, from outcomes framework to rate card."),
('Istanbul Development Agency','istka',"Advised the outcome payer on \u0130stanbul Kodluyor, the country's first outcomes-based contract, launched in August 2023, including negotiations with its investor."),
("T\u00fcrkiye Ministry of Industry and Technology",'moit',"Supported integrating innovative finance and impact investment models into the country's social entrepreneurship ecosystem."),
('WWF T\u00fcrkiye','wwf-turkiye','Worked on structuring outcomes-based funding for nature-based solutions, including the conservation and restoration of seagrass meadows.'),
]
def experience_html():
    """one project large, the others as a plain list"""
    big=next(x for x in EXPERIENCE if x[1]=='istka');rest=[x for x in EXPERIENCE if x is not big]
    im=lambda n,s:f'<span class="lg"><img src="/logos/{s}.png" alt="" loading="lazy"></span>'
    rows=''.join(f'<li>{im(n,s)}<div><h3>{html.escape(n)}</h3><p>{html.escape(t)}</p></div></li>' for n,s,t in rest)
    return (f'<div class="prac"><div class="big">{im(big[0],big[1])}<p class="q">\u0130stanbul Kodluyor, T\u00fcrkiye\u2019s first outcomes-based contract</p><h3>Istanbul Development Agency</h3><p>Advised the outcome payer, including negotiations with its investor. The contract was launched in August 2023.</p></div><ul class="cl">{rows}</ul></div><p class="xmore"><a href="https://www.alethina.com/approach-work">Select references and our approach</a></p>')
_S='fill="none" stroke="#133144" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
ART=[f'''<svg viewBox="0 0 160 160" aria-hidden="true"><circle cx="80" cy="80" r="77" fill="#fff" stroke="#133144" stroke-width="3"/><path d="M14 112c30-22 48 6 74-8s38-12 58 2" {_S}/><circle cx="74" cy="82" r="34" fill="#D8E6EB" stroke="#133144" stroke-width="3"/><circle cx="74" cy="82" r="21" fill="#fff" stroke="#133144" stroke-width="3"/><circle cx="74" cy="82" r="8" fill="#DCFF96" stroke="#133144" stroke-width="3"/><path d="M74 82V28" {_S}/><path d="M74 28l32 11-32 12z" fill="#DCFF96" stroke="#133144" stroke-width="3" stroke-linejoin="round"/></svg>''',
f'''<svg viewBox="0 0 160 160" aria-hidden="true"><circle cx="80" cy="80" r="77" fill="#fff" stroke="#133144" stroke-width="3"/><path d="M80 24v112M58 136h44" {_S}/><g stroke="#133144" stroke-width="3" stroke-linejoin="round"><path d="M50 32h58l14 12-14 12H50z" fill="#DBE3D9"/><path d="M110 62H48L34 74l14 12h62z" fill="#D8E6EB"/><path d="M54 92h54l14 12-14 12H54z" fill="#DCFF96"/></g><path d="M62 44h34M60 74h38M66 104h32" {_S}/></svg>''',
f'''<svg viewBox="0 0 160 160" aria-hidden="true"><circle cx="80" cy="80" r="77" fill="#fff" stroke="#133144" stroke-width="3"/><path d="M46 30h46l16 16v78H46z" fill="#D8E6EB" stroke="#133144" stroke-width="3" stroke-linejoin="round"/><path d="M92 30v16h16M58 58h36M58 72h36M58 86h20" {_S}/><circle cx="106" cy="106" r="21" fill="#DCFF96" stroke="#133144" stroke-width="3"/><path d="M96 107l7 7 13-15" {_S}/></svg>''']
STEP=[('Define the outcome','What should change, for whom, and how you will know.','The outcome you answer for.','The outcome you want to finance or fund.'),
('Compare the options','The usual contract or a plain grant is often the right answer.','Buy conventionally, manage for outcomes, or link payment to outcomes.','Give service providers recoverable finance, repaid when outcomes are delivered, so you can use it again. Or pay for outcomes directly.'),
('Structure the financing','The contract, the measurement and the payment, only after the problem is clear.','Engage investors and funders to finance delivery.','Agree when your capital is repaid, or what you pay for each outcome.')]
STEPS='<ol class="path">'+''.join(f'<li><div class="art">{ART[n]}</div><div class="tx"><h3>{n+1}. {t}</h3><p>{d}</p></div><dl><div class="pu"><dt>Public entities</dt><dd>{a}</dd></div><div class="gm"><dt>Grant makers</dt><dd>{g}</dd></div></dl></li>' for n,(t,d,a,g) in enumerate(STEP))+'</ol>'
# the form posts to the /contact address of the course site (repository pathway-program), which emails it to Alethina and stores nothing
FORM='''<form class="req" method="post" action="https://learn.outcomesbasedfinance.org/contact">
<div class="two"><p><label for="e">Your email address</label><input type="email" id="e" name="email" required maxlength="120" autocomplete="email"></p>
<p><label for="o">Organization</label><input type="text" id="o" name="org" required maxlength="140" autocomplete="organization"></p>
<p><label for="c">Country</label><input type="text" id="c" name="country" required maxlength="60" autocomplete="country-name"></p>
<p><label for="w">You work for</label><select id="w" name="who" required><option value="">Choose one</option><option>A public entity</option><option>A foundation, development agency or NGO that makes grants</option><option>Another organization</option></select></p></div>
<fieldset><legend>What would you like</legend><label><input type="radio" name="want" value="A conversation" checked> A conversation</label><label><input type="radio" name="want" value="A workshop"> A workshop</label></fieldset>
<p><label for="t">The outcome you want to work on</label><span class="hint" id="h">Two or three sentences are enough. For example: fewer young people out of work in our city.</span><textarea id="t" name="outcome" rows="5" required maxlength="1500" aria-describedby="h"></textarea></p>
<p class="hp" aria-hidden="true"><label for="x">Leave this empty</label><input type="text" id="x" name="website" tabindex="-1" autocomplete="off"></p>
<button class="btn">Send my request</button>
<p class="hint">We use these details only to answer you. <a href="https://learn.outcomesbasedfinance.org/privacy">Privacy notice</a> (<a href="https://learn.outcomesbasedfinance.org/kvkk" lang="tr" hreflang="tr">Türkçe</a>)</p>
<p class="hint">You can also write to <a href="mailto:impact@alethina.com">impact@alethina.com</a>.</p></form>
<script>(function(){var a=new URLSearchParams(location.search).get('audience'),w=document.getElementById('w');if(a==='public')w.selectedIndex=1;if(a==='philanthropy')w.selectedIndex=2;if(a==='workshop')document.querySelector('[name=want][value="A workshop"]').checked=true})()</script>'''
def render(src):
    head,body=src.read_text().split('\n---\n',1)
    meta=dict(l.split(': ',1) for l in head.splitlines())
    lines=body.splitlines()
    hero=[];secs=[];cur=None;i=0;ch=None
    while i<len(lines):
        l=lines[i]
        if l=='## choice':
            j=lines.index('## end',i);ch=choice(lines[i+1:j]);i=j+1;continue
        if l.startswith('## '): cur=[l[3:],[]];secs.append(cur)
        elif cur is None: hero.append(l)
        else: cur[1].append(l)
        i+=1
    h1=[x for x in hero if x.startswith('# ')][0][2:]
    rest=[x for x in hero if not x.startswith('# ')]
    diag=[x for x in rest if x.startswith('::diagram')]
    txt=[x for x in rest if not x.startswith('::diagram')]
    side=DIAGRAMS[diag[0].split()[1]] if diag else ''
    out=f'<section class="hero"><div class="wrap hero-in{" two" if side else ""}"><div><h1>{html.escape(h1)}</h1>{blocks(txt)}</div>{side}</div>'
    if ch: out+=f'<div class="wrap">{ch}</div>'
    out+='</section>'
    for n,(t,ls) in enumerate(secs):
        m=re.search(r' \{(white|blue|green)\}$',t);k={'white':0,'blue':1,'green':2}[m[1]] if m else n%3
        if m: t=t[:m.start()]
        out+=f'<section class="band b{k}"><div class="wrap"><h2>{inline(t)}</h2>{blocks(ls)}</div></section>'
    return meta,out
BASE='https://outcomesbasedfinance.org'
INDEXABLE=True  # authorized by Can 2026-12-21
KEYS={'/':'outcomes-based finance, outcomes contracts, payment by results, impact-linked finance, innovative finance, outcomes funds, outcomes partnerships, grant makers, Alethina Impact',
'/public/':'outcomes-based contracts, payment by results, outcomes-based finance, paying for outcomes, public procurement, social impact incentives, impact-linked finance, municipalities',
'/philanthropy/':'outcome funder, recycle capital, recoverable grants, outcomes-based contracts, foundations, development agencies, NGOs, social investment',
'/workshops/':'outcomes-based finance workshop, outcomes contracts workshop, tailored workshop, project accelerator, co-creation, market-ready projects, outcomes funds, Alethina Impact',
'/request/':'Alethina Impact, outcomes-based finance workshop, impact advisory, contact'}
def head_meta(meta,url):
    import json
    t=html.escape(meta['title']);d=html.escape(meta['description']);u=BASE+url
    robots='index,follow,max-image-preview:large' if INDEXABLE else 'noindex'
    org={'@type':'Organization','@id':'https://www.alethina.com/#org','name':'Alethina Impact','url':'https://www.alethina.com','sameAs':['https://www.linkedin.com/company/alethina/','https://x.com/AlethinaImpact','https://www.instagram.com/alethinaimpact'],'location':[{'@type':'Place','address':{'@type':'PostalAddress','addressLocality':'Istanbul','addressCountry':'TR'}},{'@type':'Place','address':{'@type':'PostalAddress','addressLocality':'Lisbon','addressCountry':'PT'}}]}
    graph=[org,{'@type':'WebSite','@id':BASE+'/#site','url':BASE+'/','name':"Pathway to Outcomes-Based Finance",'publisher':{'@id':org['@id']},'inLanguage':'en'},{'@type':'WebPage','@id':u+'#page','url':u,'name':meta['title'],'description':meta['description'],'isPartOf':{'@id':BASE+'/#site'},'publisher':{'@id':org['@id']},'inLanguage':'en'}]
    ld=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False)
    return (f'<meta name="robots" content="{robots}"><title>{t}</title><meta name="description" content="{d}"><meta name="keywords" content="{html.escape(KEYS.get(url,KEYS["/"]))}"><meta name="author" content="Alethina Impact"><meta name="theme-color" content="#133144"><link rel="canonical" href="{u}">'
     f'<meta property="og:type" content="website"><meta property="og:site_name" content="Pathway to Outcomes-Based Finance by Alethina Impact"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{u}"><meta property="og:locale" content="en_US">'
     f'<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><script type="application/ld+json">{ld}</script>')
def page(meta,body,url='/',hero_home=False):
    nav=''.join(f'<a href="{u}">{n}</a>' for u,n in NAV)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{head_meta(meta,url)}<link rel="stylesheet" href="/style.css?v={CSSV}"></head><body><a class="skip" href="#main">Skip to content</a><header><div class="wrap bar"><a class="flogo hlogo" href="https://www.alethina.com" aria-label="Alethina Impact home"><img src="https://static.wixstatic.com/media/6d7cfe_345139324628440ea226a3ec7a1c8e89~mv2.png/v1/fit/w_420,h_56,q_90/alethina-impact.png" alt="Alethina Impact" width="210" height="28"></a><nav aria-label="Alethina site"><a href="https://www.alethina.com">Home</a><a href="https://www.alethina.com/about-us">About Us</a><a href="https://www.alethina.com/approach-work">Our Approach &amp; Work</a><a href="https://www.alethina.com/insights">Insights</a><a href="https://www.alethina.com/contact-us">Contact</a></nav></div><div class="sub"><div class="wrap"><a class="brand" href="/">Pathway to Outcomes-Based Finance</a><nav aria-label="Program">{nav}</nav></div></div></header><main id="main">{body}</main><footer><div class="wrap fgrid"><div class="fleft"><a class="flogo" href="https://www.alethina.com" aria-label="Alethina Impact"><img src="https://static.wixstatic.com/media/6d7cfe_625f206f53a04529b19f3e1b690d3fb8~mv2.png/v1/fit/w_200,h_42,q_90/alethina.png" alt="Alethina" width="140" height="29"></a><p class="loc">Istanbul, T&uuml;rkiye<br>Lisbon, Portugal</p><p class="social"><a href="https://www.linkedin.com/company/alethina/" aria-label="Alethina on LinkedIn"><svg viewBox="0 0 24 24" width="28" height="28" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4v11.5H3zM9.75 9.75h3.8v1.6h.06c.53-1 1.82-2.05 3.75-2.05 4 0 4.74 2.63 4.74 6.05v5.9h-4v-5.23c0-1.25-.02-2.85-1.74-2.85-1.74 0-2 1.36-2 2.76v5.32h-4z"/></svg></a><a href="https://x.com/AlethinaImpact" aria-label="Alethina on X"><svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="M17.75 3h3.1l-6.77 7.74L22 21h-6.24l-4.89-6.39L5.28 21h-3.1l7.24-8.28L1.75 3h6.4l4.42 5.84zm-1.09 16.15h1.72L7.17 4.76H5.33z"/></svg></a><a href="https://www.instagram.com/alethinaimpact" aria-label="Alethina on Instagram"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg></a></p></div><nav aria-label="Alethina site"><a href="https://www.alethina.com">Home</a><a href="https://www.alethina.com/about-us">About Us</a><a href="https://www.alethina.com/approach-work">Our Approach &amp; Work</a><a href="https://www.alethina.com/insights">Insights</a><a href="https://www.alethina.com/contact-us">Contact</a><a href="https://www.alethina.com/legal-pages/privacy-policy">Privacy Policy</a></nav></div></footer></body></html>'''
import shutil
for name,path in [('home','index.html'),('public','public/index.html'),('philanthropy','philanthropy/index.html'),('workshops','workshops/index.html'),('request','request/index.html')]:
    m,b=render(C/f'{name}.txt');p=D/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(page(m,b,'/'+path.replace('index.html','')))
urls=['/','/public/','/philanthropy/','/workshops/','/request/']
(D/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{u}</loc></url>' for u in urls)+'</urlset>')
(D/'robots.txt').write_text(('User-agent: *\nAllow: /\n' if INDEXABLE else 'User-agent: *\nDisallow: /\n')+f'Sitemap: {BASE}/sitemap.xml\n')
(D/'style.css').write_text((R/'style.css').read_text())
(D/'CNAME').write_text('outcomesbasedfinance.org\n');(D/'.nojekyll').write_text('')
print('built')
