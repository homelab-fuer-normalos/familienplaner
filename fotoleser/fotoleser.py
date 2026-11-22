#!/usr/bin/env python3
"""Familienplaner Fotoleser – liest einen fotografierten Essensplan (Teil 3).

Läuft komplett lokal (Tesseract), keine Cloud.
  GET  /status  -> {"ok": true}
  POST /lesen   (Body = Bild als JPG/PNG) -> {"eintraege": [{woche, tag, gericht, sicher, anleitung}]}

Hört nur auf 127.0.0.1 (gleicher Rechner wie Home Assistant) – von außen nicht erreichbar.
Verstanden werden:
  - Tabellen mit Spalte „Gericht“ / „Essen“ (optional „Zubereitung“ / „Kurzanleitung“ / „Rezept“)
  - einfache Listen:  „Montag: Spaghetti“  oder  „Mo Spaghetti“
  - zwei Wochen untereinander (zweite Überschrift „Gericht“ = Woche 2)
Gedruckt, getippt oder Screenshot – Handschrift kann Tesseract nicht zuverlässig.
"""
import csv, difflib, io, json, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageOps

HOST = os.environ.get("FOTOLESER_HOST", "127.0.0.1")
PORT = int(os.environ.get("FOTOLESER_PORT", "8742"))

TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
KURZ = {"Mo": "Montag", "Di": "Dienstag", "Mi": "Mittwoch", "Do": "Donnerstag", "Fr": "Freitag", "Sa": "Samstag", "So": "Sonntag"}
KOPF_GERICHT = ("gericht", "gerichte", "essen", "mittagessen", "abendessen", "mahlzeit")
KOPF_ANLEITUNG = ("kurzanleitung", "zubereitung", "rezept", "anleitung")


def tess(pfad, psm="11"):   # 11 = verstreuter Text: kommt mit Tabellen am besten klar (gemessen)
    env = dict(os.environ, OMP_THREAD_LIMIT="1") if psm == "6" else None   # Zellen laufen parallel
    out = subprocess.run(["tesseract", pfad, "-", "-l", "deu", "--psm", psm, "tsv"],
                         capture_output=True, text=True, timeout=120, env=env).stdout
    w = [r for r in csv.DictReader(io.StringIO(out), delimiter="\t", quoting=csv.QUOTE_NONE)
         if (r.get("text") or "").strip()]
    for r in w:
        for k in ("left", "top", "width", "height", "conf", "block_num", "par_num", "line_num"):
            r[k] = int(float(r[k]))
    return w


def tagname(t):
    t = t.strip(":;,.|!'‘’\"")
    if t in TAGE:
        return t
    if t in KURZ:
        return KURZ[t]
    b = re.sub(r"[^a-zäöüß]", "", t.lower())
    if 6 <= len(b) <= 11:                    # leicht verlesen: „Frettag“, „Donnerstaq“, „$amstag“
        m = difflib.get_close_matches(b, [x.lower() for x in TAGE], n=1, cutoff=0.8)
        if m:
            return m[0].capitalize()
    return None


def zeilenweise(ws):
    """Wörter zu Textzeilen ordnen (oben → unten, links → rechts) – verträgt leicht schiefe Zeilen."""
    zeilen = []
    for w in sorted(ws, key=lambda w: w["top"] + w["height"] / 2):
        m = w["top"] + w["height"] / 2
        if zeilen and abs(m - zeilen[-1]["m"]) < 0.6 * max(w["height"], zeilen[-1]["h"]):
            z = zeilen[-1]
            z["w"].append(w); z["m"] = (z["m"] * (len(z["w"]) - 1) + m) / len(z["w"])
        else:
            zeilen.append({"m": m, "h": w["height"], "w": [w]})
    return [sorted(z["w"], key=lambda w: w["left"]) for z in zeilen]


