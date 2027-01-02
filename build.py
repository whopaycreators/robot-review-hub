#!/usr/bin/env python3
"""Builds the site from content/ and static/ into docs/. Run: python3 build.py"""
import html, json, os, re, shutil, sys, datetime as dt
import markdown
SITE='https://robotreviewhub.com'; NAME='Robot Review Hub'; XURL='https://x.com/RobotReviewHub'
XLINK=f'<a href="{XURL}" target="_blank" rel="noopener">Follow @RobotReviewHub on X</a>'
FOLLOW=f'<p class="follow-x"><a class="follow-x-btn" href="{XURL}" target="_blank" rel="noopener">Follow us on X</a></p>'
ORG={"@context":"https://schema.org","@type":"NewsMediaOrganization","name":NAME,"url":SITE,"logo":{"@type":"ImageObject","url":SITE+"/logo.svg"},"sameAs":[XURL]}
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'docs')
CATS=[('humanoids','Humanoids','Walking and wheeled robots with a human-style body.'),('home-robots','Home Robots','Vacuums, mowers, helpers and companions.'),('industrial','Industrial & Warehouse','Robots at work in factories, warehouses and buildings.'),('autonomous-vehicles','Autonomous Vehicles','Robotaxis and self-driving fleets.'),('drones','Drones','Delivery drones, rules and new aircraft.'),('ai-research','AI & Research','The models and studies behind smarter robots.'),('business','Business & Funding','Money, market size and company news.'),('reviews','Reviews & Guides','Buying help based on published tests and prices.')]
CN={c[0]:c[1] for c in CATS}
SEC={'news':'article','analysis':'analysis','guides':'guides','robots':'robots'}
e=lambda s:html.escape(str(s),quote=True)
def day(s): d=dt.date.fromisoformat(s); return f'{d:%B} {d.day}, {d.year}'
def load(sec):
    out=[]
    for f in sorted(os.listdir(os.path.join(ROOT,'content',sec))):
        if not f.endswith('.md'): continue
        raw=open(os.path.join(ROOT,'content',sec,f),encoding='utf-8').read(); _,h,body=raw.split('---\n',2)
        x={'slug':f[:-3],'sec':sec,'body':body.strip(),'sources':[],'specs':[]}; key=None
        for line in h.splitlines():
            if line.startswith('- ') and key in('sources','specs'):
                a,b=line[2:].split(' | ',1); x[key].append((a.strip(),b.strip()))
            elif ':' in line:
                key,v=line.split(':',1); v=v.strip()
                if v: x[key]=v
        for k in ('title','dek','date'): assert x.get(k),f'{sec}/{f}: missing {k}'
        assert x['sources'] and all(u.startswith('https://') for _,u in x['sources']),f'{sec}/{f}: every page needs https sources'
        if x.get('video'):
            assert re.fullmatch(r'[A-Za-z0-9_-]{11}',x['video']),f'{sec}/{f}: bad video id'
            assert x.get('video_title') and (x.get('video_by') or x.get('video_credit')),f'{sec}/{f}: video needs title and credit'
            credit=x.get('video_credit') or x.get('video_by','')
            assert not re.search(r'[\u2012\u2013\u2014\u2015]| - ',credit),f'{sec}/{f}: video credit has a dash'
        if x.get('image'):
            assert re.fullmatch(r'[a-z0-9-]+\.jpg',x['image']) and os.path.exists(os.path.join(ROOT,'static','img',x['image'])),f'{sec}/{f}: image file missing in static/img'
            assert x.get('image_alt') and x.get('image_by'),f'{sec}/{f}: image needs image_alt and image_by'
        if sec!='robots': assert x.get('category') in CN and x.get('why'),f'{sec}/{f}: category or why'
        day(x['date']); x['url']=f"/{SEC[sec]}/{x['slug']}"; x['cat']=CN.get(x.get('category'),'Robots'); x['added']=x.get('added',x['date']); out.append(x)
    return sorted(out,key=lambda x:(x['date'],x['added'],x['slug']),reverse=True)
def bars(title,rows,note,fmt):
    top=max(v for _,v in rows)
    return f'<figure><figcaption>{e(title)}</figcaption>'+''.join(f'<div class="bar"><span>{e(n)}</span><i style="width:{v/top*100:.1f}%"></i><b>{fmt(v)}</b></div>' for n,v in rows)+f'<p class="muted">{e(note)}</p></figure>'
