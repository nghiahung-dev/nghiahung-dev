"""Writes every page in ../public from one template, so the languages never drift.
Run: python3 src/build.py   (then commit src and public together; the deploy does not run this)
Add --images to redraw the link preview pictures too (needs Google Chrome); do it when the name, headline or goat changes.
To add a language, write its dict below and add it to LANGS; the menu and links follow."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
PUBLIC = HERE.parent / "public"
SITE = "https://nghiahung.dev"
part = lambda name: (HERE / "parts" / name).read_text().strip()
ico = lambda d, cls="": f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'

EN = dict(
    lang="en", url="/", name="English", offer="View in English",
    title="Nghia Hung · I solve business problems with software",
    desc="Nghia Hung builds software that fixes what slows a business down, from matching payments to copying data by hand. Founder of ByteCode, BytePay and MH EDU VĂN.",
    locale="en_US", share_alt="A goat in sunglasses riding a scooter, next to the words: I solve business problems with software",
    home="hung.dev, home", hello="Hi, I'm Hung",
    h1='I solve business problems <em>with&nbsp;software</em>',
    lead="Tell me what's slowing you down and I'll build the fix. The three products below are mine, and all of them are live.",
    goat="A goat on a scooter. Press to play.",
    work="Things I've built", prev="Previous project", next="Next project",
    bytecode="Teaching Computer Science to Vietnamese students and getting them ready for the national exam.",
    bytepay="Every payment matched to the right person. Everyone gets their own QR code, and the money sorts itself out.",
    mhedu="Teaching literature in Hanoi to grades 6&#8288;–&#8288;12, online and in person.",
    exam="Coding exam prep", subject="For high school", q="Question 10. What prints?",
    bank="Bank · money in", got="+500,000₫", note='<mark>Chi</mark> · invoice 12', list="Customer invoices", due="Unpaid", paid="Paid", auto="Automatic",
    lesson="Literature class", grade="Online", essay='Why read books?', line1="Books let us live", line2="more than one life.", pupil="Minh's answer", teacher="Teacher", praise="Nice! Which book?",
    ask="What's holding your business back?", tell="Pick the one that sounds like you.",
    talk=[("I never know who has paid", "I never know who has paid me.", "BytePay does exactly this: money comes in and the right name gets ticked. How many payments do you get a month?"),
          ("Too much copying by hand", "We spend hours copying numbers between sheets.", "Software should do that part. Which sheet do you retype most often?"),
          ("I need a website", "My business needs a website.", "Happy to help. I built MH EDU VĂN, where students also learn online. What should yours do first?"),
          ("Something else", "It's something else, and it's a bit messy.", "Messy is fine. Tell me what happened last time it went wrong, and we'll start there.")],
    mail="Hi Hung,",
    language="Language", theme="Theme", system="System", light="Light", dark="Dark", sound="Sound on or off", sections="Sections",
    t1="Hung", t2="Projects", t3="Contact",
    contact='<a class="btn" data-greet="{greet}" href="mailto:nghiahung.dev@gmail.com">{mail}Email me</a>\n        <a class="btn quiet" href="https://zalo.me/0866979200">Chat on Zalo</a>',
    js=dict(hello=["Good morning, I'm Hung", "Good afternoon, I'm Hung", "Good evening, I'm Hung"], tap="Tap me!", ride="Vroom vroom!", wheelie="Wheeee!", hop="Beep beep! Home for Tết", busy="Easy there!", still=["Beep beep!", "Hi there!"]),
)
VI = dict(
    lang="vi", url="/vi/", name="Tiếng Việt", offer="Xem tiếng Việt",
    title="Nghĩa Hùng · Giải quyết vấn đề của doanh nghiệp bằng phần mềm",
    desc="Nghĩa Hùng làm phần mềm gỡ những chỗ đang vướng của doanh nghiệp, từ đối soát thanh toán đến nhập liệu tay. Sáng lập ByteCode, BytePay và MH EDU VĂN.",
    locale="vi_VN", share_alt="Chú dê đeo kính râm đi xe ga, bên cạnh dòng chữ: Mình giải quyết vấn đề của doanh nghiệp bằng phần mềm",
    home="hung.dev, trang chủ", hello="Chào bạn, mình là Hùng",
    h1='Mình giải&nbsp;quyết vấn&nbsp;đề của doanh&nbsp;nghiệp <em>bằng phần&nbsp;mềm</em>',
    lead="Bạn kể chuyện đang vướng, mình làm phần mềm để gỡ. Ba sản phẩm bên dưới là do mình sáng lập và đang chạy thật.",
    goat="Chú dê đi xe ga. Bấm để chơi.",
    work="Sản phẩm mình đã làm", prev="Dự án trước", next="Dự án tiếp theo",
    bytecode="Dạy Tin học và luyện thi tốt nghiệp THPT cho học sinh Việt Nam.",
    bytepay="Thanh toán đúng người, đúng khoản. Mỗi người một mã QR, tiền về là tự khớp.",
    mhedu="Dạy Văn ở Hà Nội cho học sinh lớp 6&#8288;–&#8288;12, học online và trực tiếp.",
    exam="Luyện thi Tin học", subject="Cho học sinh THPT", q="Câu 10. Kết quả là gì?",
    bank="Ngân hàng · tiền vào", got="+500.000đ", note='<mark>Chi</mark> · hoá đơn 12', list="Hoá đơn của khách", due="Chưa trả", paid="Đã trả", auto="Tự động",
    lesson="Lớp Văn online", grade="Lớp 9", essay='Vì sao nên đọc sách?', line1="Sách cho ta sống", line2="thêm nhiều cuộc đời.", pupil="Bài của Minh", teacher="Cô giáo", praise="Hay! Cuốn nào vậy em?",
    ask="Doanh nghiệp bạn đang vướng ở đâu?", tell="Chọn chuyện giống bạn nhất nhé.",
    talk=[("Không rõ ai đã trả tiền", "Mình chẳng bao giờ rõ ai đã trả tiền rồi.", "BytePay của mình lo đúng chuyện này: tiền về là tự đánh dấu đúng tên. Mỗi tháng bạn nhận khoảng bao nhiêu lượt?"),
          ("Nhập liệu tay quá nhiều", "Bên mình ngày nào cũng chép số từ file này sang file kia.", "Phần đó cứ để phần mềm làm. File nào bạn phải chép lại nhiều nhất?"),
          ("Cần một trang web", "Bên mình đang cần một trang web.", "Để mình giúp. Mình từng làm trang MH EDU VĂN, học sinh học online được luôn. Bạn cần trang làm gì trước tiên?"),
          ("Chuyện khác", "Chuyện khác, mà hơi rối.", "Rối cũng không sao. Bạn kể lần gần nhất nó gây phiền cho bạn đi, mình bắt đầu từ đó.")],
    mail="Chào Hùng,",
    language="Ngôn ngữ", theme="Giao diện", system="Theo máy", light="Sáng", dark="Tối", sound="Bật hoặc tắt âm thanh", sections="Các phần của trang",
    t1="Hùng", t2="Dự án", t3="Liên hệ",
    contact='<a class="btn" href="https://zalo.me/0866979200">Nhắn Zalo</a>\n        <a class="btn quiet square" data-greet="{greet}" href="mailto:nghiahung.dev@gmail.com" aria-label="Gửi email cho Hùng" title="Gửi email">{mail}</a>',
    js=dict(hello=["Chào buổi sáng, mình là Hùng", "Chào buổi chiều, mình là Hùng", "Chào buổi tối, mình là Hùng"], tap="Bấm mình đi!", ride="Brừm brừm!", wheelie="Húuuu!", hop="Bíp bíp! Tết này về quê nha", busy="Từ từ đã nào!", still=["Bíp bíp!", "Chào bạn nha!"]),
)

MAIL = ico('<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M4 7.5l8 6 8-6"/>')
OUT = ico('<path d="M7 17L17 7M8.5 7H17v8.5"/>', "out")
CHECK = ico('<path d="M5 12.5l4.5 4.5L19 7.5"/>', "check")
BANK = ico('<path d="M4 9.5L12 5l8 4.5zM6 10v6.500M10 10v6.500M14 10v6.500M18 10v6.500M4 19h16"/>'.replace("500", "5"))
TEACHER = ico('<circle cx="12" cy="8.5" r="3.500"/><path d="M5.500 19.500c.6-3.600 3.200-5.500 6.500-5.500s5.900 1.900 6.500 5.500"/>'.replace("500", "5").replace("600", "6").replace("200", "2").replace("900", "9"))
GLOBE = ico('<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c5 5.2 5 11.8 0 17M12 3.500c-5 5.200-5 11.800 0 17"/>'.replace("500", "5").replace("200", "2").replace("800", "8"))
SCREEN = ico('<rect x="3.5" y="4.5" width="17" height="12" rx="2"/><path d="M9 20h6M12 16.5V20"/>', "i-system")
SUN = ico('<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>', "i-light")
MOON = ico('<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5Z"/>', "i-dark")
LANGS = [EN, VI]


def languages(t):
    return "\n".join(f'    <a href="{o["url"]}" hreflang="{o["lang"]}" lang="{o["lang"]}"{" aria-current=true" if o is t else ""}>{o["name"]}{CHECK}</a>' for o in LANGS)


def tools(t, place):
    """Language, sound and theme. The same three sit in the top bar and the footer; script.js drives both sets."""
    sound = ico('<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path class="waves" d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11"/><path class="cross" d="M16 9.5l5 5M21 9.5l-5 5"/>')
    names = json.dumps({k: t[k] for k in ("system", "light", "dark")}, ensure_ascii=False).replace('"', "&quot;")
    return f'''<div class="tools">
    <button class="tool lang" type="button" popovertarget="languages" data-from="{place}" aria-label="{t["language"]}: {t["name"]}" title="{t["language"]}">{GLOBE}<span>{t["lang"].upper()}</span></button>
    <button class="tool sound" type="button" aria-label="{t["sound"]}" title="{t["sound"]}" aria-pressed="true">{sound}</button>
    <button class="tool theme" type="button" data-label="{t["theme"]}" data-names="{names}" aria-label="{t["theme"]}">{SCREEN}{SUN}{MOON}<span class="tip"></span></button>
  </div>'''


# The project drawings show what each product is for, not its screens, so a redesign never dates them.
# script.js walks data-step while a drawing is on screen; data-step here is the resting picture.
def exam(t):
    picks = "".join(f'<li{" class=good" if k == "B" else ""}><b>{k}</b>{v}{CHECK if k == "B" else ""}</li>' for k, v in (("A", 20), ("B", 14), ("C", 24), ("D", 9)))
    return f'''<div class="art exam" data-steps="4" data-step="3" aria-hidden="true">
          <div class="exam-top"><span><b>{t["exam"]}</b>{t["subject"]}</span><em class="score">10<small>/10</small></em></div>
          <p>{t["q"]}</p>
          <pre><s>print</s>(<u>2</u> + <u>3</u> * <u>4</u>)</pre>
          <ul>{picks}</ul>
        </div>'''


def match(t):
    """A bank message comes in; the name in it finds the one row it pays for."""
    row = lambda name, cls: f'<li class="{cls}"><span class="face">{name[0]}</span><b>{name}{"<small>" + t["auto"] + "</small>" if cls == "right" else ""}</b><span class="state"><em>{t["due"]}</em><strong>{CHECK}{t["paid"]}</strong></span></li>'
    return f'''<div class="art pay" data-steps="4" data-step="3" aria-hidden="true">
          <div class="note"><span class="bank">{BANK}</span><span><small>{t["bank"]}</small><b>{t["got"]}</b><i>{t["note"]}</i></span></div>
          <h4>{t["list"]}</h4>
          <ul>{row("An", "done")}{row("Bình", "")}{row("Chi", "right")}</ul>
        </div>'''


def essay(t):
    """A pupil answers the question by hand; the teacher answers back in red."""
    return f'''<div class="art essay" data-steps="3" data-step="2" aria-hidden="true">
          <div class="live"><b>{t["lesson"]}</b><span>{t["grade"]}</span></div>
          <p>{t["essay"]}</p>
          <small>{t["pupil"]}</small>
          <div class="hand"><span>{t["line1"]}</span><span><u>{t["line2"]}</u></span>
            <svg class="pencil" viewBox="0 0 60 60"><path fill="#ffc53d" d="M18 34L44 8l8 8-26 26z"/><path fill="#ff8c52" d="M44 8l4-4q2-2 4 0l4 4q2 2 0 4l-4 4z"/><path fill="#ffe3c2" d="M18 34l8 8-14 6z"/><path fill="#0e1530" d="M14.5 43l2.5 2.5-5 2.5z"/></svg></div>
          <div class="reply"><span class="face">{TEACHER}</span><span><small>{t["teacher"]}</small><b>{t["praise"]}</b></span></div>
        </div>'''


def card(tone, name, url, text, art):
    return f'''      <article class="project {tone}">
        {OUT}
        <h3><a href="{url}">{name}</a></h3>
        <p>{text}</p>
        {art}
      </article>'''


def fonts(t):
    # font-display is optional: a font that misses the first paint waits for the next visit, so text never reflows.
    # Preloading them all gives the first visit its best chance. Every page writes "VĂN", so all need the display accents.
    files = ["latin", "vietnamese", "latin-400", "latin-600", "latin-500", "latin-700", "hand-latin"]
    if t["lang"] == "vi":
        files += ["vietnamese-400", "vietnamese-600", "vietnamese-500", "vietnamese-700", "hand-vietnamese"]
    return "\n".join(f'<link rel="preload" href="/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for f in files)


def says(t, part):
    """Every line sits in the same spot with one showing, so the panel is always as tall as the longest."""
    return "".join(f'<p{" class=show" if n == 0 else ""}>{line[part]}</p>' for n, line in enumerate(t["talk"]))


def share_file(t):
    return PUBLIC / f'share-{t["lang"]}.png'


def draw_share(t):
    """The picture chat apps show beside a link, in the site's own fonts, colours and goat. Chrome takes the screenshot."""
    css = (PUBLIC / "styles.css").read_text().replace("url(/fonts/", f"url({PUBLIC.as_uri()}/fonts/").replace("font-display: optional", "font-display: block")
    html = f'''<!DOCTYPE html><html lang="{t["lang"]}" data-theme="light"><meta charset="UTF-8"><style>{css}
      body {{ position: relative; width: 1200px; height: 630px; overflow: hidden;
        /* The site's sky, turned up: a pale picture disappears inside a white chat window */
        background: radial-gradient(760px 560px at 100% 0, #ffb3cf, transparent), radial-gradient(700px 460px at 38% 0, #ffe9a8, transparent), radial-gradient(760px 620px at 0 100%, #cfc6ff, transparent), radial-gradient(700px 460px at 100% 100%, #b5ece6, transparent), #fff4f6; }}
      .words {{ position: absolute; left: 72px; top: 0; width: 640px; height: 630px; display: flex; flex-direction: column; justify-content: center; }}
      .brand {{ font-size: 36px; }}
      h1 {{ margin: 20px 0 32px; font-size: {76 if t["lang"] == "en" else 66}px; }}
      .made {{ display: flex; gap: 12px; font: 600 24px var(--body); }}
      .made span {{ background: #fff; padding: 8px 18px; border-radius: 99px; white-space: nowrap; }}
      .rider {{ position: absolute; right: 40px; top: 92px; width: 470px; }}
    </style><body>
      <div class="words"><div class="brand">nghia<i>h</i><i>u</i><i>n</i><i>g</i>.dev</div><h1>{t["h1"]}</h1>
        <div class="made"><span style="color:var(--orange-ink)">BytePay</span><span style="color:var(--teal-ink)">ByteCode</span><span style="color:var(--coral-ink)">MH EDU VĂN</span></div></div>
      <div class="rider">{part("goat.svg")}</div></body></html>'''
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source = Path(tmp) / "share.html"
        source.write_text(html)
        subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--force-device-scale-factor=1", f"--user-data-dir={tmp}/chrome", "--window-size=1200,630", f"--screenshot={share_file(t)}", source.as_uri()],
                       check=True, capture_output=True, timeout=60)


