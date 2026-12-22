"""Step 2: record the real app (web app on :3000, plus backend.sh) and make the videos.

  python record.py <work-dir> <output-dir> [page-lang ...]      e.g. record.py /tmp/w public/videos/tutorials crops-hi

Add --dry to only check that every step still works.

Everything on screen is the running app with a made-up farmer. Two things are supplied here instead:
the weather (one real Open-Meteo forecast, reused so that both languages match) and Kisaan AI's
replies (the local app has no AI key), whose facts come from src/Backend/knowledge.
"""
import base64
import json
import re
import subprocess
import sys
import time
import urllib.request
import uuid
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

from pages import PAGES, SEEN, SOWN, TITLES

HERE = Path(__file__).parent
WEB, API = "http://localhost:3000", "http://localhost:8001/api/v1"
W, H, CAPTION, SCALE = 432, 768, 122, 5 / 3
DRY = "--dry" in sys.argv  # only check that every step still works; needs no voice files
PASSWORD = "Kheti-Badi-2026x"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

STAGE = """<!doctype html><meta charset=utf-8><style>
*{box-sizing:border-box;margin:0} body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:#12301c;font-family:'Kohinoor Devanagari','Noto Sans Devanagari',system-ui,sans-serif}
iframe{position:absolute;left:0;top:0;width:%(W)dpx;height:%(app)dpx;border:0;background:#fff}
#cap{position:absolute;left:0;right:0;bottom:0;height:%(cap)dpx;background:#12301c;border-top:3px solid #e3a51f;color:#fff;display:grid;place-items:center;text-align:center;padding:6px 14px;font-size:19px;font-weight:600;line-height:1.38}
#ring{position:absolute;border:4px solid #ff9800;border-radius:14px;box-shadow:0 0 0 3px rgba(255,255,255,.85),0 4px 18px rgba(0,0,0,.35);opacity:0;transition:opacity .2s;pointer-events:none}
#dot{position:absolute;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%%;background:rgba(255,152,0,.55);border:3px solid #fff;opacity:0;transform:scale(1.5);transition:all .22s;pointer-events:none}
#card{pointer-events:none;position:absolute;inset:0;bottom:%(cap)dpx;background:linear-gradient(160deg,#2e7044,#12301c);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;transition:opacity .4s;text-align:center;padding:20px}
#card img{width:120px;height:120px;border-radius:28px} #card b{font-size:42px;line-height:1.25} #card span{font-size:21px;color:#ffd76a;font-weight:700}
</style><iframe id=app allow="microphone"></iframe><div id=ring></div><div id=dot></div>
<div id=card><img src="/logo192.png"><span>%(brand)s</span><b>%(title)s</b></div><div id=cap></div>"""


def api(method, path, body=None, token=None, ip=None, form=None):
    headers = {"X-Requested-With": "ameer-kisaan"}
    data = None
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if ip:
        headers["X-Demo-Ip"] = ip  # see backend.sh: one address per made-up farmer
    if form is not None:
        b = uuid.uuid4().hex
        parts = b""
        for k, v in form:
            if isinstance(v, Path):
                parts += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{v.name}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + v.read_bytes() + b"\r\n"
            else:
                parts += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        data = parts + f"--{b}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={b}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(API + path, data, headers, method=method)) as r:
        raw = r.read()
        return (json.loads(raw) if raw else None), r.headers


def farmer(name):
    """A new farmer account. Returns (token, refresh cookie, user)."""
    n = uuid.uuid4().int
    ip = f"10.{n % 250}.{n // 250 % 250}.{n // 62500 % 250}"
    email = f"kisan-{n % 10**12}@example.com"
    api("POST", "/auth/register", {"username": name, "email": email, "password": PASSWORD}, ip=ip)
    out, headers = api("POST", "/auth/login", {"email": email, "password": PASSWORD}, ip=ip)
    return out["accessToken"], re.search(r"ak_refresh=([^;]+)", headers["Set-Cookie"]).group(1), out["user"], ip


