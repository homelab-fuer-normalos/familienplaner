#!/usr/bin/env python3
# Familienplaner – Teil 2: Liste auf einem NETZWERKDRUCKER drucken (IPP, als JPEG-Bild)
# Homelab für Normalos · github: siehe Videobeschreibung
#
# Aufruf (kommt aus dem Paket familienplaner_drucken.yaml, nicht von Hand):
#   drucken.py <drucker-adresse|vorschau> <base64-JSON {"titel":..,"listen":[{"name":..,"items":[..]}]}>
# „vorschau“ statt Adresse = nichts drucken, nur Bild(er) unter /config/familienplaner/ speichern.
#
# Geht mit den meisten WLAN-/Netzwerkdruckern, die „AirPrint“ oder „IPP Everywhere“ können
# (die nehmen JPEG direkt an). USB-Drucker ohne Netzwerk gehen NICHT.
#
# Gedruckt wird ein EINKAUFSZETTEL, so klein wie möglich und trotzdem lesbar:
# passt alles auf A6 (Viertel-Blatt), kommt ein A6-Zettel oben links, sonst A5 (obere Hälfte),
# sonst ganzes A4 in bis zu 3 Spalten – erst wenn auch das nicht reicht, mehrere Seiten.
# Papier im Drucker bleibt immer A4; die gestrichelten Linien zeigen, wo man abschneidet.
import sys, os, glob, json, base64, io, ssl, struct, datetime, time, functools, urllib.request
from PIL import Image, ImageDraw, ImageFont

ORDNER = os.path.dirname(os.path.abspath(__file__))

@functools.lru_cache(maxsize=None)     # Suche nur einmal je Größe (das Layout probiert viele Größen)
def schrift(fett, groesse):
    # Schrift mit Umlauten suchen: 1) DejaVuSans(-Bold).ttf in diesem Ordner,
    # 2) DejaVu, das Home Assistant ohnehin mitbringt (Pfad ändert sich bei Updates, darum Suche).
    # Die Pillow-Standardschrift hat KEINE Umlaute (ä/ö/ü/ß würden Kästchen).
    endung = "-Bold" if fett else ""
    kandidaten = [os.path.join(ORDNER, f"DejaVuSans{endung}.ttf")]
    for muster in (f"/usr/local/lib/python3*/site-packages/*/DejaVuSans{endung}.ttf",
                   f"/usr/local/lib/python3*/site-packages/*/font/DejaVu-Sans{endung}.ttf",
                   f"/usr/share/fonts/**/DejaVuSans{endung}.ttf"):
        kandidaten += sorted(glob.glob(muster, recursive=True))
    for k in kandidaten:
        try:
            return ImageFont.truetype(k, groesse)
        except OSError:
            pass
    return ImageFont.load_default(size=groesse)

def jetzt():
    return datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

def umbrechen(dr, text, font, breite):
    zeilen, z = [], ""
    for w in str(text).split():
        if dr.textlength((z + " " + w).strip(), font=font) > breite and z:
            zeilen.append(z); z = w
        else:
            z = (z + " " + w).strip()
    zeilen.append(z)
    return zeilen

FORMAT = ["A4"]

