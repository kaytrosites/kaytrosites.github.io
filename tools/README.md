# Demo builder (TROSTsites)

`python3 tools/build_demos.py tools/<batch>.json` writes one demo per lead to `demos/<slug>/index.html`,
reusing the styles and GSAP/Lenis animation of `demos/dobbs-roofing/index.html`.

Each lead in the JSON needs the fields shown in `example-leads.json`:
slug, kind ("drywall", "fence", or anything else for a house mark), name, short, accent, accent_ink, ghost,
phone, email, eyebrow, headline (3 short lines that fit), lede, trust, facts (4), svc_title, svc_lede,
services (5, icon keys from ICONS), cta_card, steps (3), big, big_label, area_title, area_lede, towns,
final, footer.

Rules: only facts the business publishes itself; anything unverified stays generic. Every page keeps
the "Sample design by TROSTsites, not affiliated" banner and noindex. Check desktop and phone for
clipped headlines before publishing.