def seed(page, lang, token, user):
    hi = lang == "hi"
    pick = lambda a, b: a if hi else b
    if page in ("inventory", "profile"):
        for name, cat, var, q, unit, price in [
            (pick("यूरिया", "Urea"), "fertiliser", pick("नीम लेपित", "Neem coated"), 90, "kg", 6),
            (pick("गेहूँ का बीज", "Wheat seed"), "seed", "HD-2967", 40, "kg", 45),
        ]:
            api("POST", "/inventory", {"productName": name, "category": cat, "variety": var, "quantity": q, "unit": unit, "price": price}, token)
    if page in ("issues", "profile"):
        rep, _ = api("POST", "/reports", token=token, form=[("crop", pick("सरसों", "Mustard")), ("category", "pest"), ("severity", "medium"), ("district", "Ranchi"),
                     ("description", pick("फूल पर छोटे हरे कीट दिख रहे हैं।", "Small green insects on the flowers."))])
        admin, _ = api("POST", "/auth/login", {"email": "officer@example.com", "password": PASSWORD}, ip=f"10.9.{uuid.uuid4().int % 250}.7")
        api("PATCH", f"/reports/{user['id']}/{rep['id']}", {"status": "resolved", "adminNote": pick(
            "पीले चिपचिपे ट्रैप लगाएँ, फिर नीम तेल छिड़कें। हवा में छिड़काव न करें।", "Put up yellow sticky traps, then spray neem oil. Do not spray in wind.")}, admin["accessToken"])
    if page == "forum":
        posts = pick([("बिरसा उराँव", "गोबर की खाद से इस बार मिट्टी में नमी अच्छी रही।"), ("सुनीता देवी", "गेहूँ बोने के 21 दिन बाद पहला पानी दिया, पौधे अच्छे हैं।")],
                     [("Birsa Oraon", "Farmyard manure kept the soil moist this time."), ("Sunita Devi", "I gave wheat its first water 21 days after sowing. The plants look good.")])
        for name, text in posts:
            t, *_ = farmer(name)
            api("POST", "/forum/posts", {"text": text}, t)


def ai_reply(question, lang):
    hi = lang == "hi"
    pick = lambda a, b: a if hi else b
    base = {"grounded": True, "conversationId": "demo", "schemes": [], "actions": [], "followUps": []}
    if "45" in question:
        return {**base, "answer": pick("मैंने फ़ॉर्म भर दिया है। जाँच लें और पक्का करें दबाएँ।", "I have filled in the form. Check it and press Confirm."), "sources": [], "steps": [],
                "actions": [{"type": "add_stock", "productName": pick("यूरिया", "Urea"), "category": "fertiliser", "variety": pick("यूरिया", "Urea"), "quantity": 45, "unit": "kg", "price": 6}]}
    return {**base, "answer": pick(
        "गेहूँ में **पहली सिंचाई बुवाई के 18 से 25 दिन बाद** करें, जब शिखर जड़ निकलती है [1]।\n- बारिश आने वाली हो तो रुकें।",
        "Give wheat its **first irrigation 18 to 25 days after sowing**, when the crown roots appear [1].\n- Wait if rain is expected."),
        "sources": [{"title": pick("झारखंड फसल कैलेंडर: गेहूँ", "Jharkhand crop calendar: Wheat"), "kind": "guide", "url": None}],
        "steps": [{"tool": "guides", "results": 1}], "followUps": [pick("गेहूँ में दूसरा चरण कौन सा है?", "Which stage comes next in wheat?")]}


class Player:
    def __init__(self, page, lang):
        self.page, self.lang = page, lang
        self.f = page.frame_locator("#app")

    def w(self, hi, en): return hi if self.lang == "hi" else en
    def photo(self, name): return str(HERE / "photos" / name)
    def pause(self, ms): self.page.wait_for_timeout(ms)
    def key(self, k): self.page.keyboard.press(k)
    def gone(self, css): self.f.locator(css).first.wait_for(state="detached", timeout=15000)

    def role(self, role, name, exact=False): return self.f.get_by_role(role, name=name, exact=exact).first
    def text(self, t): return self.f.get_by_text(t).first
    def listen(self, n=0): return self.f.get_by_role("button", name=self.w("सुनें", "Listen"), exact=True).nth(n)
    def guide(self): return self.role("button", self.w("वीडियो गाइड देखें", "Watch the video guide"))
    def card(self, t): return self.f.locator(".MuiCard-root", has_text=t).first
    def months(self): return self.f.locator("main .MuiCard-root").first.locator("xpath=.//*[contains(@class,'MuiCardContent')]/*[2]")
    def post(self): return self.f.locator("li.MuiListItem-root", has_text=self.w("21 दिन बाद", "21 days after")).first

    def show(self, loc, scroll=True):
        loc.wait_for(state="visible", timeout=10000)
        if scroll:
            loc.evaluate("e => e.scrollIntoView({behavior: 'smooth', block: e.getBoundingClientRect().height > innerHeight * .7 ? 'start' : 'center'})")
            self.settle(loc)
        b = loc.bounding_box()
        x, y = max(3, b["x"] - 6), max(3, b["y"] - 6)
        w, h = min(W - 3, b["x"] + b["width"] + 6) - x, min(H - CAPTION - 4, b["y"] + b["height"] + 6) - y
        if w < 12 or h < 12:
            raise RuntimeError(f"not on screen: {loc} {b}")
        self.page.evaluate("([x,y,w,h]) => Object.assign(ring.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px',opacity:1})", [x, y, w, h])
        return b

    def settle(self, loc):
        last = None
        for _ in range(30):
            self.pause(90)
            y = loc.bounding_box()["y"]
            if last is not None and abs(y - last) < 0.5:
                return
            last = y

    def clear(self): self.page.evaluate("ring.style.opacity=0")

    def tap(self, loc):
        b = self.show(loc)
        self.pause(650)
        self.page.evaluate("([x,y]) => Object.assign(dot.style,{left:x+'px',top:y+'px',opacity:1,transform:'scale(1)'})", [b["x"] + b["width"] / 2, b["y"] + b["height"] / 2])
        self.pause(260)
        loc.click()
        self.page.evaluate("dot.style.opacity=0;dot.style.transform='scale(1.5)'")
        self.clear()
        self.pause(350)

    def type(self, loc, text):
        self.show(loc)
        loc.click()
        loc.press_sequentially(text, delay=45)

    def fill(self, loc, value):
        self.show(loc)
        self.pause(400)
        loc.fill(value)

    def top(self):
        self.clear()
        self.f.locator("html").evaluate("e => e.ownerDocument.defaultView.scrollTo({top: 0, behavior: 'smooth'})")


