#!/usr/bin/env python3
"""Génère le site « Le Brief IA » à partir des fichiers editions/AAAA-MM-JJ.json.

Produit :
  index.html                 -> la dernière édition
  archives/index.html        -> la liste de toutes les éditions
  archives/AAAA-MM-JJ.html   -> chaque édition, en page permanente

Aucune dépendance : Python 3.8+ suffit.  Usage : python3 build.py
"""
import html
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDITIONS = ROOT / "editions"
ARCHIVES = ROOT / "archives"
SITE_NAME = "Le Brief IA"

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]

CSS = """
:root{
  --bg:#f6f7fb; --bg2:#eef0f6; --card:#ffffff; --card2:#f4f5fa; --ink:#141a2e; --muted:#5d6680;
  --line:#e2e5ef; --accent:#4f46e5; --accent-ink:#ffffff;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  --sans:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --head:"Space Grotesk","Inter",system-ui,sans-serif;
  --title:"Fraunces",Georgia,"Times New Roman",serif;
  color-scheme:light;
}
/* Couleur par thème */
.t-modeles-produits{--c:#4f46e5;--g1:#4338ca;--g2:#7c3aed}
.t-recherche-science{--c:#0d9488;--g1:#0f766e;--g2:#0891b2}
.t-business-marche{--c:#d97706;--g1:#c2410c;--g2:#f59e0b}
.t-regulation-societe{--c:#e11d48;--g1:#be123c;--g2:#f43f5e}

*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:1080px;margin:0 auto;padding:0 22px}
.kick{font-family:var(--mono);font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase}
.dot{display:inline-block;width:8px;height:8px;border-radius:2px;background:var(--c,var(--accent));margin-right:8px;vertical-align:1px}

/* En-tête centré */
.mast{text-align:center;padding:30px 0 22px;background:var(--card);border-bottom:1px solid var(--line)}
.mast .kick{color:var(--muted);letter-spacing:.24em}
.logo{display:inline-block;margin:10px 0 8px;font-family:var(--title);font-weight:800;font-size:clamp(46px,8vw,78px);
  line-height:1;letter-spacing:-.025em;text-decoration:none;font-variation-settings:"opsz" 144}
.logo span{font-family:var(--head);font-weight:700;font-size:.42em;vertical-align:.62em;margin-left:.18em;
  background:var(--accent);color:var(--accent-ink);padding:.1em .32em;border-radius:.28em;letter-spacing:0}
.tagline{font-family:var(--title);font-style:italic;font-size:17px;color:var(--muted)}
.rule{width:64px;height:3px;background:var(--accent);border-radius:3px;margin:16px auto 0}
/* Menu des thèmes */
.top{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 90%,transparent);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.top nav{display:flex;justify-content:center;gap:4px;padding:10px 0;overflow-x:auto;scrollbar-width:none}
@media (max-width:820px){ .top nav{justify-content:flex-start} }
.top nav a{flex:none;text-decoration:none;font-size:13px;font-weight:500;padding:6px 11px;border-radius:8px;color:var(--muted)}
.top nav a:hover{background:var(--card);color:var(--ink)}
.top nav a.btn{background:var(--ink);color:var(--bg);font-weight:600}

/* Titre du jour */
.hero{padding:34px 0 10px;text-align:center}
.hero .kick{color:var(--accent)}
.hero h1{font-family:var(--head);font-weight:700;font-size:clamp(26px,4vw,40px);line-height:1.15;
  letter-spacing:-.02em;margin:10px auto 0;max-width:900px}
.hero .meta{margin-top:12px;color:var(--muted);font-size:14px}
.hero .meta a{color:var(--accent);text-decoration:none}

/* En-têtes de bloc */
.blk{margin-top:38px}
.blk-h{display:flex;align-items:center;justify-content:space-between;margin:0 0 14px}
.blk-h h2{font-family:var(--head);font-size:24px;margin:0;letter-spacing:-.01em;display:flex;align-items:center}
.blk-h .kick{color:var(--muted)}

/* L'essentiel : liste à filets */
.ess{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.ess li{display:flex;gap:14px;align-items:baseline;padding:12px 14px;border-bottom:1px solid var(--line);
  border-left:3px solid var(--accent);background:var(--card)}
.ess li b{font-family:var(--mono);color:var(--accent);font-size:13px}

/* À la une : grands encadrés colorés */
.une-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:720px){ .une-grid{grid-template-columns:1fr} }
.une{box-shadow:0 12px 30px -12px var(--g1);position:relative;border-radius:18px;padding:26px 26px 22px;color:#fff;overflow:hidden;
  background:linear-gradient(135deg,var(--g1),var(--g2));display:flex;flex-direction:column;min-height:240px}
.une::after{content:"";position:absolute;right:-60px;top:-60px;width:200px;height:200px;border-radius:50%;
  background:rgba(255,255,255,.08)}
.une .kick{color:rgba(255,255,255,.85)}
.une h3{font-family:var(--head);font-size:clamp(20px,2.4vw,26px);line-height:1.2;margin:12px 0 10px;letter-spacing:-.01em}
.une h3 a{text-decoration:none}
.une h3 a:hover{text-decoration:underline}
.une p{margin:0 0 12px;color:rgba(255,255,255,.88);font-size:15px}
.une .why{font-size:14px;background:rgba(0,0,0,.2);border-radius:10px;padding:10px 12px}
.une .src{margin-top:auto;padding-top:12px;font-family:var(--mono);font-size:12px}
.une .src a{color:#fff;text-decoration:none;font-weight:600}
.une-grid .une:first-child:nth-last-child(odd){grid-column:1/-1}
.une-grid .une:first-child:nth-last-child(odd) h3{font-size:clamp(22px,3vw,30px)}

/* Sections : grille de cartes */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}
.card{box-shadow:0 1px 2px rgba(20,26,46,.04);background:var(--card);border:1px solid var(--line);border-left:3px solid var(--c);border-radius:12px;
  padding:18px 20px;display:flex;flex-direction:column;transition:transform .15s ease,border-color .15s ease}
.card:hover{transform:translateY(-2px);border-color:var(--c);box-shadow:0 10px 24px rgba(20,26,46,.08)}
.card .kick{color:var(--c)}
.card h3{font-family:var(--head);font-size:19px;line-height:1.25;margin:8px 0 8px}
.card h3 a{text-decoration:none}
.card h3 a:hover{color:var(--c)}
.card p{margin:0 0 10px;font-size:15px}
.card .why{font-size:14px;color:var(--muted);background:var(--card2);border-radius:8px;padding:9px 11px}
.card .why b,.une .why b{color:inherit;font-weight:700}
.card .src{margin-top:auto;padding-top:8px;font-family:var(--mono);font-size:11.5px;color:var(--muted)}
.card .src a{color:var(--c);text-decoration:none}
.card .lvl{margin-left:auto;color:var(--c);font-size:15px;line-height:1}

/* Archives */
.arch{list-style:none;padding:0;margin:26px 0;display:grid;gap:12px}
.arch a{display:grid;grid-template-columns:200px 1fr auto;gap:16px;padding:18px 20px;text-decoration:none;
  align-items:baseline;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:12px}
.arch a:hover{border-color:var(--accent)}
.arch .d{font-family:var(--mono);color:var(--accent);font-size:12px;text-transform:uppercase}
.arch .t{font-family:var(--head);font-size:19px;line-height:1.3}
.arch .n{font-family:var(--mono);font-size:12px;color:var(--muted);white-space:nowrap}
@media (max-width:640px){ .arch a{grid-template-columns:1fr} }


/* Icônes & logos */
.ico{width:20px;height:20px;flex:none}
.blk-h h2 .ico{width:26px;height:26px;color:var(--c,var(--accent));margin-right:10px;padding:4px;
  background:color-mix(in srgb,var(--c,var(--accent)) 12%,transparent);border-radius:8px;box-sizing:content-box}
.top nav a .ico{width:15px;height:15px;vertical-align:-3px;margin-right:5px}
.une .big{position:absolute;right:18px;top:18px;width:84px;height:84px;color:rgba(255,255,255,.22);stroke-width:1.5}
.une h3{padding-right:90px}
.who{display:flex;align-items:center;gap:10px;min-width:0}
.logo-src{width:28px;height:28px;border-radius:8px;background:#fff;padding:3px;flex:none;
  box-shadow:0 0 0 1px var(--line)}
.une .logo-src{box-shadow:none}
.who .kick{overflow:hidden;text-overflow:ellipsis}
footer{margin:56px 0 0;padding:24px 0 44px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}
footer a{color:var(--accent)}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,800;1,9..144,400&family=Space+Grotesk:wght@500;600;700'
         '&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">')

# Icônes de thème (SVG maison, trait 2 px)
ICONS = {
    "modeles-produits": '<path d="M9 3v2M15 3v2M9 19v2M15 19v2M3 9h2M3 15h2M19 9h2M19 15h2"/><rect x="5" y="5" width="14" height="14" rx="3"/><rect x="9" y="9" width="6" height="6" rx="1"/>',
    "recherche-science": '<path d="M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3"/><path d="M7 15h10"/>',
    "business-marche": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-7"/><path d="M15 7h5v5"/>',
    "regulation-societe": '<path d="M12 3v18M7 21h10M5 7h14"/><path d="M5 7l-3 7a3.5 3.5 0 0 0 6 0zM19 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
}


def icon(theme, cls="ico"):
    body = ICONS.get(slug(theme), '<circle cx="12" cy="12" r="8"/>')
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


def logo(a):
    from urllib.parse import urlparse
    dom = a.get("logo") or urlparse(a["url"]).netloc
    dom = dom.replace("www.", "")
    return (f'<img class="logo-src" src="https://www.google.com/s2/favicons?domain={e(dom)}&amp;sz=64" '
            f'alt="" width="28" height="28" loading="lazy">')


def e(text):
    return html.escape(str(text), quote=True)


def date_longue(iso):
    d = date.fromisoformat(iso)
    return f"{JOURS[d.weekday()].capitalize()} {d.day} {MOIS[d.month - 1]} {d.year}"


def slug(text):
    import re, unicodedata
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def page(title, body, desc=""):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{FONTS}
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""


def topbar(prefix, sections=None):
    links = "".join(f'<a href="#{slug(s["theme"])}">{icon(s["theme"])}{e(s["theme"])}</a>' for s in (sections or []))
    return f"""<header class="mast"><div class="wrap">
  <div class="kick">Veille quotidienne · Intelligence artificielle</div>
  <a class="logo" href="{prefix}index.html">Le Brief<span>IA</span></a>
  <div class="tagline">L'actualité de l'IA en 5 minutes, chaque matin</div>
  <div class="rule"></div>
