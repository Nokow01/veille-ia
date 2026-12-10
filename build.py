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
  --paper:#f7f4ee; --card:#fffdf9; --ink:#1b1a17; --muted:#6b665c; --line:#e4ded2;
  --accent:#d9480f; --accent-soft:#fff0e6; --chip:#efe9dd;
}
@media (prefers-color-scheme:dark){
  :root{ --paper:#14130f; --card:#1d1b17; --ink:#f1ece2; --muted:#a39d90; --line:#34302a;
         --accent:#ff8a4c; --accent-soft:#2c1e15; --chip:#2a2722; }
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);
  font:17px/1.6 "Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:880px;margin:0 auto;padding:0 22px}
.serif{font-family:"Fraunces",Georgia,"Times New Roman",serif}

/* En-tête */
.mast{border-bottom:3px double var(--ink);padding:34px 0 18px;text-align:center}
.mast .kicker{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted)}
.mast h1{font-family:"Fraunces",Georgia,serif;font-weight:800;font-size:clamp(40px,8vw,72px);
  line-height:1;margin:8px 0 10px;letter-spacing:-.02em}
.mast h1 a{text-decoration:none}
.mast h1 span{color:var(--accent)}
.meta{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;
  font-size:13px;color:var(--muted);border-top:1px solid var(--line);padding-top:10px;margin-top:14px}
.meta a{text-decoration:none;border-bottom:1px solid var(--line)}
.meta a:hover{color:var(--accent);border-color:var(--accent)}

/* Titre du jour */
.headline{padding:34px 0 8px}
.headline h2{font-family:"Fraunces",Georgia,serif;font-weight:700;font-size:clamp(26px,4.4vw,38px);
  line-height:1.15;margin:0;letter-spacing:-.01em}

/* L'essentiel */
.essentiel{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--accent);
  border-radius:10px;padding:20px 24px;margin:22px 0 10px}
.essentiel h3{margin:0 0 10px;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--accent)}
.essentiel ol{margin:0;padding:0;list-style:none;counter-reset:e}
.essentiel li{counter-increment:e;position:relative;padding:8px 0 8px 40px;border-top:1px solid var(--line)}
.essentiel li:first-child{border-top:0}
.essentiel li::before{content:counter(e);position:absolute;left:0;top:7px;width:26px;height:26px;
  border-radius:50%;background:var(--accent);color:#fff;font-weight:700;font-size:14px;
  display:flex;align-items:center;justify-content:center}

/* Navigation */
nav.themes{position:sticky;top:0;z-index:5;background:var(--paper);padding:12px 0;
  border-bottom:1px solid var(--line);display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
nav.themes a{flex:none;text-decoration:none;font-size:14px;padding:6px 12px;border-radius:999px;
  background:var(--chip)}
nav.themes a:hover{background:var(--accent);color:#fff}

/* Sections & articles */
section{padding-top:26px;scroll-margin-top:60px}
section>h3{font-family:"Fraunces",Georgia,serif;font-size:24px;margin:0 0 14px;
  display:flex;align-items:baseline;gap:10px}
section>h3 small{font-family:"Inter",system-ui,sans-serif;font-size:13px;color:var(--muted);font-weight:500}
.grid{display:grid;gap:14px}
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px 20px;
  transition:transform .15s ease, box-shadow .15s ease}
article:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(0,0,0,.06)}
article.une{border-color:var(--accent);box-shadow:inset 4px 0 0 var(--accent)}
.tag{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;
  color:var(--accent);background:var(--accent-soft);padding:3px 8px;border-radius:4px;margin-bottom:8px}
article h4{font-family:"Fraunces",Georgia,serif;font-size:21px;line-height:1.25;margin:0 0 8px}
article h4 a{text-decoration:none}
article h4 a:hover{color:var(--accent)}
article p{margin:0 0 10px}
.why{font-size:15px;color:var(--muted);border-left:2px solid var(--line);padding-left:12px}
.why b{color:var(--ink)}
.src{font-size:13px;color:var(--muted);margin-top:8px}
.src a{color:var(--accent);text-decoration:none;font-weight:600}
.src a:hover{text-decoration:underline}

