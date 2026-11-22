#!/usr/bin/env python3
"""Familienplaner Teil 3 – Essensplan per Foto (Home-Assistant-Seite).

Wird von packages/familienplaner_essensplan.yaml aufgerufen:
  lesen <bild> <text-base64>  -> Bild an den Fotoleser schicken, Datum je Gericht berechnen,
                                 Vorschlag merken, Vorschau als JSON ausgeben
  medien                      -> neuestes Bild mit „essensplan“ im Namen aus /media lesen (Variante ohne Telegram)
  holen <id>                  -> gemerkten Vorschlag ausgeben (zum Eintragen) und löschen
  verwerfen                   -> gemerkten Vorschlag löschen

Startdatum: steht im Text/Bildunterschrift ein Datum („ab 7.12.“), gilt der Montag dieser Woche.
Sonst: heute, wenn Montag ist – sonst der nächste Montag.
"""
import base64, datetime, glob, json, os, re, sys, urllib.request, uuid

# Adresse des Fotolesers. Mit der App aus diesem Repo so lassen.
FOTOLESER = "http://127.0.0.1:8742"
ORDNER = os.path.dirname(os.path.abspath(__file__))
OFFEN = os.path.join(ORDNER, "essensplan_offen.json")
MEDIEN = "/media"
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
KURZ = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def fotoleser(bild):
    req = urllib.request.Request(FOTOLESER + "/lesen", data=open(bild, "rb").read(),
                                 headers={"Content-Type": "application/octet-stream"})
    return json.load(urllib.request.urlopen(req, timeout=100))


def startmontag(text, heute):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.?(\d{2,4})?", text or "")
    if m:
        t, mo, j = int(m.group(1)), int(m.group(2)), m.group(3)
        jahr = (int(j) + 2000 if len(j) == 2 else int(j)) if j else heute.year
        d = datetime.date(jahr, mo, t)
        if not j and d < heute - datetime.timedelta(days=60):
            d = d.replace(year=jahr + 1)                 # im Dezember „ab 4.1.“ = nächstes Jahr
        return d - datetime.timedelta(days=d.weekday()), True
    return heute + datetime.timedelta(days=(7 - heute.weekday()) % 7), False


def lesen(bild, text):
    r = fotoleser(bild)
    heute = datetime.date.today()
    start, angegeben = startmontag(text, heute)
    eintraege = []
    for e in r["eintraege"]:
        d = start + datetime.timedelta(days=(e["woche"] - 1) * 7 + TAGE.index(e["tag"]))
        eintraege.append({"datum": d.isoformat(), "gericht": e["gericht"], "sicher": e["sicher"],
                          "anleitung": e.get("anleitung", "")})
    if not eintraege:
        return {"ok": False, "text": "⚠️ Auf dem Foto habe ich keinen Essensplan gefunden.\n"
                "Tipp: Wochentage am Zeilenanfang (Montag … oder Mo …), gedruckt oder getippt, "
                "gerade von oben fotografiert, ohne Schatten."}
    # gleicher Tag doppelt (z. B. Lesefehler) -> der erste gewinnt
    gesehen, eindeutig = set(), []
    for e in sorted(eintraege, key=lambda e: e["datum"]):
        if e["datum"] not in gesehen:
            gesehen.add(e["datum"]); eindeutig.append(e)
    eintraege = eindeutig
    vid = uuid.uuid4().hex[:8]
    json.dump({"id": vid, "eintraege": eintraege}, open(OFFEN, "w"), ensure_ascii=False)
    z = [f"🍽️ Essensplan erkannt – {len(eintraege)} Gerichte",
         f"Start: Montag {start.strftime('%d.%m.%Y')}"
         + ("" if angegeben else " (anderes Datum? Foto nochmal mit Text „ab 7.12.“ schicken)")]
    woche = None
    for e in eintraege:
        d = datetime.date.fromisoformat(e["datum"])
        w = (d - start).days // 7 + 1
        if w != woche:
            z.append(f"\nWoche {w}"); woche = w
        z.append(f"{KURZ[d.weekday()]} {d.strftime('%d.%m.')}  {e['gericht']}" + ("" if e["sicher"] else "  ⚠️"))
    n = sum(1 for e in eintraege if e["anleitung"])
    if n:
        z.append(f"\n📖 Zubereitung zu {n} Gerichten wird mitgespeichert (am Tablet: Gericht antippen)")
    if any(not e["sicher"] for e in eintraege):
        z.append("\n⚠️ = schwer lesbar, bitte prüfen (korrigieren geht danach am Tablet)")
    return {"ok": True, "id": vid, "text": "\n".join(z), "anzahl": len(eintraege),
            "von": eintraege[0]["datum"], "bis": eintraege[-1]["datum"]}


def medien():
    # Fotos mit „essensplan“ im Dateinamen (oder im Ordner „essensplan“) unter Medien
    bilder = [p for p in glob.glob(os.path.join(MEDIEN, "**", "*"), recursive=True)
              if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
              and "essensplan" in os.path.relpath(p, MEDIEN).lower()]
    if not bilder:
        return {"ok": False, "text": "⚠️ Kein Foto gefunden. Bitte zuerst unter Medien → „My media“ ein Foto hochladen, "
                "dessen Name mit „Essensplan“ beginnt (z. B. „Essensplan ab 7.12.jpg“)."}
    neuestes = max(bilder, key=os.path.getmtime)
    # Datum im Dateinamen („ab 7.12.jpg“) zählt wie eine Bildunterschrift
    return lesen(neuestes, os.path.basename(neuestes))


def holen(vid):
    try:
        o = json.load(open(OFFEN))
    except FileNotFoundError:
        return {"ok": False, "text": "Dieser Vorschlag ist nicht mehr da (schon übernommen oder ein neueres Foto kam dazwischen)."}
    if vid and o["id"] != vid:
        return {"ok": False, "text": "Dieser Vorschlag ist veraltet – bitte den neuesten nehmen."}
    os.remove(OFFEN)
    return {"ok": True, "eintraege": o["eintraege"]}


try:
    befehl = sys.argv[1] if len(sys.argv) > 1 else ""
    if befehl == "lesen":
        t = base64.b64decode(sys.argv[3]).decode() if len(sys.argv) > 3 and sys.argv[3] else ""
        out = lesen(sys.argv[2], t)
    elif befehl == "medien":
        out = medien()
    elif befehl == "holen":
        out = holen(sys.argv[2] if len(sys.argv) > 2 else "")
    elif befehl == "verwerfen":
        if os.path.exists(OFFEN):
            os.remove(OFFEN)
        out = {"ok": True}
    else:
        out = {"ok": False, "text": "unbekannter Befehl"}
except urllib.error.URLError:
    out = {"ok": False, "text": "⚠️ Der Fotoleser antwortet nicht. Läuft die App „Familienplaner Fotoleser“?"}
except Exception as e:
    out = {"ok": False, "text": f"⚠️ Fehler beim Lesen ({type(e).__name__})."}
print(json.dumps(out, ensure_ascii=False))