</div></header>
<div class="top"><div class="wrap"><nav>{links}<a class="btn" href="{prefix}archives/index.html">Archives</a></nav></div></div>"""


def footer(prefix):
    return f"""<footer>
  Revue générée automatiquement chaque matin par un agent Claude Code.
  Les résumés sont des reformulations ; lisez les sources pour le détail.<br>
  <a href="{prefix}archives/index.html">Toutes les éditions</a>
</footer>"""


def kicker(a, theme):
    return f'<div class="kick">{e(theme)} / {e(a["source"])}</div>'


def render_edition(ed, numero, prefix):
    sections = ed["sections"]
    nb = sum(len(s["articles"]) for s in sections)
    out = [topbar(prefix, sections), '<main class="wrap">']
    out.append(f"""<div class="hero">
  <div class="kick"><span class="dot"></span>Édition n°{numero} · {e(date_longue(ed["date"]))}</div>
  <h1>{e(ed["titre"])}</h1>
  <div class="meta">{nb} sujets · <a href="{prefix}archives/index.html">toutes les éditions →</a></div>
</div>""")
    if ed.get("essentiel"):
        items = "".join(f"<li><b>0{i}</b><span>{e(x)}</span></li>" for i, x in enumerate(ed["essentiel"], 1))
        out.append(f'<section class="blk"><div class="blk-h"><h2><span class="dot"></span>L\'essentiel</h2>'
                   f'<span class="kick">{len(ed["essentiel"])} points</span></div><ol class="ess">{items}</ol></section>')
    unes = [(s["theme"], a) for s in sections for a in s["articles"] if int(a.get("importance", 1)) >= 3]
    if unes:
        cards = "".join(f"""<article class="une t-{slug(t)}">
  {icon(t, "big")}
  <div class="who">{logo(a)}{kicker(a, t)}</div>
  <h3><a href="{e(a['url'])}" target="_blank" rel="noopener">{e(a['titre'])}</a></h3>
  <p>{e(a['resume'])}</p>
  <p class="why"><b>Pourquoi ça compte.</b> {e(a['pourquoi'])}</p>
  <div class="src"><a href="{e(a['url'])}" target="_blank" rel="noopener">Lire la source →</a></div>