/* Archives */
.arch{list-style:none;padding:0;margin:26px 0}
.arch li{border-bottom:1px solid var(--line)}
.arch a{display:grid;grid-template-columns:170px 1fr auto;gap:14px;padding:16px 4px;text-decoration:none;align-items:baseline}
.arch a:hover{background:var(--card)}
.arch .d{color:var(--accent);font-weight:600;font-size:14px}
.arch .t{font-family:"Fraunces",Georgia,serif;font-size:19px;line-height:1.3}
.arch .n{font-size:13px;color:var(--muted);white-space:nowrap}
@media (max-width:640px){ .arch a{grid-template-columns:1fr} }

footer{margin:48px 0 0;padding:22px 0 40px;border-top:3px double var(--ink);
  font-size:13px;color:var(--muted);text-align:center}
footer a{color:var(--accent)}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800'
         '&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')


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
<div class="wrap">
{body}
</div>
</body>
</html>
"""


def masthead(prefix, numero=None, iso=None, nb=None):
    left = f"Édition n°{numero} · {date_longue(iso)}" if iso else "Toutes les éditions"
    right = f"{nb} sujets · <a href=\"{prefix}archives/index.html\">Archives</a>" if iso else \
        f"<a href=\"{prefix}index.html\">Dernière édition</a>"
    return f"""<header class="mast">
  <div class="kicker">Veille quotidienne · Intelligence artificielle</div>
  <h1><a href="{prefix}index.html">Le Brief <span>IA</span></a></h1>
  <div class="meta"><span>{left}</span><span>{right}</span></div>
</header>"""


def footer(prefix):
    return f"""<footer>
  Revue générée automatiquement chaque matin par un agent Claude Code.
  Les résumés sont des reformulations ; lisez les sources pour le détail.<br>
  <a href="{prefix}archives/index.html">Toutes les éditions</a>
</footer>"""


def render_edition(ed, numero, prefix):
    sections = ed["sections"]
    nb = sum(len(s["articles"]) for s in sections)
    out = [masthead(prefix, numero, ed["date"], nb)]
    out.append(f'<div class="headline"><h2>{e(ed["titre"])}</h2></div>')
    if ed.get("essentiel"):
        items = "".join(f"<li>{e(x)}</li>" for x in ed["essentiel"])
        out.append(f'<div class="essentiel"><h3>L\'essentiel en {len(ed["essentiel"])} points</h3><ol>{items}</ol></div>')
    out.append('<nav class="themes">' + "".join(
        f'<a href="#{slug(s["theme"])}">{e(s["theme"])}</a>' for s in sections) + "</nav>")
    for s in sections:
        arts = sorted(s["articles"], key=lambda a: -int(a.get("importance", 1)))
        cards = []
        for a in arts:
            une = int(a.get("importance", 1)) >= 3
            cards.append(f"""<article class="{'une' if une else ''}">
  {'<div class="tag">À la une</div>' if une else ''}
  <h4><a href="{e(a['url'])}" target="_blank" rel="noopener">{e(a['titre'])}</a></h4>
  <p>{e(a['resume'])}</p>
  <p class="why"><b>Pourquoi ça compte.</b> {e(a['pourquoi'])}</p>
  <div class="src">Source : <a href="{e(a['url'])}" target="_blank" rel="noopener">{e(a['source'])} ↗</a></div>
</article>""")
        out.append(f'<section id="{slug(s["theme"])}"><h3>{e(s["theme"])} <small>{len(arts)} sujet{"s" if len(arts) > 1 else ""}</small></h3>'
                   f'<div class="grid">{"".join(cards)}</div></section>')
    out.append(footer(prefix))
    return page(f"{SITE_NAME} · {date_longue(ed['date'])}", "\n".join(out), ed["titre"])


def render_archives(eds):
    rows = []
    for numero, ed in reversed(list(enumerate(eds, 1))):
        nb = sum(len(s["articles"]) for s in ed["sections"])
        rows.append(f'<li><a href="{ed["date"]}.html"><span class="d">N°{numero} · {e(date_longue(ed["date"]))}</span>'
                    f'<span class="t">{e(ed["titre"])}</span><span class="n">{nb} sujets</span></a></li>')
    body = masthead("../") + f'<ul class="arch">{"".join(rows)}</ul>' + footer("../")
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