def saeubern(t):
    t = re.sub(r"(\d)- ?(\d)", r"\1–\2", t)          # „10- 12 Min.“ -> „10–12 Min.“
    t = re.sub(r"(\w)- ([a-zäöüß])", r"\1\2", t)      # Silbentrennung: „zusam- men“
    t = re.sub(r"(\w)- ([A-ZÄÖÜ])", r"\1-\2", t)      # „Essig- Öl“
    return t.strip(" |_-}{[]")


def ist(w, woerter):
    return w["text"].strip(":;,.|").lower() in woerter


def geraderuecken(im):
    """Schräg fotografiert? Winkel suchen, bei dem die Textzeilen am klarsten waagerecht sind."""
    k = im.resize((800, int(800 * im.height / im.width))) if im.width > 800 else im.copy()
    # Schrift = Pixel, die deutlich dunkler sind als ihre Umgebung (Tisch/Schatten zählen nicht)
    k = ImageChops.subtract(k.filter(ImageFilter.BoxBlur(12)), k).point(lambda v: 255 if v > 25 else 0)
    def schaerfe(winkel):
        r = k.rotate(winkel, resample=Image.BILINEAR)
        zeilen = list(r.resize((1, r.height), Image.BOX).getdata())    # Helligkeit je Bildzeile
        return sum((a - b) ** 2 for a, b in zip(zeilen, zeilen[1:]))
    beste = max((w / 2 for w in range(-12, 13)), key=schaerfe)        # -6° … +6° in 0,5°-Schritten
    feiner = max((beste + w / 10 for w in range(-4, 5)), key=schaerfe)
    if abs(feiner) < 0.2:
        return im
    return im.rotate(feiner, resample=Image.BICUBIC, expand=True, fillcolor=255)


def _waagerecht(m, L):
    """Pixel, die in einem waagerechten, mindestens L langen dunklen Strich liegen."""
    t = m.copy()
    for s in (1, 2, 3):                       # ±3 Zeilen verdicken: verträgt leicht schräge Linien
        t[s:] |= m[:-s]; t[:-s] |= m[s:]
    c = np.cumsum(np.pad(t, ((0, 0), (1, 0))), axis=1, dtype=np.int32)
    voll = (c[:, L:] - c[:, :-L]) == L        # Fenster ab Spalte j komplett dunkel
    v = np.pad(voll, ((0, 0), (L - 1, L - 1)))
    cv = np.cumsum(np.pad(v, ((0, 0), (1, 0))), axis=1, dtype=np.int32)
    return ((cv[:, L:L + m.shape[1]] - cv[:, :m.shape[1]]) > 0) & m


def linien_weg(im):
    """Tabellenlinien entfernen – sie zerstückeln sonst Wörter („Donnerstag“ → „ar“)."""
    a = np.asarray(im, dtype=np.int16)
    dunkel = (np.asarray(im.filter(ImageFilter.BoxBlur(15)), dtype=np.int16) - a) > 20
    h, w = dunkel.shape
    linie = _waagerecht(dunkel, w // 12) | _waagerecht(dunkel.T, h // 25).T
    rand = linie.copy()                        # 2 px Saum mitnehmen
    for s in (1, 2):
        rand[s:] |= linie[:-s]; rand[:-s] |= linie[s:]; rand[:, s:] |= linie[:, :-s]; rand[:, :-s] |= linie[:, s:]
    b = np.asarray(im).copy()
    b[rand & dunkel] = 255
    return Image.fromarray(b)


def beleuchtung(im):
    """Schatten/ungleiches Licht ausgleichen: Papier überall weiß, Schrift bleibt dunkel."""
    f = 800 / max(im.size)                                    # Hintergrund auf kleinem Bild schätzen (schnell)
    kl = im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.BOX)
    bg = kl.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.BoxBlur(10)).resize(im.size, Image.BILINEAR)
    a = np.asarray(im, dtype=np.float32)
    b = np.maximum(np.asarray(bg, dtype=np.float32), 1)
    return Image.fromarray(np.clip(a / b * 255, 0, 255).astype(np.uint8))