</article>""" for t, a in unes)
        out.append(f'<section class="blk"><div class="blk-h"><h2><span class="dot"></span>À la une</h2>'
                   f'<span class="kick">{len(unes)} sujets</span></div><div class="une-grid">{cards}</div></section>')
    for s in sections:
        arts = sorted((a for a in s["articles"] if int(a.get("importance", 1)) < 3),
                      key=lambda a: -int(a.get("importance", 1)))
        if not arts:
            continue
        t = s["theme"]
        cards = "".join(f"""<article class="card">
  <div class="who">{logo(a)}<div class="kick">{e(a['source'])}</div>{'<span class="lvl" title="Sujet important">★</span>' if int(a.get('importance', 1)) == 2 else ''}</div>
  <h3><a href="{e(a['url'])}" target="_blank" rel="noopener">{e(a['titre'])}</a></h3>
  <p>{e(a['resume'])}</p>
  <p class="why"><b>Pourquoi ça compte.</b> {e(a['pourquoi'])}</p>
  <div class="src"><a href="{e(a['url'])}" target="_blank" rel="noopener">Lire la source →</a></div>
</article>""" for a in arts)
        out.append(f'<section class="blk t-{slug(t)}" id="{slug(t)}"><div class="blk-h"><h2>{icon(t)}{e(t)}</h2>'
                   f'<span class="kick">{len(s["articles"])} sujet{"s" if len(s["articles"]) > 1 else ""}</span></div>'
                   f'<div class="grid">{cards}</div></section>')
    out.append(footer(prefix))
    out.append("</main>")
    return page(f"{SITE_NAME} · {date_longue(ed['date'])}", "\n".join(out), ed["titre"])


def render_archives(eds):
    rows = []
    for numero, ed in reversed(list(enumerate(eds, 1))):
        nb = sum(len(s["articles"]) for s in ed["sections"])
        rows.append(f'<li><a href="{ed["date"]}.html"><span class="d">N°{numero} · {e(date_longue(ed["date"]))}</span>'
                    f'<span class="t">{e(ed["titre"])}</span><span class="n">{nb} sujets</span></a></li>')
    body = (topbar("../") + '<main class="wrap"><div class="hero"><div class="kick"><span class="dot"></span>Archives</div>'
            '<h1>Toutes les éditions</h1></div>' + f'<ul class="arch">{"".join(rows)}</ul>' + footer("../") + "</main>")
    return page(f"{SITE_NAME} · Archives", body, "Toutes les éditions du Brief IA")


def validate(ed, path):
    for key in ("date", "titre", "sections"):
        if key not in ed:
            sys.exit(f"{path.name} : champ « {key} » manquant")
    date.fromisoformat(ed["date"])
    for s in ed["sections"]:
        for a in s["articles"]:
            for key in ("titre", "resume", "pourquoi", "source", "url"):
                if not a.get(key):
                    sys.exit(f"{path.name} : article « {a.get('titre', '?')} » sans « {key} »")
            if not a["url"].startswith(("http://", "https://")):
                sys.exit(f"{path.name} : URL invalide pour « {a['titre']} »")


def main():
    files = sorted(EDITIONS.glob("*.json"))
    if not files:
        sys.exit("Aucune édition dans editions/")
    eds = []
    for f in files:
        ed = json.loads(f.read_text(encoding="utf-8"))
        validate(ed, f)
        eds.append(ed)
    eds.sort(key=lambda x: x["date"])
    ARCHIVES.mkdir(exist_ok=True)
    for numero, ed in enumerate(eds, 1):
        (ARCHIVES / f"{ed['date']}.html").write_text(render_edition(ed, numero, "../"), encoding="utf-8")
    (ROOT / "index.html").write_text(render_edition(eds[-1], len(eds), ""), encoding="utf-8")
    (ARCHIVES / "index.html").write_text(render_archives(eds), encoding="utf-8")
    print(f"OK : {len(eds)} édition(s), dernière du {eds[-1]['date']}")


if __name__ == "__main__":
    main()