CHART={'shipments':bars('Share of humanoid robots shipped, July to September 2026',[('AGIBOT',28.8),('Unitree',26.1),('UBTECH',19.8),('Booster',5.3),('Galbot',5.0)],'Source: Counterpoint Research estimate, December 3, 2026.',lambda v:f'{v}%'),
 'cost':bars('Cost per useful hour, same $400,000 robot',[('Early pilot',153.85),('Steady production',25.90),('Best case',14.37)],'Our illustration using planning costs from an Agility Robotics filing. Not measured results.',lambda v:f'${v:.2f}')}
A='<svg viewBox="0 0 52 72" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
ICON={'human':A+'<rect x="17" y="3" width="18" height="14" rx="6"/><path d="M22 10h8M26 17v4"/><rect x="14" y="21" width="24" height="22" rx="6"/><path d="M14 25 7 36l3 9M38 25l7 11-3 9M20 43v14l-2 11h6M32 43v14l2 11h-6"/></svg>',
 'wheel':A+'<rect x="17" y="3" width="18" height="14" rx="6"/><path d="M22 10h8M26 17v4"/><rect x="14" y="21" width="24" height="20" rx="6"/><path d="M14 25 7 35l3 8M38 25l7 10-3 8M26 41v12"/><path d="M12 53h28v6H12z"/><circle cx="17" cy="65" r="4"/><circle cx="35" cy="65" r="4"/></svg>',
 'dog':A+'<rect x="9" y="28" width="28" height="13" rx="5"/><path d="M37 32l4-8h7v9l-6 3M13 41l-4 11 4 12M20 41l-3 11 4 12M29 41l-3 11 4 12M36 40l-3 12 4 12"/></svg>'}
icon=lambda x:ICON['dog' if 'dog' in x['kind'].lower() else 'wheel' if 'wheel' in x['kind'].lower() else 'human']
def md(x):
    h=markdown.markdown(x['body'],extensions=['tables','sane_lists'])
    h=re.sub(r'<table>(.*?)</table>',lambda m:f'<div class="table{" wide" if m.group(1).split("</tr>")[0].count("<th>")>3 else ""}"><table>{m.group(1)}</table></div>',h,flags=re.S)
    return h.replace('<p>{{chart}}</p>',CHART.get(x.get('chart'),''))
BAND=f'''<section class="wrap band" aria-label="Newsletter and research"><div><h2>Get the free weekly email</h2><p>AI, robots and crypto research, every Monday, from NEEDRIX, our sister company.</p><form id="signup" novalidate><label class="hp" for="su-email">Email address</label><div class="su-row"><input id="su-email" name="email" type="email" required autocomplete="email" placeholder="you@example.com"><button type="submit">Sign up free</button></div><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><label class="su-ok"><input type="checkbox" name="consent" required><span>Yes, email me the free NEEDRIX newsletter. Free, no account needed, unsubscribe any time. My email is never sold or shared.</span></label><p class="su-msg" role="status" aria-live="polite"></p></form></div><div><h2>Who is really leading in humanoid robots?</h2><p>Nine makers compared, what the robots can do today, and what one useful hour of work really costs.</p><p><a class="su-btn" href="https://needrix.com/intelligence/humanoid-robotics-intelligence-report-2026-12">See what&#39;s in the report</a></p><p class="muted">Paid report from NEEDRIX, our sister company. Opens with a $15.99/month membership.</p></div></section>'''
NAV=[('/latest','Latest'),('/videos','Videos'),('/robots','Robots')]+[(f'/category/{c}',n) for c,n,_ in CATS]
LIB=json.load(open(os.path.join(ROOT,'content','videos.json'),encoding='utf-8'))
VIDS={v['id']:v for v in LIB['videos']}
assert len(VIDS)==len(LIB['videos']),'duplicate video id in library'
assert len(LIB['home'])>=5 and len(set(LIB['home']))==len(LIB['home']),'homepage needs 5 different videos'
for vid in LIB['home']: assert vid in VIDS,vid
for v in LIB['videos']:
    assert re.fullmatch(r'[A-Za-z0-9_-]{11}',v['id']),v['id']
    assert v.get('title') and v.get('channel')
    assert not re.search(r'[\u2012\u2013\u2014\u2015]',v['title']+v['channel']),v['id']
