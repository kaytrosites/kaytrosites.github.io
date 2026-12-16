"""Generate TROSTsites demo pages from the Dobbs Roofing template's styles."""
import html, json, re, sys, pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
dobbs = (REPO / "demos/dobbs-roofing/index.html").read_text()
css = dobbs[dobbs.index("<style>") + 7 : dobbs.index("</style>")]
# make every hard-coded orange follow the per-business accent
for old, new in [
    ("--accent:#e2632a;", "--accent:ACCENT;--accent-ink:ACCINK;--accent-dk:color-mix(in srgb,var(--accent) 78%,#000);"),
    ("background:#ee7438", "background:color-mix(in srgb,var(--accent) 88%,#fff)"),
    ("background:#ea6d33", "background:color-mix(in srgb,var(--accent) 90%,#fff)"),
    ("color:#b8481a", "color:var(--accent-dk)"),
    ("color:#d4541c", "color:var(--accent-dk)"),
    ("rgba(226,99,42,.35)", "color-mix(in srgb,var(--accent) 35%,transparent)"),
    (".pill-solid{background:var(--accent);color:#fff}", ".pill-solid{background:var(--accent);color:var(--accent-ink)}"),
    (".svc.cta-card{background:var(--accent);color:#fff;", ".svc.cta-card{background:var(--accent);color:var(--accent-ink);"),
    (".svc.cta-card p{color:rgba(255,255,255,.85)}", ".svc.cta-card p{opacity:.85}"),
    ("background:var(--accent);color:#fff;padding:88px 72px", "background:var(--accent);color:var(--accent-ink);padding:88px 72px"),
    (".final-card h2{color:#fff;", ".final-card h2{color:inherit;"),
    ("color:rgba(255,255,255,.82)}", "opacity:.82}"),
]:
    assert old in css, old
    css = css.replace(old, new)
css += "\n.demo .fine{opacity:.7}\n.step:before{color:var(--accent-dk)}\n.big small{display:block;font-family:Inter,sans-serif;font-size:15px;letter-spacing:0;margin-top:14px;color:rgba(21,19,16,.6)}\n"
script = dobbs[dobbs.index('<script src="../../assets/vendor/gsap.min.js">') : dobbs.rindex("</script>") + 9]

ICONS = {
    "roof": '<path d="M3 12 12 4l9 8"/><path d="M5 10v10h14V10"/>',
    "slab": '<path d="M3 15l9-5 9 5-9 5z"/><path d="M3 15v3l9 5 9-5v-3"/>',
    "wall": '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 10h18M3 15h18M9 4v6M15 10v5M9 15v5"/>',
    "patch": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "drop": '<path d="M12 3s6 6.4 6 10.5A6 6 0 0 1 6 13.5C6 9.4 12 3 12 3z"/>',
    "texture": '<path d="M4 7c2-2 4 2 6 0s4 2 6 0 3 1 4 0M4 12c2-2 4 2 6 0s4 2 6 0 3 1 4 0M4 17c2-2 4 2 6 0s4 2 6 0 3 1 4 0"/>',
    "frame": '<path d="M5 3v18M19 3v18M5 7h14M5 12h14M5 17h14"/>',
    "fence": '<path d="M5 21V7l2-3 2 3v14M11 21V7l2-3 2 3v14M17 21V7l2-3 2 3v14M3 11h20M3 17h20"/>',
    "gate": '<rect x="3" y="6" width="18" height="15" rx="1"/><path d="M12 6v15M3 13.5h18"/><circle cx="14" cy="14" r=".8"/>',
    "pool": '<path d="M3 17c2 0 2 1.5 4.5 1.5S10 17 12 17s2 1.5 4.5 1.5S19 17 21 17"/><path d="M7 14V5a2 2 0 0 1 4 0M13 14V5a2 2 0 0 1 4 0M7 9h6"/>',
    "iron": '<path d="M5 21V8M10 21V8M15 21V8M20 21V8M3 11h19M3 18h19M5 8l-1-3M10 8l-1-3M15 8l-1-3M20 8l-1-3"/>',
    "tools": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "building": '<rect x="3" y="7" width="18" height="14" rx="1"/><path d="M8 7V3h8v4"/><path d="M3 12h18"/>',
}
PHONE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
MARKS = {
    "build": '<path d="M8 18 17 10l9 8" fill="none" stroke="ACCINK" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M11 17v8h12v-8" fill="none" stroke="ACCINK" stroke-width="2.2" stroke-linejoin="round"/>',
    "drywall": '<rect x="8" y="9" width="18" height="16" rx="1.5" fill="none" stroke="ACCINK" stroke-width="2.2"/><path d="M8 17h18M17 9v8" stroke="ACCINK" stroke-width="2.2"/>',
    "fence": '<path d="M10 26V13l2.5-3 2.5 3v13M19 26V13l2.5-3 2.5 3v13M8 16.5h18M8 22h18" fill="none" stroke="ACCINK" stroke-width="2.2" stroke-linejoin="round"/>',
}
e = html.escape


def tel(p):
    return "tel:+1" + re.sub(r"\D", "", p)