def share_tags(t):
    # Chat apps keep a preview by its address, so the address carries a fingerprint of the picture and changes with it
    image = f'{SITE}/{share_file(t).name}?v={hashlib.sha256(share_file(t).read_bytes()).hexdigest()[:8]}'
    tags = [("og:type", "website"), ("og:site_name", "nghiahung.dev"), ("og:url", SITE + t["url"]), ("og:title", t["title"]), ("og:description", t["desc"]),
            ("og:image", image), ("og:image:type", "image/png"), ("og:image:width", 1200), ("og:image:height", 630), ("og:image:alt", t["share_alt"]),
            ("og:locale", t["locale"])] + [("og:locale:alternate", o["locale"]) for o in LANGS if o is not t]
    return "\n".join(f'<meta property="{k}" content="{v}">' for k, v in tags) + '\n<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:creator" content="@nghiahung_dev">'


def who(t):
    """Tells search engines whose site this is, and that the social profiles belong to the same person."""
    me = {"@type": "Person", "@id": f"{SITE}/#hung", "name": "Nghĩa Hùng", "alternateName": ["Nghia Hung", "nghiahung.dev"], "url": f"{SITE}/",
          "description": t["desc"], "sameAs": re.findall(r'href="(https://[^"]+)"', part("social.html"))}
    site = {"@type": "WebSite", "@id": f"{SITE}/#site", "name": "Nghĩa Hùng", "alternateName": "nghiahung.dev", "url": f"{SITE}/",
            "inLanguage": [o["lang"] for o in LANGS], "publisher": {"@id": me["@id"]}}
    profile = {"@type": "ProfilePage", "url": SITE + t["url"], "name": t["title"], "inLanguage": t["lang"], "isPartOf": {"@id": site["@id"]}, "mainEntity": {"@id": me["@id"]}}
    return json.dumps({"@context": "https://schema.org", "@graph": [profile, site, me]}, ensure_ascii=False)