def routes(ctx, page, lang, work, ip):
    ctx.route("**/api/v1/**", lambda r: r.continue_(url=API + r.request.url.split("/api/v1", 1)[1], headers={**r.request.headers, "x-demo-ip": ip}))
    weather = (work / "weather.json").read_text()
    ctx.route("https://api.open-meteo.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body=weather, headers={"Access-Control-Allow-Origin": "*"}))
    title = TITLES[page][lang == "en"]
    html = STAGE % {"W": W, "H": H, "app": H - CAPTION, "cap": CAPTION, "title": title, "brand": "अमीर किसान · वीडियो गाइड" if lang == "hi" else "Ameer Kisaan · Video guide"}
    ctx.route(f"{WEB}/__stage", lambda r: r.fulfill(status=200, content_type="text/html", body=html))
    if page == "assistant":
        def answer(r):
            time.sleep(0.9)
            r.fulfill(status=200, content_type="application/json", body=json.dumps(ai_reply(r.request.post_data_json["question"], lang)))
        ctx.route("**/api/v1/assistant/ask", answer)
    if page == "forum":  # the local forum is shared: show only this recording's farmers
        def feed(r):
            if r.request.method != "GET":
                return r.fallback()
            res = r.fetch(url=r.request.url.replace(WEB + "/api/v1", API))
            data = res.json()
            data["items"] = [p for p in data["items"] if bool(re.search("[\u0900-\u097f]", p["text"])) == (lang == "hi")][:2]
            r.fulfill(response=res, json=data)
        ctx.route(re.compile(r"/api/v1/forum/posts(\?.*)?$"), feed)


def record(job):
    page_key, lang, work, out = job
    work, out = Path(work), Path(out)
    name = f"{page_key}-{lang}"
    lengths = [0] * len(PAGES[page_key]) if DRY else json.loads((work / "voice" / name / "lengths.json").read_text())
    shots = work / "frames" / name
    shots.mkdir(parents=True, exist_ok=True)
    for old in shots.glob("*"):
        old.unlink()
    token, cookie, user, ip = farmer("Ramesh Mahto")
    seed(page_key, lang, token, user)
    frames, starts, problems = [], [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True, args=["--mute-audio"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=SCALE, locale="hi-IN" if lang == "hi" else "en-IN",
                                  timezone_id="Asia/Kolkata", color_scheme="light", has_touch=True)
        ctx.add_cookies([{"name": "ak_refresh", "value": cookie, "domain": "localhost", "path": "/api/v1/auth", "httpOnly": True, "sameSite": "Strict"}])
        prefs = {"district": "Ranchi"}
        ctx.add_init_script(f"localStorage.setItem('ak-lang','{lang}');localStorage.setItem('ak-preferences','{json.dumps(prefs)}');"
                            f"localStorage.setItem('ak-tutorials-seen','{json.dumps({user['id']: list(PAGES)})}');")
        routes(ctx, page_key, lang, work, ip)
        ctx.set_default_timeout(5000)
        page = ctx.new_page()
        page.goto(f"{WEB}/__stage", timeout=30000)
        page.evaluate("u => app.src = u", f"/app/{page_key}")
        p = Player(page, lang)
        p.f.locator("main").wait_for(timeout=60000)
        # The scrollbar and the dev server's own overlays are not part of the app on a phone.
        page.frames[1].add_style_tag(content="::-webkit-scrollbar{display:none} #webpack-dev-server-client-overlay{display:none}")
        page.wait_for_load_state("networkidle")
        cdp = ctx.new_cdp_session(page)

        def on_frame(e):
            f = shots / f"{len(frames):05d}.jpg"
            f.write_bytes(base64.b64decode(e["data"]))
            frames.append((e["metadata"]["timestamp"], f))
            cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
        cdp.on("Page.screencastFrame", on_frame)
        caption = lambda n: page.evaluate("t => cap.textContent = t", PAGES[page_key][n][lang == "en"])
        caption(0)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 90, "maxWidth": 720, "maxHeight": 1280, "everyNthFrame": 2})
        page.wait_for_timeout(500)
        for n, (_, _, action) in enumerate(PAGES[page_key]):
            caption(n)
            starts.append(time.time())
            if n == 0:
                page.wait_for_timeout(1900)
                page.evaluate("card.style.opacity=0")
            elif action:
                try:
                    action(p)
                except Exception as e:
                    page.screenshot(path=str(work / f"FAILED-{name}-{n}.png"))
                    problem = f"line {n}: {str(e)[:260]}"
                    if not DRY:
                        raise RuntimeError(problem) from None
                    problems.append(problem)
            page.wait_for_timeout(max(0, (starts[-1] + lengths[n] + 0.45 - time.time()) * 1000))
            page.screenshot(path=str(shots / f"line{n:02d}.png"))
            p.clear()
        page.wait_for_timeout(700)
        end = time.time()
        cdp.send("Page.stopScreencast")
        browser.close()
    if DRY:
        if problems:
            raise RuntimeError(" || ".join(problems))
        return f"{name}: ok"

    t0 = frames[0][0]
    lines = []
    for i, (t, f) in enumerate(frames):
        nxt = frames[i + 1][0] if i + 1 < len(frames) else end
        lines += [f"file '{f}'", f"duration {max(nxt - t, 0.001):.4f}"]
    (shots / "list.txt").write_text("\n".join(lines + [f"file '{frames[-1][1]}'"]))
    wavs, graph = [], []
    for n, s in enumerate(starts):
        wavs += ["-i", str(work / "voice" / name / f"{n}.wav")]
        graph.append(f"[{n + 1}:a]adelay={int(max(s - t0, 0) * 1000)}:all=1[a{n}]")
    graph.append("".join(f"[a{n}]" for n in range(len(starts))) + f"amix=inputs={len(starts)}:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=24000[a]")
    out.mkdir(parents=True, exist_ok=True)
    mp4 = out / f"{name}.mp4"
    run = lambda *a: subprocess.run([FFMPEG, "-y", "-loglevel", "error", *a], check=True)
    run("-f", "concat", "-safe", "0", "-i", str(shots / "list.txt"), *wavs, "-filter_complex", ";".join(graph) + ";[0:v]fps=15,scale=576:1024:flags=lanczos,format=yuv420p[v]",
        "-map", "[v]", "-map", "[a]", "-t", f"{end - t0:.2f}", "-c:v", "libx264", "-preset", "veryslow", "-crf", "29", "-g", "150", "-c:a", "aac", "-ac", "1", "-b:a", "40k", "-movflags", "+faststart", str(mp4))
    run("-i", str(frames[0][1]), "-vf", "scale=432:-2", "-frames:v", "1", "-q:v", "6", str(out / f"{name}.jpg"))
    return f"{name}: {end - t0:.0f}s, {mp4.stat().st_size / 1e6:.2f} MB, {len(frames)} frames"


def attempt(job):
    try:
        return True, record(job)
    except Exception as e:
        return False, f"FAILED {job[0]}-{job[1]}: {e}"


if __name__ == "__main__":
    work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    if not (work / "weather.json").exists():
        url = ("https://api.open-meteo.com/v1/forecast?latitude=23.344&longitude=85.31&timezone=Asia%2FKolkata&forecast_days=7"
               "&current=temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,wind_speed_10m,weather_code,is_day"
               "&hourly=temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,wind_speed_10m"
               "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,sunrise,sunset")
        (work / "weather.json").write_bytes(urllib.request.urlopen(url).read())
    names = [a for a in sys.argv[3:] if a != "--dry"] or [f"{k}-{l}" for k in PAGES for l in ("hi", "en")]
    jobs = [(*n.rsplit("-", 1), str(work), str(out)) for n in names]
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(attempt, jobs))
    print("\n".join(r for _, r in results))
    sys.exit(0 if all(ok for ok, _ in results) else 1)