def seiten(d):
    # A4-Blatt bei 200 dpi. Gesucht wird der KLEINSTE Zettel, auf den alles lesbar passt:
    # A6 (oben links) -> A5 (obere Hälfte) -> ganzes A4 -> erst dann mehrere Seiten.
    W, H = 1654, 2339
    mehrere = len(d["listen"]) > 1
    bausteine = []
    for l in d["listen"]:
        if mehrere: bausteine.append(("kopf", l["name"]))
        for t in (l["items"] or ["(nichts offen)"]): bausteine.append(("eintrag", t, bool(l["items"])))
    probe = ImageDraw.Draw(Image.new("L", (10, 10)))

    def verteilen(spalten, g, hoehe, R, kopf, breite=W):
        fi, fh = schrift(False, g), schrift(True, int(g * 1.15))
        abstand = int(g * 1.2)
        sb = (breite - 2 * R - abstand * (spalten - 1)) / spalten
        zh, luft = int(g * 1.38), int(g * 0.32)
        kh, kluft = int(g * 1.15 * 1.5), int(g * 0.5)
        def hoehe_von(b, oben):
            if b[0] == "kopf": return [b[1]], kh + (0 if oben else kluft)
            zeilen = umbrechen(probe, b[1], fi, sb - int(g * 1.6))
            if any(probe.textlength(z, font=fi) > sb - int(g * 1.6) for z in zeilen): zu_breit[0] = True
            return zeilen, zh * len(zeilen) + luft
        seiten_, spalte, y, zu_breit = [[[]]], 0, kopf, [False]
        for b in bausteine:
            zeilen, h = hoehe_von(b, y == kopf)
            if y + h > hoehe - R:
                spalte += 1; y = kopf
                if spalte >= spalten:
                    seiten_.append([[]]); spalte = 0
                else:
                    seiten_[-1].append([])
                zeilen, h = hoehe_von(b, True)
            seiten_[-1][-1].append((b, zeilen, h)); y += h
        return dict(zu_breit=zu_breit[0], seiten=seiten_, fi=fi, fh=fh, sb=sb, zh=zh, abstand=abstand, g=g)

    # Stufen vom kleinsten Zettel zum großen Blatt: (Name, Breite, Hoehe, Rand, Titel, Schriftgroessen, Spalten)
    # Schrift nie unter 28 px (= ca. 10 pt bei 200 dpi), damit der Zettel lesbar bleibt.
    formate = [("A6", W // 2, H // 2, 60, 44, (34, 31, 28), (1, 2)),
               ("A5", W, H // 2, 80, 52, (38, 35, 32, 30, 28), (1, 2, 3)),
               ("A4", W, H, 110, 68, (44, 40, 37, 34, 31, 28, 26), (1, 2, 3))]
    wahl = None
    for name, breite, hoehe, R, tg, groessen, spalten_liste in formate:
        kopf = R + int(tg * 2.5)
        for g in groessen:
            for spalten in spalten_liste:
                if spalten > 1 and len(bausteine) < 8: continue
                v = verteilen(spalten, g, hoehe, R, kopf, breite)
                if len(v["seiten"]) == 1 and not v["zu_breit"]: wahl = (name, breite, hoehe, R, tg, kopf, v); break
            if wahl: break
        if wahl: break
    if not wahl:                         # passt nicht einmal auf A4: 3 Spalten, kleinste Schrift, mehrere Seiten
        name, breite, hoehe, R, tg = "A4", W, H, 110, 68; kopf = R + int(tg * 2.5)
        wahl = (name, breite, hoehe, R, tg, kopf, verteilen(3, 26, hoehe, R, kopf))
    name, breite, hoehe, R, tg, kopf, v = wahl
    FORMAT[0] = name
    ft, fk = schrift(True, tg), schrift(False, max(24, int(tg * 0.42)))
    g, zh, sb, abstand = v["g"], v["zh"], v["sb"], v["abstand"]

    pages = []
    for nr, sp in enumerate(v["seiten"]):
        img = Image.new("L", (W, H), 255); dr = ImageDraw.Draw(img); pages.append(img)
        dr.text((R, R), d["titel"], font=ft, fill=0)
        info = "Stand " + jetzt() + (f"  ·  Seite {nr + 1} von {len(v['seiten'])}" if len(v["seiten"]) > 1 else "")
        dr.text((R, R + int(tg * 1.35)), info, font=fk, fill=90)
        dr.line((R, kopf - int(tg * 0.45), breite - R, kopf - int(tg * 0.45)), fill=0, width=3)
        for si, inhalt in enumerate(sp):
            x = R + si * (sb + abstand)
            if si > 0:
                dr.line((x - abstand / 2, kopf - 10, x - abstand / 2, hoehe - R), fill=190, width=2)
            y = kopf
            for b, zeilen, h in inhalt:
                if b[0] == "kopf":
                    dr.text((x, y + h - int(g * 1.15 * 1.5)), zeilen[0], font=v["fh"], fill=0)
                    y += h; continue
                k = int(g * 0.9)
                if b[2]:
                    dr.rectangle((x, y + int(g * 0.18), x + k, y + int(g * 0.18) + k), outline=0, width=3)
                for i, z in enumerate(zeilen):
                    dr.text((x + int(g * 1.6), y + i * zh), z, font=v["fi"], fill=0 if b[2] else 110)
                y += h
        if name in ("A5", "A6"):         # Schnittlinien (gestrichelt) + Schere
            for xx in range(30, breite - 20, 36):
                dr.line((xx, hoehe, min(xx + 18, breite - 20), hoehe), fill=150, width=3)
            dr.text((30, hoehe - 46), "✂", font=schrift(False, 40), fill=120)
            if name == "A6":
                for yy in range(30, hoehe - 20, 36):
                    dr.line((breite, yy, breite, min(yy + 18, hoehe - 20)), fill=150, width=3)
    return pages

def attr(tag, name, val):
    n, v = name.encode(), val.encode()
    return bytes([tag]) + struct.pack(">H", len(n)) + n + struct.pack(">H", len(v)) + v

def ipp(drucker, operation, attribute, daten=b""):
    """IPP-Anfrage; erst verschlüsselt (ipps), sonst unverschlüsselt (ipp)."""
    letzter = None
    for schema in ("https", "http"):
        uri = f"{'ipps' if schema == 'https' else 'ipp'}://{drucker}:631/ipp/print"
        req = (struct.pack(">BBHI", 2, 0, operation, 1) + b"\x01"
               + attr(0x47, "attributes-charset", "utf-8")
               + attr(0x48, "attributes-natural-language", "de")
               + attr(0x45, "printer-uri", uri) + attribute + daten)
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        try:
            return urllib.request.urlopen(urllib.request.Request(
                f"{schema}://{drucker}:631/ipp/print", data=req, headers={"Content-Type": "application/ipp"}),
                context=ctx if schema == "https" else None, timeout=12).read()
        except Exception as e:
            letzter = e
    raise letzter

def kann_jpeg(drucker):
    r = ipp(drucker, 0x000B, attr(0x44, "requested-attributes", "document-format-supported") + b"\x03")
    return b"image/jpeg" in r

def drucken(drucker, img, name):
    b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", quality=90, dpi=(200, 200))
    r = ipp(drucker, 0x0002,
            attr(0x42, "requesting-user-name", "familienplaner")
            + attr(0x42, "job-name", name)
            + attr(0x49, "document-format", "image/jpeg")
            + b"\x02"
            + attr(0x44, "media", "iso_a4_210x297mm")
            + attr(0x44, "print-color-mode", "monochrome")
            + b"\x03", b.getvalue())
    return struct.unpack(">H", r[2:4])[0]

# Viele Tintenstrahler (z. B. Epson) nehmen nur EINEN Auftrag gleichzeitig an: während Seite 1 läuft,
# lehnen sie Seite 2 als „beschäftigt“ ab. Darum warten und erneut senden.
# Home Assistant bricht shell_command nach 60 s ab -> Frist 50 s.
START = time.monotonic()
BESCHAEFTIGT = {0x0507, 0x0506, 0x0508}   # server-error-busy / not-accepting-jobs / temporary-error
GRUENDE = {0x0507: "Drucker beschäftigt", 0x0506: "Drucker nimmt gerade nichts an",
           0x0508: "vorübergehender Druckerfehler", 0x040A: "Format nicht unterstützt"}

class DruckFehler(Exception):
    pass

def drucken_mit_warten(drucker, img, name):
    while True:
        try:
            status = drucken(drucker, img, name)
        except OSError:
            status = None                  # Drucker aus / nicht erreichbar
        if status is not None and status < 0x0100:
            return
        if time.monotonic() - START > 50 or (status is not None and status not in BESCHAEFTIGT):
            if status is None: raise DruckFehler("Drucker nicht erreichbar (an? im WLAN? Adresse im Paket richtig?)")
            raise DruckFehler(GRUENDE.get(status, "Drucker meldet Fehler 0x%04x" % status))
        time.sleep(4)

def zettel(p):
    if FORMAT[0] == "A6": return "A6-Zettel oben links – an den Linien abschneiden"
    if FORMAT[0] == "A5": return "A5-Zettel oben – an der Linie abschneiden"
    return f"{len(p)} Seite{'n' if len(p) > 1 else ''}"

def main():
    ziel, d = sys.argv[1].strip(), json.loads(base64.b64decode(sys.argv[2]))
    anzahl = sum(len(l["items"]) for l in d["listen"])
    p = seiten(d)
    if ziel == "vorschau":
        for alt in glob.glob(os.path.join(ORDNER, "vorschau_*.png")):
            os.remove(alt)                 # alte Vorschau-Seiten weg, sonst verwirrt eine liegengebliebene Seite 2
        for i, img in enumerate(p):
            img.save(os.path.join(ORDNER, f"vorschau_{i + 1}.png"))
        print(f"🖼️ Vorschau gespeichert ({zettel(p)}) – Ordner familienplaner")
        return
    try:
        if not kann_jpeg(ziel):
            print("⚠️ Dieser Drucker nimmt keine Bilder (JPEG) an – geht leider nicht."); return
    except OSError:
        print("⚠️ Nicht gedruckt: Drucker nicht erreichbar (an? im WLAN? Adresse im Paket richtig?)."); return
    for i, img in enumerate(p):
        try:
            drucken_mit_warten(ziel, img, f"{d['titel']} {i + 1}")
        except DruckFehler as e:
            schon = f" – Seite 1 bis {i} ist raus, bitte gleich nochmal drücken" if i else ""
            print(f"⚠️ Nicht gedruckt: {e}{schon}."); return
    print(f"🖨️ {d['titel']} wird gedruckt ({anzahl} Einträge, {zettel(p)}).")

try:
    main()
except Exception as e:
    print(f"⚠️ Fehler beim Drucken ({type(e).__name__}) – Adresse im Paket prüfen.")
