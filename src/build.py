#!/usr/bin/env python3
"""Build the static site into docs/ from src/config.json (all copy lives in the config)."""
import json, html, os, shutil, glob, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT/"src", ROOT/"docs"
C = json.load(open(SRC/"config.json"))
B, I, O = C["brand"], C["industry"], C["offer"]
e = html.escape
BASE = "/" + B["baseUrl"].rstrip("/").split("/")[-1] if B["baseUrl"].count("/") > 2 else ""

def page(title, desc, body, path, noindex=False, extra_head=""):
    robots = '<meta name="robots" content="noindex,nofollow">' if noindex else '<meta name="robots" content="index,follow">'
    canon = "" if noindex else f'<link rel="canonical" href="{B["baseUrl"]}{path}">'
    return f"""<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
{robots}{canon}
<link rel="stylesheet" href="{BASE}/assets/style.css">{extra_head}
</head><body>
{body}
</body></html>
"""

def header():
    return f"""<header class="site"><div class="wrap">
<a class="logo" href="{BASE}/">{e(B["name"])} <span class="badge">{e(B["workingNameNote"])}</span></a>
<nav class="top" aria-label="Main"><a href="{BASE}/#plans">Plans</a><a href="{BASE}/#how">How it works</a><a href="{BASE}/#faq">FAQ</a><a href="{BASE}/audit/">Free audit</a></nav>
</div></header>"""

def footer():
    contact = (f'<span>Contact: <a href="mailto:{e(B["contactEmail"])}">{e(B["contactEmail"])}</a></span>' if B["contactEmail"]
               else '<span>Not taking enquiries through this site yet.</span>')
    return f"""<footer class="site"><div class="wrap">
<span>{e(B["name"])} is a working name. &copy; {e(B["year"])}</span>{contact}
<span>No tracking or cookies on this site.</span></div></footer>"""

def tiers():
    out = []
    for t in O["tiers"]:
        pts = "".join(f"<li>{e(p)}</li>" for p in t["points"])
        tag = '<span class="tag">Most popular</span>' if t.get("featured") else ""
        out.append(f"""<div class="card{' featured' if t.get('featured') else ''}">{tag}<h3>{e(t['name'])}</h3>
<div class="price">{e(O['currency'])}{e(t['price'])}<small> / month</small></div><ul class="ticks">{pts}</ul></div>""")
    return "".join(out)

def landing():
    faq = "".join(f"<details><summary>{e(f['q'])}</summary><p>{e(f['a'])}</p></details>" for f in C["faq"])
    body = f"""{header()}
<main>
<div class="wrap hero">
<h1>Never lose {e(I['urgentExample'])} again.</h1>
<p class="lead">{e(B['tagline'])} For {e(I['tradePeople'])} in {e(I['cities'])}: a fast mobile site, plus an AI answerer that picks up when you're {e(I['onTheJobExample'])}. {e(O['currency'])}{e(O['headlinePrice'])} a month, month to month. {e(O['founding'])}</p>
<div class="btns"><a class="btn primary" href="#plans">See the plans</a><a class="btn ghost" href="{BASE}/audit/">Run the free website audit</a></div>
</div>
<section id="what"><div class="wrap">
<h2>What you get</h2>
<p class="sub">Three things that work together, set up and looked after for you.</p>
<div class="grid">
<div class="card"><h3>A website built for phones</h3><p>Your services, your service area and a tap-to-call button on every page, written so search engines and AI assistants can tell what you do and where.</p></div>
<div class="card"><h3>An AI phone answerer</h3><p>When you can't pick up, it answers, says it's a virtual assistant, takes the caller's name, address and problem, and texts you the details.</p></div>
<div class="card"><h3>Follow-ups that run themselves</h3><p>Missed callers get a text back, and finished {e(I['jobWord'])}s get a polite review request.</p></div>
</div></div></section>
<section id="plans"><div class="wrap">
<h2>Plans</h2>
<p class="sub">{e(O['taxNote'])} {e(O['founding'])} After that, setup is {e(O['currency'])}{e(O['setupAfterFounding'])}.</p>
<div class="grid">{tiers()}</div>
</div></section>
<section id="how"><div class="wrap">
<h2>How it works</h2>
<ol class="steps">
<li><strong>We build a sample first</strong>A draft of your new site from the facts you already publish: your name, services, area and phone.</li>
<li><strong>You look it over</strong>Keep it, change it, or say no. No cost to look.</li>
<li><strong>We set it live</strong>Your domain, your phone forwarding, your answerer greeting and what counts as urgent.</li>
<li><strong>You get a monthly summary</strong>Calls answered, messages taken and changes made. Cancel any month.</li>
</ol></div></section>
<section id="faq"><div class="wrap"><h2>Questions</h2>{faq}</div></section>
</main>
{footer()}"""
    return page(f"{B['name']}: websites and an AI phone answerer for {I['tradePeopleShort']}",
                f"A mobile website and an AI phone answerer for {I['tradePeople']} in {I['cities']}. {O['currency']}{O['headlinePrice']} a month, month to month.",
                body, "/")