def page(b):
    acc, ink = b["accent"], b["accent_ink"]
    c = css.replace("ACCENT", acc).replace("ACCINK", ink)
    mark = MARKS.get(b["kind"], MARKS["build"]).replace("ACCINK", ink)
    lines = "".join(
        f'<span class="line"><span{" class=\"soft\"" if i == 1 else ""}>{e(t)}</span></span>' for i, t in enumerate(b["headline"])
    )
    strip = "".join(f"<li><b>{e(v)}</b><small>{e(k)}</small></li>" for v, k in b["facts"])
    svcs = "".join(
        f'<article class="svc reveal"><span class="n">0{i+1}</span><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(ic, ICONS["tools"])}</svg><h3>{e(t)}</h3><p>{e(d)}</p></article>'
        for i, (ic, t, d) in enumerate(b["services"])
    )
    steps = "".join(f'<div class="step reveal"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in b["steps"])
    towns = "".join(f"<li>{e(t)}</li>" for t in b["towns"])
    P, T = b["phone"], tel(b["phone"])
    name = b["name"]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{e(name)} · Sample design by TROSTsites</title>
<meta name="description" content="A sample website design for {e(name)}, made by TROSTsites. Not affiliated with {e(name)}.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="../../assets/vendor/lenis.css">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{c}</style>
</head>
<body>
<div class="demo">Sample design by <a href="https://kaytrosites.github.io/">TROSTsites</a> for {e(name.rstrip("."))}. Not affiliated with or published by {e(b["short"])}. <span class="fine">Details shown are examples to confirm.</span></div>

<header class="hero">
  <div class="ghost" aria-hidden="true">{e(b["ghost"])}</div>
  <svg class="roofs" viewBox="0 0 1440 400" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 330 L1440 330"/><path d="M0 370 L1440 370"/>
    {"".join(f'<path d="M{x} 400 L{x} {300 - (x % 7) * 12}"/>' for x in range(40, 1440, 90))}
    <path class="lit" d="M1060 400 L1060 250 L1440 250"/>
  </svg>
  <nav>
    <a class="mark" href="#" aria-label="{e(name)}">
      <svg viewBox="0 0 34 34" aria-hidden="true"><rect width="34" height="34" rx="9" fill="{acc}"/><g transform="translate(-0 -0)">{mark}</g></svg>
      {e(b["short"])}
    </a>
    <div class="navlinks"><a href="#services">Services</a><a href="#process">How it works</a><a href="#reviews">Reviews</a><a href="#area">Service area</a></div>
    <a class="pill pill-solid" href="{T}">Call for a quote</a>
  </nav>
  <div class="hero-body">
    <div>
      <div class="eyebrow">{e(b["eyebrow"])}</div>
      <h1>{lines}</h1>
    </div>
    <div class="side">
      <p>{e(b["lede"])}</p>
      <div class="ctas">
        <a class="pill pill-solid" href="{T}">{PHONE_SVG}{e(P)}</a>
        <a class="pill pill-ghost" href="mailto:{e(b["email"])}">Email us</a>
      </div>
      <div class="rate">{e(b["trust"])}</div>
    </div>
  </div>
</header>

<div class="strip"><ul>{strip}</ul></div>

<main>
<section id="services">
  <div class="wrap">
    <div class="label reveal">What we do</div>
    <h2 class="reveal">{e(b["svc_title"])}</h2>
    <p class="lede reveal">{e(b["svc_lede"])}</p>
    <div class="services">{svcs}
      <a class="svc cta-card reveal" href="{T}"><h3>{b["cta_card"]}</h3><p>{e(P)} →</p></a>
    </div>
  </div>
</section>

<div class="sheet">
<section id="process">
  <div class="wrap">
    <div class="label reveal">How it works</div>
    <h2 class="reveal">Three steps. No runaround.</h2>
    <div class="steps">{steps}</div>
    <div class="proof" id="reviews">
      <div class="reveal"><div class="big">{e(b["big"])}<small>{e(b["big_label"])}</small></div></div>
      <blockquote class="reveal">“Your best customer reviews go right here, so the next homeowner reads them before they call anyone else.”
        <footer>Placeholder. Your real customer reviews would appear in this spot.</footer>
      </blockquote>
    </div>
  </div>
</section>
</div>

<section id="area">
  <div class="wrap area">
    <div>
      <div class="label reveal">Service area</div>
      <h2 class="reveal">{e(b["area_title"])}</h2>
      <p class="lede reveal">{e(b["area_lede"])}</p>
    </div>
    <ul class="towns reveal">{towns}</ul>
  </div>
</section>

<section class="final">
  <div class="wrap">
    <div class="final-card reveal">
      <h2>{e(b["final"])}</h2>
      <div><a class="phone" href="{T}">{e(P)}</a><small>Call or email {e(b["short"])}: {e(b["email"])}</small></div>
    </div>
  </div>
</section>
</main>

<footer class="site">
  <div class="wrap">
    <span>{e(b["footer"])}</span>
    <span>Sample design by <a href="https://kaytrosites.github.io/" style="text-decoration:underline">TROSTsites</a> · trostsites@gmail.com</span>
  </div>
</footer>
<div class="grain" aria-hidden="true"></div>
{script}
</body>
</html>
"""


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    for b in data:
        out = REPO / "demos" / b["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(b))
        print("wrote", out)