def page(path,title,desc,main,ld=None,typ='website',index=True,img='/og.jpg'):
    links=''.join(f'<a href="{u}">{e(n)}</a>' for u,n in NAV); url=SITE+('' if path=='/' else path)
    full=title if path=='/' else f'{title} · {NAME}'
    doc=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(full)}</title><meta name="description" content="{e(desc)}">{'' if index else '<meta name="robots" content="noindex">'}<link rel="canonical" href="{url or SITE}"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="{typ}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{img}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@RobotReviewHub"><link rel="icon" href="/favicon.ico" sizes="16x16"><link rel="icon" href="/logo.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="{NAME}" href="/rss.xml"><link rel="preload" href="/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css"><script>try{{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>{'<script type="application/ld+json">'+json.dumps(ORG).replace('<',chr(92)+'u003c')+'</script>'+('<script type="application/ld+json">'+json.dumps(ld).replace('<',chr(92)+'u003c')+'</script>' if ld else '')}</head>
<body><a class="skip" href="#content">Skip to content</a><header class="site-header"><div class="wrap header-row"><a class="brand" href="/"><img src="/logo.svg" alt="" width="36" height="36"><span class="brand-name">{NAME}<span>Robotics news</span></span></a><div class="header-actions"><a class="header-x" href="{XURL}" target="_blank" rel="noopener">Follow @RobotReviewHub on X</a><button class="icon-btn" id="theme" type="button" aria-label="Switch color theme">Dark</button><button class="menu-btn" id="menu" type="button" aria-expanded="false" aria-controls="mobile-nav">Menu</button></div></div><nav class="wrap desktop-nav" aria-label="Primary">{links}</nav><nav id="mobile-nav" class="wrap nav-panel" aria-label="Primary">{links}{XLINK}<a href="/prices">Robot prices</a><a href="/about">About</a></nav></header>
<main id="content">{main}</main>
{BAND if path!="/404" else ""}
<footer class="site-footer"><div class="wrap footer-grid"><div><strong>{NAME}</strong><p>Independent robotics news. Every story links to where the facts came from.</p><p>AI, crypto and robotics research: <a href="https://needrix.com" style="display:inline;text-decoration:underline">NEEDRIX</a>, our sister company.</p></div><div><a href="/latest">Latest</a><a href="/robots">Robot profiles</a><a href="/prices">Robot prices</a><a href="/guides">Buyer’s guides</a><a href="/rss.xml">RSS</a></div><div><a href="/about">About</a><a href="/standards">Editorial standards</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a>{XLINK}</div></div></footer><script src="/site.js"></script></body></html>'''
    f=os.path.join(OUT,'index.html' if path=='/' else path.lstrip('/')+'.html'); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w',encoding='utf-8').write(doc)
    if index and path!='/404': PAGES.append(path)
PAGES=[]
when=lambda x:e(x.get('date_text') or day(x['date']))
kick=lambda x:e({'analysis':'Analysis','guides':'Guide'}.get(x['sec'],x['cat']))
story=lambda x:f'<a class="story" href="{x["url"]}"><span class="kicker">{kick(x)}</span><h3>{e(x["title"])}</h3><span class="muted">{e(x["dek"])}</span><span class="meta">{when(x)}</span></a>'
card=lambda x:story(x).replace('class="story"','class="card"',1)
rcard=lambda x:f'<a class="card robot-card" href="{x["url"]}">{icon(x)}<div><h3>{e(x["title"])}</h3><span class="muted">{e(x["dek"])}</span><span class="meta">{e(x["price"])}</span></div></a>'
def head(t,u,l): return f'<div class="section-head"><h2>{e(t)}</h2><a href="{u}">{e(l)}</a></div>'
def srcbox(x): return '<aside class="source-box"><strong>Sources</strong><ul>'+''.join(f'<li><a href="{e(u)}" rel="noopener noreferrer">{e(n)}</a></li>' for n,u in x['sources'])+'</ul></aside>'
def image(x):
    if not x.get('image'): return ''
    return f'<figure class="story-image"><img src="/img/{e(x["image"])}" alt="{e(x["image_alt"])}" width="1600" height="900"><figcaption>{e(x["image_by"])}</figcaption></figure>'
def video(x):
    if not x.get('video'): return ''
    vid=e(x['video']); title=e(x['video_title'])
    credit=e(x['video_credit']) if x.get('video_credit') else f"Video: {e(x['video_by'])} on YouTube"
    return f'<figure class="story-video"><div class="story-video-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?autoplay=0" title="{title}" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div><figcaption><a href="https://www.youtube.com/watch?v={vid}" rel="noopener noreferrer">{credit}</a></figcaption></figure>'
def facade(v):
    vid=e(v['id']); title=e(v['title']); channel=e(v['channel'])
    return f'<figure class="video-card"><button class="video-facade" type="button" data-video="{vid}" data-title="{title}" aria-label="Play {title}"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><span class="video-play" aria-hidden="true"></span></button><figcaption><strong>{title}</strong><span>{channel}</span><a href="https://www.youtube.com/watch?v={vid}" rel="noopener noreferrer">Watch on YouTube</a></figcaption></figure>'
USED=set()
def match_video(x):
    if x.get('video') or x.get('sec')!='news': return None
    text=' '.join([x.get('title',''),x.get('dek','')]).lower()
    best=None; score=0
    for v in LIB['videos']:
        if v['id'] in USED and x['slug'] not in v.get('slugs',[]): continue
        if not v.get('attach') and x['slug'] not in v.get('slugs',[]): continue
        s=0
        if x['slug'] in v.get('slugs',[]): s=100
        elif v.get('attach'):
            need=v.get('all') or []
            if need and all(k in text for k in need):
                s=10+len(need)
        if s>score: best=v; score=s
    if best: USED.add(best['id'])
    return best
def crumbs(a,u,t,p): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":a,"item":SITE+u},{"@type":"ListItem","position":2,"name":t,"item":SITE+p}]}
def main():
    shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(os.path.join(ROOT,'static'),OUT)
    news,ana,gui,rob=[load(s) for s in SEC]; rob.sort(key=lambda x:x['title']); allp=sorted(news+ana+gui,key=lambda x:(x['date'],x['sec']!='news',x['slug']),reverse=True)
    USED.clear(); USED.update(x['video'] for x in news+rob+gui+ana if x.get('video'))
    org={"@type":"NewsMediaOrganization","name":NAME,"url":SITE,"logo":{"@type":"ImageObject","url":SITE+"/logo.svg"},"sameAs":[XURL]}
    for x in news+ana+gui:
        same=[y for y in allp if y['url']!=x['url'] and y['category']==x['category']][:3]
        back={'news':(x['cat'],f"/category/{x['category']}"),'analysis':(x['cat'],f"/category/{x['category']}"),'guides':('Guides','/guides')}[x['sec']]
        ld={"@context":"https://schema.org","@graph":[{"@type":"NewsArticle" if x['sec']=='news' else "Article","headline":x['title'],"description":x['dek'],"datePublished":x['added'],"dateModified":x.get('updated',x['added']),"mainEntityOfPage":SITE+x['url'],"image":[SITE+(f"/img/{x['image']}" if x.get("image") else "/og.jpg")],"author":org,"publisher":org,"articleSection":x['cat']},crumbs(*back,x['title'],x['url'])]}
        label=f'<time datetime="{x["date"]}">{when(x)}</time>' if x['sec']=='news' else f'<span>Updated {day(x.get("updated",x["added"]))}</span>'
        matched=match_video(x)
        page(x['url'],x['title'],x['dek'],f'<article class="wrap article{"" if x["sec"]=="news" else " wide-page"}"><a class="kicker" href="{back[1]}">{e(back[0])}</a><h1>{e(x["title"])}</h1><p class="dek">{e(x["dek"])}</p><p class="meta">{label}</p><div class="why"><strong>Why it matters</strong><span>{e(x["why"])}</span></div>{image(x)}{video(x)}{facade(matched) if matched else ""}<div class="prose">{md(x)}</div>{srcbox(x)}{FOLLOW if x['sec']=='news' else ''}</article><section class="wrap more">{head("Read next",back[1],"More")}<div class="card-grid three">{"".join(map(card,same))}</div></section>',ld,'article',img=f"/img/{x['image']}" if x.get('image') else '/og.jpg')
    for x in rob:
        rel=[y for y in allp if x['title'].split()[-1].lower() in y['title'].lower() or x['title'].split()[0].lower() in y['title'].lower()][:3] or ana[:3]
        rows=''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a,b in [('Maker',x['maker']),('Type',x['kind']),('Price',x['price']),('Status',x['status'])]+x['specs'])
        page(x['url'],x['title']+': price, specs and what it can do',x['dek'],f'<article class="wrap article"><a class="kicker" href="/robots">Robot profiles</a><div class="robot-head"><h1>{e(x["title"])}</h1>{icon(x)}</div><p class="dek">{e(x["dek"])}</p><p class="meta"><span>Checked {day(x.get("updated",x["date"]))}</span></p><div class="table specs"><table>{rows}</table></div>{video(x)}<div class="prose">{md(x)}</div>{srcbox(x)}</article><section class="wrap more">{head("Related","/latest","All stories")}<div class="card-grid three">{"".join(map(card,rel))}</div></section>',{"@context":"https://schema.org",**crumbs('Robot profiles','/robots',x['title'],x['url'])},'article')
    for c,n,d in CATS:
        xs=[x for x in allp if x['category']==c or (c=='reviews' and x['sec']=='guides')]
        page(f'/category/{c}',n,d,f'<div class="wrap page"><h1>{e(n)}</h1><p class="dek">{e(d)}</p><div class="feed">{"".join(map(story,xs))}</div></div>')
    page('/latest','Latest robotics news','Every story, newest first.','<div class="wrap page"><h1>Latest</h1><div class="feed">'+''.join(map(story,allp))+'</div></div>')
    page('/videos','Robot videos','Official videos of humanoids, robot dogs, warehouse robots, home robots and robotaxis.','<div class="wrap page"><h1>Robot videos</h1><p class="dek">Clips from the companies that build these machines. Press play to watch here.</p><div class="video-grid">'+''.join(facade(v) for v in LIB['videos'])+'</div></div>')
    page('/guides','Robot buyer’s guides','Plain-English help with robot vacuums, mowers, humanoids and robot dogs.','<div class="wrap page"><h1>Buyer’s guides</h1><p class="dek">Based on published tests, public prices and official documents. We say so when we have not tested something ourselves, and so far that is every product here.</p><div class="card-grid">'+''.join(map(card,gui))+'</div></div>')
    page('/robots','Robot profiles','Price, specs, and what each robot has been shown to do.','<div class="wrap page"><h1>Robot profiles</h1><p class="dek">What it costs, where it works, and what is still unknown.</p><div class="card-grid">'+''.join(map(rcard,rob))+f'</div><section class="section">{head("How we compare them","/category/humanoids","More")}<div class="card-grid">'+''.join(map(card,[a for a in ana if a['slug'] in('who-is-leading-humanoid-robots','how-to-read-robot-claims')]))+'</div></section></div>')
    prow=lambda x:f'<tr><td><a href="{x["url"]}">{e(x["title"])}</a></td><td>{e(x["price"])}</td></tr>'
    extra=open(os.path.join(ROOT,'content','prices.md'),encoding='utf-8').read()
    page('/prices','Robot prices: what robots cost in 2026','Public prices for humanoids, robot dogs, vacuums, mowers and robotaxis.','<article class="wrap article wide-page"><h1>Robot prices</h1><p class="dek">Prices from makers’ pages and published reports. They change often, and tax and shipping are usually extra.</p><div class="prose"><h2>Humanoids and robot dogs</h2><div class="table"><table><tr><th>Robot</th><th>Price</th></tr>'+''.join(map(prow,rob))+'</table></div>'+md({'body':extra})+'</div></article>')
    for s in ('about','standards','privacy','terms'):
        t,b=open(os.path.join(ROOT,'content','pages',s+'.md'),encoding='utf-8').read().split('\n',1)
        page('/'+s,t,t+' for Robot Review Hub.',f'<div class="wrap page prose"><h1>{e(t)}</h1>{md({"body":b})}</div>')
    lead=next((x for x in news[:12] if x.get('lead')),news[0]); rest=[x for x in news if x is not lead]
    home=f'<div class="wrap"><article class="lead"><div><a class="kicker" href="/category/{lead["category"]}">{e(lead["cat"])}</a><h1><a style="text-decoration:none" href="{lead["url"]}">{e(lead["title"])}</a></h1></div><div><p class="dek">{e(lead["dek"])}</p><p class="meta">{when(lead)}</p></div></article>'
    home+=f'<section class="section latest-videos">{head("Latest Robot Videos","/videos","All videos")}<div class="video-grid">'+''.join(facade(VIDS[i]) for i in LIB['home'])+'</div></section>'
    top=[x for s in ('fcc-robot-rule','best-robot-vacuums','robots-you-can-buy-now','robot-lawn-mowers') for x in gui if x['slug']==s]
    home+=f'<div class="home-cols"><section class="section">{head("Latest","/latest","All stories")}<div class="feed">{"".join(map(story,rest[:8]))}</div></section><section class="section">{head("Buying help","/guides","All guides")}<div class="feed">{"".join(map(story,top))}</div></section></div>'
    home+=f'<section class="section">{head("Robot profiles","/robots","All robots")}<div class="card-grid three">'+''.join(rcard(x) for s in ('1x-neo','tesla-optimus','unitree-g1','agility-digit','boston-dynamics-atlas','unitree-go2') for x in rob if x['slug']==s)+'</div></section>'
    home+=f'<section class="section">{head("Analysis","/category/humanoids","More")}<div class="card-grid three">{"".join(card(x) for s in ("who-is-leading-humanoid-robots","what-humanoid-robots-can-do-today","humanoid-robot-cost-per-hour","will-humanoid-robots-take-jobs","humanoid-robot-safety-privacy","how-to-read-robot-claims") for x in ana if x["slug"]==s)}</div></section>'
    shown={lead['url']}|{x['url'] for x in rest[:8]}
    for c,n,_ in CATS[:-1]:
        xs=[x for x in news if x['category']==c and x['url'] not in shown][:3]
        if xs: home+=f'<section class="section">{head(n,"/category/"+c,"More")}<div class="card-grid three">{"".join(map(card,xs))}</div></section>'
    page('/',NAME+' · Robotics news, prices and buyer’s guides','Clear, sourced robotics news, robot prices, profiles and buyer’s guides.',home+'</div>',{"@context":"https://schema.org","@type":"WebSite","name":NAME,"url":SITE})
    page('/404','Page not found','Page not found.','<div class="wrap page"><h1>Page not found</h1><p>Try the <a href="/latest">latest stories</a> or <a href="/robots">robot profiles</a>.</p></div>',index=False)
    lm={x['url']:x.get('updated',x['added']) for x in news+ana+gui+rob}
    open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{p if p!="/" else "/"}</loc>{"<lastmod>"+lm[p]+"</lastmod>" if p in lm else ""}</url>\n' for p in PAGES)+'</urlset>\n')
    open(OUT+'/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n'); open(OUT+'/CNAME','w').write('robotreviewhub.com\n'); open(OUT+'/.nojekyll','w').close()
    from email.utils import format_datetime
    rss=''.join(f'<item><title>{e(x["title"])}</title><link>{SITE}{x["url"]}</link><guid>{SITE}{x["url"]}</guid><description>{e(x["dek"])}</description><pubDate>{format_datetime(dt.datetime.fromisoformat(x["added"]+"T12:00:00+00:00"))}</pubDate></item>' for x in allp[:40])
    open(OUT+'/rss.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><link>{SITE}</link><description>Robotics news, prices and guides</description>{rss}</channel></rss>')
    # checks: no broken inside links, no private names
    have={p for p in PAGES}|{'/'+os.path.relpath(os.path.join(d,f),OUT) for d,_,fs in os.walk(OUT) for f in fs}; bad=[]
    for d,_,fs in os.walk(OUT):
        for f in fs:
            if not f.endswith('.html'): continue
            t=open(os.path.join(d,f),encoding='utf-8').read()
            bad+=[(f,u) for u in re.findall(r'(?:href|src)="(/[^"#]*)"',t) if u not in have]
            if '{{' in t: bad.append((f,'unfilled {{'))
    if bad: sys.exit('Problems: '+str(bad[:20]))
    print(f'{len(news)} news, {len(ana)} analysis, {len(gui)} guides, {len(rob)} robots, {len(PAGES)} pages')
main()