def audit():
    body = f"""{header()}
<main><div class="wrap hero">
<h1>Is your website showing up in Google and AI search?</h1>
<p class="lead">A free check of the basics that help search engines and AI assistants find and recommend a local business. Enter your website address.</p>
<div class="audit-form"><label for="audit-url" class="note" style="flex-basis:100%">Website address</label>
<input id="audit-url" type="url" inputmode="url" autocomplete="url" placeholder="yourbusiness.ca">
<button id="audit-go" class="btn primary" type="button">Check my site</button></div>
<p class="note">Nothing is stored. The automatic part sends your address to Google PageSpeed Insights to test it.</p>
</div>
<section id="audit-out" hidden><div class="wrap">
<div class="card"><h2>Automatic test</h2><div id="auto"></div></div>
<div class="card result"><h2>Your checklist</h2><p id="score" class="note"></p><div id="self"></div></div>
<div class="card result"><h2>Check it yourself with Google's free tools</h2><p id="links"></p></div>
</div></section>
<section><div class="wrap"><div class="card">
<h2>What this tool checks, and what it can't</h2>
<ul class="ticks">
<li>Automatically, through Google PageSpeed Insights: mobile speed, a mobile viewport, a page title, a search description and HTTPS.</li>
<li>With you, as a checklist: a tap-to-call button, local business schema, visible reviews, a matching Google Business Profile, and service and city pages.</li>
<li>It can't read your page's code directly. Browsers block one website from reading another, and we don't route your address through a third-party proxy.</li>
<li>It doesn't check your rankings and doesn't ask ChatGPT or any other AI assistant about you. It checks the signals they rely on.</li>
<li>Google's free testing service has a daily limit, so the automatic part sometimes can't run. The checklist and links always work.</li>
</ul></div></div></section>
</main>
{footer()}
<script>window.AUDIT_CONFIG={{psiKey:{json.dumps(C.get('psiKey',''))}}};</script>
<script src="{BASE}/assets/audit.js"></script>"""
    return page("Free website audit: is your site showing up in Google and AI search?",
                "A free check of the basics that help search engines and AI assistants find a local business: speed, mobile, title, description, tap-to-call, schema and reviews.",
                body, "/audit/")

SAMPLE_ICONS = {
 "heat": '<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><path d="M24 4c3 8 12 12 12 24a12 12 0 0 1-24 0c0-6 3-9 6-12 0 5 2 8 5 8-2-7 0-14 1-20z" fill="#d9622b"/></svg>',
 "cool": '<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><g stroke="#2a7fb8" stroke-width="3.5" stroke-linecap="round"><path d="M24 4v40M6.7 14l34.6 20M6.7 34l34.6-20"/></g></svg>',
 "tool": '<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><path d="M30 6a10 10 0 0 0-9 14L6 35l7 7 15-15a10 10 0 0 0 14-9l-6 6-7-2-2-7z" fill="#4a5866"/></svg>',
 "clock": '<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><circle cx="24" cy="24" r="18" fill="none" stroke="#0b5d6b" stroke-width="4"/><path d="M24 13v12l8 5" stroke="#0b5d6b" stroke-width="4" fill="none" stroke-linecap="round"/></svg>',
 "water": '<svg viewBox="0 0 48 48" width="44" height="44" aria-hidden="true"><path d="M24 4C18 14 12 21 12 30a12 12 0 0 0 24 0c0-9-6-16-12-26z" fill="#2a9db8"/></svg>',
}