def lesen(daten):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(daten))).convert("L")
    if sum(im.resize((64, 64)).getdata()) / 4096 < 110:      # Dunkelmodus-Screenshot -> umdrehen
        im = ImageOps.invert(im)
    im = geraderuecken(ImageOps.autocontrast(beleuchtung(im), cutoff=1))
    f = max(1.0, 3000 / max(im.size))                        # kleine Fotos (Telegram) hochskalieren
    im = im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
    im = ImageOps.autocontrast(im.filter(ImageFilter.UnsharpMask(2, 80, 3)), cutoff=2)
    im = linien_weg(im)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "bild.png")
        im.save(p)
        words = tess(p)
        days = sorted([w for w in words if tagname(w["text"])], key=lambda w: w["top"])
        if days:   # nur Wochentage am Zeilenanfang (linke Spalte), nicht „samstags“ im Rezepttext
            links = min(w["left"] for w in days)
            days = [w for w in days if w["left"] < links + 6 * w["height"]]
        # Überschrift „Gericht“ zählt nur, wenn in derselben Zeile „Tag“ steht oder direkt darunter ein
        # Wochentag folgt (sonst wird z. B. „… Gerichte für jeden Tag“ im Untertitel mitgezählt)
        tagkopf = [w for w in words if w["text"].strip(":;,.|").lower() in ("tag", "wochentag")]
        def kopf(x):
            lh = x["height"]
            if any(abs(t["top"] - x["top"]) < lh and t["left"] < x["left"] for t in tagkopf):
                return True
            return any(0 < d["top"] - x["top"] < 4 * lh for d in days)
        heads = [w for w in words if ist(w, KOPF_GERICHT) and kopf(w)]
        kurz = [w for w in words if ist(w, KOPF_ANLEITUNG)]

        def neigung(h):
            """Schräglage der Tabelle aus der Kopfzeile (Tag … Gericht … Zubereitung)."""
            nb = [t for t in tagkopf + kurz if abs(t["top"] - h["top"]) < 2 * h["height"] and abs(t["left"] - h["left"]) > 3 * h["height"]]
            if not nb:
                return 0.0
            t = max(nb, key=lambda t: abs(t["left"] - h["left"]))
            return (t["top"] - h["top"]) / (t["left"] - h["left"])
        wochen_ueberschrift = [w for w in words if w["text"].strip(":;,.|").lower() == "woche"]
        nachlesen = []
        ergebnis = []
        for i, d in enumerate(days):
            lh = d["height"]
            h = max([x for x in heads if x["top"] < d["top"]], key=lambda x: x["top"], default=None)
            k = max([x for x in kurz if x["top"] < d["top"] and (not h or abs(x["top"] - h["top"]) < 3 * lh)],
                    key=lambda x: x["top"], default=None)
            woche = max(1, len([x for x in heads if x["top"] < d["top"]]))
            sl = neigung(h) if h else 0.0
            def top(w):   # Höhe so, als läge das Wort genau rechts neben dem Wochentag
                return w["top"] - sl * (w["left"] - d["left"])
            y0 = d["top"] - lh
            # letzte Zeile: höchstens ~2 Textzeilen (sonst wird Text unter der Tabelle mitgelesen)
            y1 = days[i + 1]["top"] - lh // 2 if i + 1 < len(days) else d["top"] + int(2.6 * lh)
            if i + 1 < len(days):
                nh = [x for x in heads if d["top"] < x["top"] < days[i + 1]["top"]]
                if nh:
                    y1 = min(y1, nh[0]["top"] - 3 * lh)
            if h:   # Tabelle: Spalte zwischen „Gericht“ und „Zubereitung“
                x0, x1 = h["left"] - 2 * lh, (k["left"] - lh) if k else im.width
                g = [w for w in words if y0 <= top(w) < y1 and x0 <= w["left"] < x1]
            else:   # einfache Liste: Rest der Zeile hinter dem Wochentag
                g = [w for w in words if abs(top(w) - d["top"]) < lh and w["left"] > d["left"]]
            # nicht mitnehmen: den Wochentag selbst und Zwischenüberschriften wie „Woche 2“
            g = [w for w in g if w is not d and not any(abs(top(w) - top(x)) < lh for x in wochen_ueberschrift)]
            if not g:
                continue
            text = " ".join(w["text"] for z in zeilenweise(g) for w in z)
            sicher = min(w["conf"] for w in g) >= 60
            if not sicher:   # zweiter Durchgang: nur diese Zelle, vergrößert
                bx0 = max(0, min(w["left"] for w in g) - lh); by0 = max(0, min(w["top"] for w in g) - lh)
                bx1 = min(im.width, max(w["left"] + w["width"] for w in g) + lh)
                by1 = min(im.height, max(w["top"] + w["height"] for w in g) + lh)
                c = im.crop((bx0, by0, bx1, by1))
                c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
                cp = os.path.join(td, f"zelle{i}.png")
                c.save(cp)
                cw = tess(cp, "6")
                if cw and min(w["conf"] for w in cw) > min(w["conf"] for w in g):
                    text = " ".join(w["text"] for z in zeilenweise(cw) for w in z)
                    sicher = min(w["conf"] for w in cw) >= 60
            text = re.sub(r"(\w)- (\w)", r"\1-\2", text)
            text = re.sub(r"^\d{1,2}\.\d{1,2}\.(\d{2,4})?\s*", "", text.strip(" |-–—:;,"))  # „Mo 23.11. Pizza“
            text = text.strip(" |-–—:;,")
            if len(re.findall(r"[A-Za-zÄÖÜäöüß]", text)) < 2:
                continue
            anleitung = ""
            if h and k:   # Spalte „Zubereitung“ als Beschreibung mitnehmen
                a = [w for w in words if y0 <= top(w) < y1 and w["left"] >= k["left"] - lh]
                anleitung = " ".join(w["text"] for z in zeilenweise(a) for w in z)
                if a:   # kleine Schrift: Zelle einzeln und vergrößert nachlesen (unten, parallel)
                    c = im.crop((max(0, int(k["left"] - lh)), max(0, min(w["top"] for w in a) - lh // 2),
                                 min(im.width, max(w["left"] + w["width"] for w in a) + 3 * lh),
                                 min(im.height, max(w["top"] + w["height"] for w in a) + lh // 2)))
                    c = c.resize((int(c.width * 1.5), int(c.height * 1.5)), Image.LANCZOS)
                    cp = os.path.join(td, f"anleitung{i}.png")
                    c.save(cp)
                    nachlesen.append((len(ergebnis), cp, sum(w["conf"] for w in a) / len(a)))
                anleitung = saeubern(anleitung)
            ergebnis.append({"woche": woche, "tag": tagname(d["text"]), "gericht": text[:120],
                             "sicher": sicher, "anleitung": anleitung[:600]})

        def zelle(job):
            nr, cp, conf_alt = job
            ca = tess(cp, "6")
            if ca and sum(w["conf"] for w in ca) / len(ca) >= conf_alt:
                return nr, saeubern(" ".join(w["text"] for z in zeilenweise(ca) for w in z))
            return nr, None
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
            for nr, text in pool.map(zelle, nachlesen):
                if text:
                    ergebnis[nr]["anleitung"] = text[:600]
        return {"eintraege": ergebnis}


class H(BaseHTTPRequestHandler):
    def _antwort(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/status":
            return self._antwort(200, {"ok": True})
        self._antwort(404, {"fehler": "unbekannt"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if self.path != "/lesen" or not 0 < n <= 20_000_000:
            return self._antwort(400, {"fehler": "ungültige Anfrage"})
        try:
            self._antwort(200, lesen(self.rfile.read(n)))
        except Exception as e:
            self._antwort(500, {"fehler": type(e).__name__})

    def log_message(self, fmt, *a):
        print(fmt % a, flush=True)


if __name__ == "__main__":
    print(f"Familienplaner Fotoleser läuft auf {HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), H).serve_forever()
