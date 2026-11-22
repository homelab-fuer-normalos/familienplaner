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
import sys, os, glob, json, base64, io, ssl, struct, datetime, urllib.request
from PIL import Image, ImageDraw, ImageFont

ORDNER = os.path.dirname(os.path.abspath(__file__))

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

def seiten(d):
    W, H, R = 1654, 2339, 120          # A4 bei 200 dpi, Rand
    ft, fh = schrift(True, 68), schrift(True, 48)
    fi, fk = schrift(False, 40), schrift(False, 28)
    pages, st = [], {}
    def neu():
        img = Image.new("L", (W, H), 255); dr = ImageDraw.Draw(img); pages.append(img)
        dr.text((R, R), d["titel"], font=ft, fill=0)
        dr.text((R, R + 95), "Stand " + datetime.datetime.now().strftime("%d.%m.%Y %H:%M"), font=fk, fill=90)
        dr.line((R, R + 145, W - R, R + 145), fill=0, width=3)
        st.update(dr=dr, y=R + 185)
    neu()
    for l in d["listen"]:
        if st["y"] + 140 > H - R: neu()
        if len(d["listen"]) > 1:
            st["dr"].text((R, st["y"]), l["name"], font=fh, fill=0); st["y"] += 75
        for t in (l["items"] or ["(nichts offen)"]):
            zeilen, z = [], ""                      # lange Einträge umbrechen
            for w in str(t).split():
                if st["dr"].textlength((z + " " + w).strip(), font=fi) > W - 2 * R - 80 and z:
                    zeilen.append(z); z = w
                else:
                    z = (z + " " + w).strip()
            zeilen.append(z)
            if st["y"] + 60 * len(zeilen) > H - R: neu()
            dr, y = st["dr"], st["y"]
            if l["items"]:
                dr.rectangle((R, y + 8, R + 38, y + 46), outline=0, width=3)   # Kästchen zum Abhaken
            for i, zz in enumerate(zeilen):
                dr.text((R + 70, y + i * 56), zz, font=fi, fill=0 if l["items"] else 110)
            st["y"] = y + 56 * len(zeilen) + 14
        st["y"] += 40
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
                context=ctx if schema == "https" else None, timeout=30).read()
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
    status = struct.unpack(">H", r[2:4])[0]
    if status >= 0x0100:
        raise RuntimeError("Drucker meldet Fehler 0x%04x" % status)

def main():
    ziel, d = sys.argv[1].strip(), json.loads(base64.b64decode(sys.argv[2]))
    anzahl = sum(len(l["items"]) for l in d["listen"])
    p = seiten(d)
    if ziel == "vorschau":
        for i, img in enumerate(p):
            img.save(os.path.join(ORDNER, f"vorschau_{i + 1}.png"))
        print(f"🖼️ Vorschau gespeichert ({len(p)} Seite{'n' if len(p) > 1 else ''}) – Ordner familienplaner")
        return
    if not kann_jpeg(ziel):
        print("⚠️ Dieser Drucker nimmt keine Bilder (JPEG) an – geht leider nicht."); return
    for i, img in enumerate(p):
        drucken(ziel, img, f"{d['titel']} {i + 1}")
    print(f"🖨️ {d['titel']} wird gedruckt ({anzahl} Einträge, {len(p)} Seite{'n' if len(p) > 1 else ''}).")

try:
    main()
except Exception as e:
    print(f"⚠️ Drucker nicht erreichbar oder Fehler ({type(e).__name__}) – Adresse im Paket prüfen.")