def sample(s):
    tel = s["phone_tel"]
    svc = "".join(f'<div class="card">{SAMPLE_ICONS.get(x.get("icon","tool"),"")}<h3>{e(x["name"])}</h3><p>{e(x["copy"])}</p></div>' for x in s["services"])
    areas = ", ".join(s["areas"])
    banner = f'<div class="banner" role="note"><div class="wrap">Sample concept made by {e(B["name"])} (working name). Not affiliated with or endorsed by {e(s["name"])}. Not their live website.</div></div>'
    css = """<style>.s-hero{background:linear-gradient(160deg,#0b3d4a,#0b5d6b);color:#fff;padding:48px 0}.s-hero h1{color:#fff;font-size:clamp(28px,5vw,44px);margin:0 0 12px;line-height:1.15}.s-hero p{color:#dcecef;font-size:19px;max-width:640px;margin:0 0 22px}.s-hero .btn.primary{background:#fff;color:#0b3d4a;border-color:#fff}.s-hero .btn.ghost{color:#fff;border-color:#fff}.callbar{position:sticky;bottom:0;background:#0b5d6b;padding:10px 0;text-align:center}.callbar a{color:#fff;font-weight:700;text-decoration:none;font-size:18px}.wm{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-28deg);font-size:clamp(40px,9vw,110px);font-weight:800;color:rgba(217,98,43,.13);white-space:nowrap;letter-spacing:.06em;z-index:5;pointer-events:none;user-select:none}@media(min-width:700px){.callbar{display:none}}</style>"""
    body = f"""{banner}<div class="wm" aria-hidden="true">SAMPLE CONCEPT</div>
<header class="site"><div class="wrap"><span class="logo">{e(s['name'])}</span><nav class="top" aria-label="Sample"><a href="#services">Services</a><a href="#area">Service area</a><a href="tel:{e(tel)}">{e(s['phone_display'])}</a></nav></div></header>
<main>
<div class="s-hero"><div class="wrap">
<p style="margin:0 0 10px"><span class="badge">Sample concept</span></p><h1>{e(s['headline'])}</h1><p>{e(s['subhead'])}</p>
<div class="btns"><a class="btn primary" href="tel:{e(tel)}">Call {e(s['phone_display'])}</a><a class="btn ghost" href="#services">See services</a></div>
</div></div>
<section id="services"><div class="wrap"><h2>Services</h2><p class="sub">{e(s['services_intro'])}</p><div class="grid">{svc}</div></div></section>
<section id="answer"><div class="wrap"><div class="card"><h2>Calls answered, even mid-job</h2><p>{e(s['answer_copy'])}</p></div></div></section>
<section id="area"><div class="wrap"><h2>Service area</h2><p class="sub">{e(areas)}.</p></div></section>
<section><div class="wrap"><div class="card"><h2>How booking works</h2><ol class="steps"><li><strong>Call or text</strong>Tell us what the system is doing.</li><li><strong>We confirm a time</strong>You get a text with the visit window.</li><li><strong>We fix it</strong>You approve the price before work starts.</li></ol></div></div></section>
</main>
<div class="callbar"><a href="tel:{e(tel)}">Call {e(s['phone_display'])}</a></div>
<footer class="site"><div class="wrap"><span>Sample concept by {e(B['name'])} (working name). All copy and images are original placeholders; business facts are from {e(s['name'])}'s public website, checked {e(s['checked'])}.</span></div></footer>"""
    return page(f"Sample concept: {s['name']}", f"Sample concept website for {s['name']}. Not affiliated.", body, "", noindex=True, extra_head=css)

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT/"assets").mkdir(parents=True); (OUT/"audit").mkdir()
    shutil.copy(SRC/"style.css", OUT/"assets/style.css"); shutil.copy(SRC/"audit.js", OUT/"assets/audit.js")
    (OUT/"index.html").write_text(landing()); (OUT/"audit/index.html").write_text(audit())
    (OUT/".nojekyll").write_text("")
    (OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {B['baseUrl']}/sitemap.xml\n")
    (OUT/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{B["baseUrl"]}/</loc></url><url><loc>{B["baseUrl"]}/audit/</loc></url></urlset>\n')
    for f in sorted(glob.glob(str(SRC/"samples/*.json"))):
        s = json.load(open(f)); d = OUT/"s"/s["slug"]; d.mkdir(parents=True)
        (d/"index.html").write_text(sample(s))
    print("built", OUT)
if __name__ == "__main__": main()
