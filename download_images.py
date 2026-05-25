#!/usr/bin/env python3
"""
Lädt Traktorbilder von Wikimedia Commons (freie Lizenz).
Keine externen Bibliotheken nötig – nur stdlib.
"""

import urllib.request, urllib.parse, json, os, time

IMAGES_DIR = os.path.join(os.path.dirname(__file__), "images")
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "TraktorKarten/1.0 (privates Projekt, josef.jf.fischer@me.com)"}
THUMB_W = 900

# Suchbegriffe pro Traktor-ID
# Wikimedia Commons hat viele historische Traktorfotos
SUCHEN = {
    # IHC
    "ihc_d214":  "International Harvester D-214",
    "ihc_d324":  "International Harvester D-324",
    "ihc_d439":  "International Harvester D-439",
    "ihc_323":   "IHC 323",
    "ihc_353":   "IHC 353",
    "ihc_423":   "IHC 423",
    "ihc_453":   "IHC 453",
    "ihc_523":   "IHC 523",
    "ihc_553":   "IHC 553",
    "ihc_624":   "IHC 624",
    "ihc_724":   "IHC 724",
    "ihc_824":   "IHC 824",
    "ihc_1024":  "IHC 1024",
    "ihc_1246":  "IHC 1246",
    "ihc_1455":  "IHC 1455",
    # Porsche Diesel
    "prs_jr108":  "Porsche Diesel Junior",
    "prs_jr108s": "Porsche Junior 108",
    "prs_st115":  "Porsche Diesel Standard 115",
    "prs_st116":  "Porsche Diesel Standard 116",
    "prs_st217":  "Porsche Diesel Standard 217",
    "prs_st218":  "Porsche Diesel Standard 218",
    "prs_st219":  "Porsche Diesel Standard 219",
    "prs_su318":  "Porsche Diesel Super 318",
    "prs_su319":  "Porsche Diesel Super 319",
    "prs_su329":  "Porsche Diesel Super 329",
    "prs_ma419":  "Porsche Diesel Master 419",
}

def api(params):
    url = COMMONS_API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                t = 10 * (attempt + 1)
                print(f"    ⏳ Rate-Limit – warte {t}s …", end="\r")
                time.sleep(t)
            else:
                raise
        except Exception:
            time.sleep(3)
    raise RuntimeError("Zu viele Fehler")

def suche_bild(query):
    """Sucht auf Wikimedia Commons nach einem passenden JPG-Bild."""
    data = api({
        "action":      "query",
        "generator":   "search",
        "gsrsearch":   f"{query} filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit":    8,
        "prop":        "imageinfo",
        "iiprop":      "url|mime|size",
        "iiurlwidth":  THUMB_W,
        "format":      "json",
    })
    pages = data.get("query", {}).get("pages", {}).values()
    for page in sorted(pages, key=lambda p: p.get("index", 99)):
        ii = page.get("imageinfo", [{}])[0]
        mime = ii.get("mime", "")
        url  = ii.get("thumburl") or ii.get("url", "")
        # Nur Fotos (jpeg/png), keine SVGs oder Logos
        if mime in ("image/jpeg", "image/png") and url:
            return url
    return None

def download(tid, query):
    out = os.path.join(IMAGES_DIR, f"{tid}.jpg")
    if os.path.exists(out) and os.path.getsize(out) > 10_000:
        print(f"  ✓  {tid:<18} bereits vorhanden")
        return True

    url = suche_bild(query)
    if not url:
        print(f"  ✗  {tid:<18} kein Bild gefunden für «{query}»")
        return False

    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            with open(out, "wb") as f:
                f.write(data)
            print(f"  ✓  {tid:<18} {len(data)//1024} KB")
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429:
                t = 10 * (attempt + 1)
                print(f"    ⏳ Rate-Limit – warte {t}s …", end="\r")
                time.sleep(t)
            else:
                print(f"  ✗  {tid:<18} HTTP {e.code}")
                return False
        except Exception as e:
            print(f"  ✗  {tid:<18} {e}")
            return False
    return False

if __name__ == "__main__":
    os.makedirs(IMAGES_DIR, exist_ok=True)
    ok = 0
    print(f"Lade {len(SUCHEN)} Bilder von Wikimedia Commons …\n")
    for tid, query in SUCHEN.items():
        if download(tid, query):
            ok += 1
        time.sleep(1.2)
    print(f"\n{'─'*44}")
    print(f"Ergebnis: {ok}/{len(SUCHEN)} Bilder erfolgreich heruntergeladen")
    if ok < len(SUCHEN):
        print("Fehlende Traktoren zeigen SVG-Silhouette als Platzhalter.")
    print("Fertig – dann: git add images/ && git commit && git push")
