#!/usr/bin/env python3
"""สร้างหน้าเว็บ HomJai จาก data/events.json และ content/*.md
ใช้: python3 tools/build.py   (ไม่ต้องติดตั้งอะไรเพิ่ม)"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME_LIMIT = 6  # จำนวนกิจกรรมใกล้ถึงบนหน้าแรก
E = html.escape
MONTHS = ['', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
FULL = ['', 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม']
CATS = {'mind': ('สมาธิและสติ', '01-meditation', 'พักความคิดให้ช้าลง'), 'sound': ('เสียงและดนตรี', '02-sound-bath', 'ปล่อยให้เสียงพาไป'),
        'breath': ('หายใจและโยคะ', '03-breathwork-yoga', 'คืนจังหวะให้ร่างกาย'), 'run': ('วิ่งและเคลื่อนไหว', '04-run-club', 'ออกแรงด้วยกัน คุยกันง่ายขึ้น'),
        'ice': ('ซาวน่าและน้ำเย็น', '05-ice-bath-sauna', 'ร้อนสลับเย็น แล้วนั่งคุยต่อ'), 'connect': ('พบเพื่อนผู้ประกอบการ', '06-connection', 'เปิดวงคุยกับคนทำธุรกิจ')}
events = json.loads((ROOT / 'data/events.json').read_text())
for e in events:
    e['free'] = e['price'].startswith(('ฟรี', 'บริจาค'))
    e['timeText'] = e['time'] + (' น.' if e['time'][-1].isdigit() else '')
    e['text'] = ' '.join((e['title'], CATS[e['category']][0], e['categoryName'], e['venue'], e['organiser'], e['summary'])).lower()
events.sort(key=lambda e: e['dates'][0])
NAV = [('events.html', 'กิจกรรม'), ('news.html', 'ข่าวสาร'), ('how-to-book.html', 'วิธีจอง'), ('about.html', 'เกี่ยวกับเรา')]


def page(path, title, desc, body, p=''):
    nav = ''.join(f'<a href="{p}{u}"{" aria-current=page" if path == u else ""}>{t}</a>' for u, t in NAV)
    out = f'''<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta name="theme-color" content="#5B6B7F">
<link rel="icon" href="{p}Image/logo/homjai-app-icon-blue.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;700&amp;family=Nunito+Sans:wght@400;700&amp;display=swap">
<link rel="stylesheet" href="{p}assets/brand.css">
<link rel="stylesheet" href="{p}assets/style.css">
</head>
<body>
<a class="skip" href="#main">ข้ามไปเนื้อหา</a>
<header class="top"><div class="wrap">
<a class="brand" href="{p}index.html"><img src="{p}Image/logo/homjai-icon-white.svg" alt="" width="42" height="42"><span>HomJai <small>ห่มใจ</small></span></a>
<nav aria-label="เมนูหลัก">{nav}</nav>
</div></header>
<main id="main">{body}</main>
<footer><div class="wrap foot">
<div><strong>HomJai ห่มใจ</strong><p>พักใจให้เต็ม แล้วไปต่อด้วยกัน</p></div>
<div><strong>ต้องการคนคุยด้วยตอนนี้</strong><p>สายด่วนสุขภาพจิต <a href="tel:1323">1323</a> โทรฟรี 24 ชั่วโมง<br>อันตรายเร่งด่วน โทร <a href="tel:1669">1669</a></p></div>
<div><p>กิจกรรมเป็นของผู้จัดแต่ละราย มีไว้เพื่อการพักผ่อนและพบปะ ไม่ใช่การรักษา โปรดตรวจวันและราคากับผู้จัดก่อนไป</p></div>
</div></footer>
<script src="{p}assets/app.js"></script>
</body>
</html>
'''
    f = ROOT / path
    f.parent.mkdir(exist_ok=True)
    f.write_text(out)


def nowrap(s):
    return E(s).replace(' / ', '<br>').replace('–', '\u2060–\u2060')


def datebox(iso):
    d = datetime.date.fromisoformat(iso)
    return f'<span class="day">{d.day}</span><span class="mon">{MONTHS[d.month]}</span>'


def card(e, p='', h='h3', hide=False):
    c = CATS[e['category']]
    price = f'<span class="badge">{E(e["price"])}</span>' if e['free'] else E(e['price'])
    return f'''<article class="card" data-event data-cat="{e['category']}" data-dates="{' '.join(e['dates'])}" data-free="{int(e['free'])}" data-text="{E(e['text'])}"{' hidden' if hide else ''}>
<div class="pic"><img src="{p}Image/web/{c[1]}.svg" alt="" loading="lazy" width="1600" height="900"><div class="date" data-next>{datebox(e['dates'][0])}</div></div>
<div class="in"><p class="cat">{c[0]}</p><{h}><a href="{p}events/{e['slug']}.html">{E(e['title'])}</a></{h}>
<p class="meta">{E(e['dateText'])}<br>{E(e['venue'])}</p><p class="price">{price}</p></div></article>'''


def inline(s, p=''):
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    def link(m):
        u = m[2]
        if u.startswith('02-events.md#'): u = f'{p}events/{u.split("#")[1]}.html'
        return f'<a href="{u}"' + (' target="_blank" rel="noopener"' if u.startswith('http') else '') + f'>{m[1]}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, s)


# ---------- ข่าวสาร ----------
news = []
for block in re.split(r'^## ', (ROOT / 'content/03-news.md').read_text(), flags=re.M)[1:]:
    kind, rest = block.split('\n', 1)
    for a in re.split(r'^### ', rest, flags=re.M)[1:]:
        title, text = a.split('\n', 1)
        paras = [x.strip() for x in text.strip().split('\n\n')]
        news.append(dict(kind='กิจกรรม' if 'ข่าว' in kind else 'บทความ', title=title.strip(), date=paras[0], body=paras[1:], id=f'n{len(news) + 1}'))


def newsdate(n):
    return re.sub(r'\*\*(.+?)\*\*', r'\1', n['date']).replace('วันที่ข่าว:', 'ลงข่าว').replace('วันที่จัด:', 'วันจัด')


arts = ''.join(f'<article class="story" id="{n["id"]}"><p class="cat">{n["kind"]}</p><h2>{E(n["title"])}</h2><p class="meta">{E(newsdate(n))}</p>' + ''.join(f'<p>{inline(b)}</p>' for b in n['body']) + '</article>' for n in news)
page('news.html', 'ข่าวสารและบทความ | HomJai', 'ข่าวกิจกรรมและบทความดูแลใจสำหรับผู้ประกอบการ',
     f'<div class="wrap narrow"><h1>ข่าวสารและบทความ</h1>{arts}</div>')

# ---------- หน้าแรก ----------
months = sorted({d[:7] for e in events for d in e['dates']})
opts = '<option value="">ทุกเดือน</option>' + ''.join(f'<option value="{m}">{FULL[int(m[5:])]} {int(m[:4]) + 543}</option>' for m in months)
catopts = '<option value="">ทุกหมวด</option>' + ''.join(f'<option value="{k}">{c[0]}</option>' for k, c in CATS.items())
soon = ''.join(card(e, hide=i >= HOME_LIMIT) for i, e in enumerate(events))
cats = ''.join(f'<a class="cat-link" href="events.html?cat={k}"><img src="Image/web/{c[1]}.svg" alt="" width="1600" height="900"><strong>{c[0]}</strong></a>' for k, c in CATS.items())
latest = ''.join(f'<li><a href="news.html#{n["id"]}"><span class="cat">{n["kind"]}</span><strong>{E(n["title"])}</strong><span class="meta">{E(newsdate(n))}</span></a></li>' for n in news[:4])
page('index.html', 'HomJai ห่มใจ | กิจกรรมพักใจของผู้ประกอบการในกรุงเทพฯ', 'รวมกิจกรรมผ่อนคลายและพบเพื่อนผู้ประกอบการในกรุงเทพฯ พร้อมวันจัด ราคา และข้อควรรู้', f'''
<section class="hero"><div class="wrap"><div class="hero-text"><h1>พักใจให้เต็ม<br>แล้วไปต่อด้วยกัน</h1>
<p>กิจกรรมผ่อนคลายและพบเพื่อนผู้ประกอบการในกรุงเทพฯ ดูวันจัด ราคา และข้อควรรู้ได้ในที่เดียว</p></div>
<img class="hero-pic" src="Image/web/hero.svg" alt="" width="1600" height="900">
<form class="search" action="events.html" method="get"><label><span>หมวด</span><select name="cat">{catopts}</select></label>
<label><span>เดือน</span><select name="month">{opts}</select></label>
<label class="grow"><span>คำค้น</span><input type="search" name="q" placeholder="ชื่อกิจกรรม ย่าน หรือผู้จัด"></label>
<button class="btn btn-accent" type="submit">ค้นหากิจกรรม</button></form></div></section>
<nav class="cats" aria-label="หมวดกิจกรรม">{cats}</nav>
<section class="wrap"><div class="head"><h2>กิจกรรมใกล้ถึง</h2><a href="events.html">ดูกิจกรรมทั้งหมด</a></div>
<div class="grid" data-limit="{HOME_LIMIT}">{soon}</div><p id="soon-none" class="empty" hidden>ยังไม่มีกิจกรรมรอบใหม่ในตอนนี้</p></section>
<section class="split-2"><div class="wrap"><div><div class="head"><h2>ข่าวสารล่าสุด</h2><a href="news.html">อ่านทั้งหมด</a></div><ul class="newslist">{latest}</ul></div>
<div><h2>ใช้เว็บนี้อย่างไร</h2><ol class="steps small"><li><strong>เลือกกิจกรรม</strong><span>ค้นจากหมวด เดือน หรือย่านที่สะดวก</span></li>
<li><strong>อ่านข้อควรรู้</strong><span>ดูวัน ราคา และสิ่งที่ควรเตรียมก่อนไป</span></li>
<li><strong>จองกับผู้จัด</strong><span>กดปุ่มในหน้ากิจกรรมเพื่อไปยังหน้าของผู้จัด</span></li></ol>
<a class="btn btn-ghost" href="how-to-book.html">ดูวิธีจอง</a></div></div></section>
<section class="note"><div class="wrap"><h2>สิทธิพิเศษเมื่อจองผ่าน HomJai</h2><p>เราจะประกาศส่วนลดที่นี่เมื่อตกลงกับผู้จัดแล้ว ระหว่างนี้ราคาที่แสดงเป็นราคาของผู้จัดเอง</p></div></section>''')

# ---------- กิจกรรมทั้งหมด ----------
chips = '<button type="button" data-cat="" aria-pressed="true">ทั้งหมด</button>' + ''.join(f'<button type="button" data-cat="{k}" aria-pressed="false">{c[0]}</button>' for k, c in CATS.items())
page('events.html', 'กิจกรรมทั้งหมด | HomJai', 'กิจกรรมพักใจและพบเพื่อนผู้ประกอบการในกรุงเทพฯ',
     f'''<div class="wrap"><h1>กิจกรรมทั้งหมด</h1><p class="lead">ตรวจข้อมูลกับหน้าผู้จัดเมื่อ 24 ธันวาคม 2569</p>
<form class="filters" id="filters" autocomplete="off"><input type="search" name="q" aria-label="ค้นหากิจกรรม" placeholder="ชื่อกิจกรรม ย่าน หรือผู้จัด">
<div class="chips" role="group" aria-label="หมวด">{chips}</div>
<label>เดือน <select name="month">{opts}</select></label><label class="check"><input type="checkbox" name="free"> ฟรีหรือบริจาค</label></form>
<p id="count" class="meta" aria-live="polite">{len(events)} กิจกรรม</p>
<div class="grid" id="list">{''.join(card(e, h='h2') for e in events)}</div>
<p id="none" class="empty" hidden>ยังไม่มีกิจกรรมที่ตรงกับตัวเลือกนี้ <button class="btn btn-ghost" type="button" id="reset">ล้างตัวกรอง</button></p></div>''')

# ---------- หน้ากิจกรรม ----------
for e in events:
    c = CATS[e['category']]
    q = [('วันที่จัด', e['dateText']), ('เวลา', e['timeText']), ('สถานที่', e['venue']), ('ราคา', e['price']), ('ผู้จัด', e['organiser'])]
    dl = ''.join(f'<div><dt>{a}</dt><dd>{nowrap(b)}</dd></div>' for a, b in q)
    ext = f'<a class="btn btn-accent" href="{E(e["url"])}" target="_blank" rel="noopener">ดูและจองกับผู้จัด</a>'
    more = [x for x in events if x['category'] == e['category'] and x is not e][:3]
    rel = f'<section class="related"><h2>กิจกรรมแนวเดียวกัน</h2><div class="grid">{"".join(card(x, "../") for x in more)}</div></section>' if more else ''
    page(f'events/{e["slug"]}.html', f'{e["title"]} | HomJai', e['summary'], f'''<div class="wrap event" data-event data-dates="{' '.join(e['dates'])}">
<p class="crumb"><a href="../events.html">กิจกรรมทั้งหมด</a></p>
<div class="split"><div class="intro"><img class="cover" src="../Image/web/{c[1]}.svg" alt="" width="1600" height="900"><p class="cat">{c[0]}</p><h1>{E(e['title'])}</h1>
<p class="lead">{E(e['summary'])}</p></div>
<aside><p class="past" hidden>กิจกรรมนี้จบไปแล้ว</p><dl>{dl}</dl>{ext}<p class="meta">HomJai รวบรวมข้อมูลจากหน้าผู้จัดเมื่อ 24 ธันวาคม 2569 และยังไม่ได้เป็นพาร์ตเนอร์กับผู้จัดรายนี้</p></aside>
<div class="more"><h2>ทำไมถึงเหมาะกับคนทำธุรกิจ</h2><p>{E(e['fit'])}</p>
<div class="care"><h2>ควรรู้ก่อนไป</h2><p>{E(e['caution'])}</p></div></div></div>{rel}</div>''', '../')

# ---------- วิธีจอง ----------
md = (ROOT / 'content/05-how-to-book.md').read_text()
qa = re.findall(r'^\*\*(.+?)\*\*\n(.+)$', md.split('## คำถามที่พบบ่อย')[1], flags=re.M)
steps = re.findall(r'^\d\. \*\*(.+?)\*\* (.+)$', md, flags=re.M)
page('how-to-book.html', 'วิธีจอง | HomJai', 'วิธีเลือกและจองกิจกรรม', f'''<div class="wrap narrow"><h1>วิธีจองกิจกรรม</h1>
<ol class="steps">{''.join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in steps)}</ol>
<h2>คำถามที่พบบ่อย</h2>{''.join(f'<details><summary>{E(a)}</summary><p>{E(b)}</p></details>' for a, b in qa)}</div>''')

# ---------- เกี่ยวกับเรา ----------
ab = (ROOT / 'about.md/about.md').read_text().split('---', 2)[2]
body = ''
for b in ab.strip().split('\n\n'):
    if b.startswith('!['): body += '<img class="cover" src="Image/web/06-connection.svg" alt="ผู้ประกอบการสี่คนยืนคุยกัน" width="1600" height="900">'
    elif b.startswith('# '): body += f'<h1>{inline(b[2:])}</h1>'
    elif b.startswith('## '): body += f'<h2>{inline(b[3:])}</h2>'
    elif b.startswith('- '): body += '<ul>' + ''.join(f'<li>{inline(x[2:])}</li>' for x in b.split('\n')) + '</ul>'
    else: body += f'<p>{inline(b)}</p>'
page('about.html', 'เกี่ยวกับเรา | HomJai', 'ที่มาของ HomJai ห่มใจ', f'<div class="wrap narrow">{body}</div>')
print(f'สร้างแล้ว: 5 หน้าหลัก และ {len(events)} หน้ากิจกรรม')