def sitemap():
    links = "".join(f'<xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{url}"/>' for code, url in [(o["lang"], o["url"]) for o in LANGS] + [("x-default", "/")])
    urls = "\n".join(f'  <url><loc>{SITE}{o["url"]}</loc>{links}</url>' for o in LANGS)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}\n</urlset>\n'


def page(t):
    return f'''<!DOCTYPE html>
<html lang="{t["lang"]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t["title"]}</title>
<meta name="description" content="{t["desc"]}">
<link rel="canonical" href="{SITE}{t["url"]}">
<meta name="theme-color" content="#ffffff">
{chr(10).join(f'<link rel="alternate" hreflang="{o["lang"]}" href="{SITE}{o["url"]}">' for o in LANGS)}
<link rel="alternate" hreflang="x-default" href="{SITE}/">
{share_tags(t)}
<script type="application/ld+json">{who(t)}</script>
<link rel="icon" href="/favicon-48.png" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>
// Before first paint: the saved theme, and the saved language if it is not this one
try {{
  if (localStorage.theme && localStorage.theme !== "system") document.documentElement.dataset.theme = localStorage.theme
  const to = {json.dumps({o["lang"]: o["url"] for o in LANGS if o is not t})}[localStorage.lang]
  if (to) location.replace(to + location.hash)
}} catch {{}}
</script>
{fonts(t)}
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<header class="bar wrap" id="top">
  <a class="brand" href="#top" aria-label="{t["home"]}"><i>h</i><i>u</i><i>n</i><i>g</i>.dev</a>
  {tools(t, "top")}
  <script>
  {{
    // If the browser speaks another language we have, the button says so by name, where there is room
    const offers = {json.dumps({o["lang"]: o["offer"] for o in LANGS if o is not t}, ensure_ascii=False)}
    let saved
    try {{ saved = localStorage.lang }} catch {{}}
    const offer = offers[(navigator.language || "").toLowerCase().split("-")[0]]
    if (offer && !saved) {{
      const button = document.querySelector(".lang")
      if (innerWidth > 736) button.querySelector("span").textContent = offer
      button.classList.add("offer")
    }}
  }}
  </script>
  <nav class="menu" id="languages" popover aria-label="{t["language"]}">
{languages(t)}
  </nav>
</header>

<div class="hero wrap">
  <div>
    <p class="hello" id="hello">{t["hello"]}</p>
    <script>
    {{
      // Good morning, afternoon or evening by the visitor's clock
      const hour = new Date().getHours()
      document.getElementById("hello").textContent = {json.dumps(t["js"]["hello"], ensure_ascii=False)}[hour >= 4 && hour < 12 ? 0 : hour >= 12 && hour < 18 ? 1 : 2]
    }}
    </script>
    <h1>{t["h1"]}</h1>
    <p>{t["lead"]}</p>
  </div>
  <button class="buddy" id="goat" type="button" aria-label="{t["goat"]}">
    <span class="bubble" id="bubble" role="status"></span>
    <span class="rider" id="rider">{part("goat.svg")}</span>
  </button>
</div>

<main>
  <section class="wrap" id="work">
    <h2>{t["work"]}</h2>
    <div class="stage" id="stage">
      <div class="slider" id="slider">
{card("orange", "BytePay", "https://pay.bytecode.io.vn", t["bytepay"], match(t))}
{card("teal", "ByteCode", "https://lms.bytecode.io.vn", t["bytecode"], exam(t))}
{card("coral", "MH EDU VĂN", "https://mheduvan.vn", t["mhedu"], essay(t))}
      </div>
      <button type="button" id="prev" aria-label="{t["prev"]}">{ico('<path d="M15.5 5l-7 7 7 7"/>')}</button>
      <button type="button" id="next" aria-label="{t["next"]}">{ico('<path d="M8.5 5l7 7-7 7"/>')}</button>
    </div>
  </section>

  <section class="wrap" id="contact">
    <div class="contact">
      <div>
        <h2>{t["ask"]}</h2>
        <p>{t["tell"]}</p>
        <div class="chips">
          {"".join(f'<button type="button" aria-pressed="{str(n == 0).lower()}" data-you="{you}">{chip}</button>' for n, (chip, you, me) in enumerate(t["talk"]))}
        </div>
      </div>
      <div class="chat">
        <div class="stack you" id="you">{says(t, 1)}</div>
        <div class="me"><span class="avatar" aria-hidden="true">{part("face.svg")}</span><div class="stack" id="me" aria-live="polite">{says(t, 2)}</div></div>
        <div class="actions">
          {t["contact"].format(mail=MAIL, greet=t["mail"])}
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="wrap">
  <div class="social">
{part("social.html")}
  </div>
  {tools(t, "foot")}
</footer>

<nav class="tabs" id="tabs" aria-label="{t["sections"]}">
  <span class="lens" aria-hidden="true"></span>
  <a href="#top">{part("tab-home.svg")}<span>{t["t1"]}</span></a>
  <a href="#work">{part("tab-work.svg")}<span>{t["t2"]}</span></a>
  <a href="#contact">{part("tab-talk.svg")}<span>{t["t3"]}</span></a>
</nav>
<script type="application/json" id="copy">{json.dumps({k: v for k, v in t["js"].items() if k != "hello"}, ensure_ascii=False)}</script>
<script src="/script.js"></script>
</body>
</html>
'''


for t in LANGS:
    if "--images" in sys.argv:
        draw_share(t)
    folder = PUBLIC / t["url"].strip("/")
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(page(t))
(PUBLIC / "sitemap.xml").write_text(sitemap())
(PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
