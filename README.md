# Familienplaner für Home Assistant – Teil 1: Das Tablet-Dashboard

Dateien zum Video **„Familienplaner selbst bauen – Teil 1“** von *Homelab für Normalos*.
Termine der ganzen Familie, Essensplan, Einkaufsliste und Aufgaben auf einem Wand-Tablet – lokal in Home Assistant, ohne Abo.

> Getestet mit Home Assistant 2026.11. Beispielfamilie: Mama, Papa, Mia und Leo.

## Inhalt

| Datei | Wofür |
|---|---|
| `packages/familienplaner.yaml` | Eingabefelder und Abläufe („Termin speichern“, „Essen eintragen“) |
| `themes/familienplaner.yaml` | Farbschema |
| `dashboard.yaml` | das Dashboard (Seiten: Heute, Woche, Monat, Aufgaben, Essen, Eintragen; ab Teil 4 mit Ferien, Müll, Geburtstagen; ab Teil 5 Seite „Anmelden“) |
| `packages/familienplaner_tablet2.yaml` + `dashboard_tablet2.yaml` | nur für ein **zweites Tablet** (eigene Eingabefelder) |

## Schritt für Schritt

1. **Erweiterungen installieren** – Einstellungen → Marketplace (bei älteren Versionen: HACS):
   Mushroom, Layout Card, card-mod, Calendar Card Pro, Week Planner Card, Kiosk Mode. Danach Seite neu laden.
   Meldung „GitHub-Limit erreicht“? Kein Fehler – etwas später weitermachen.
2. **Kalender anlegen** – Einstellungen → Geräte & Dienste → Integration hinzufügen → „Lokaler Kalender“:
   `Familie`, `Mama`, `Papa`, `Mia`, `Leo`, `Essensplan`.
3. **Listen anlegen** – gleiche Stelle, Integration „Lokales To-do“:
   `Einkaufsliste`, `Familien-To-dos`, `Aufgaben Mama`, `Aufgaben Papa`, `Aufgaben Mia`, `Aufgaben Leo`.
4. **Schulferien (optional)** – Integration „Externer Kalender“ mit einem Ferien-Kalender (ICS-Link) für dein Bundesland, Kalendername `Schulferien` – Details siehe Teil 4 unten.
   Ohne diesen Kalender zeigt nur die Monatsansicht einen Hinweis „Termine konnten nicht abgerufen werden“ – dort dann die Zeile `calendar.schulferien` löschen.
5. **Pakete und Farbschema einschalten** – in `configuration.yaml` ganz unten ergänzen:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
   Für das Farbschema muss dort außerdem `frontend:` mit `themes: !include_dir_merge_named themes` stehen. Bei einem frischen Home Assistant ist das **schon drin** – dann nicht noch einmal einfügen (jeder Abschnitt wie `frontend:` darf nur einmal vorkommen). Fehlt es bei dir, ebenfalls unten ergänzen:
   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
   ```
   Bearbeiten geht am einfachsten mit der App „File editor“ (Einstellungen → Apps).
   Ordner `packages` und `themes` im Konfigurationsordner anlegen, die Dateien hineinkopieren, Home Assistant **neu starten**.
6. **Dashboard anlegen** – Einstellungen → Dashboards → „Dashboard hinzufügen“ → „Neues Dashboard von Grund auf“.
   Als Titel `Familienplaner` eintragen – Home Assistant schlägt dann die Adresse (URL) `dashboard-familienplaner` vor. **So lassen**, dann stimmen die Links zwischen den Seiten. (Eine Adresse ohne Bindestrich lässt Home Assistant nicht zu.) Heißt sie bei dir anders, in `dashboard.yaml` `/dashboard-familienplaner/` durch deine Adresse ersetzen.
   Öffnen → „Dashboard bearbeiten“ → Menü → „Raw-Konfigurationseditor“ → alles ersetzen durch den Inhalt von `dashboard.yaml` → Speichern.
7. **Namen anpassen** – in `dashboard.yaml` und `packages/familienplaner.yaml` per Suchen & Ersetzen:
   `Mia` → Name deines Kindes **und** `mia` → kleingeschrieben, genauso `Leo`/`leo`, `Mama`/`mama`, `Papa`/`papa`.
   Umlaute werden in Home Assistant zu einfachen Buchstaben: aus dem Kalender „Jürgen“ wird `calendar.jurgen`.
   **Wetter:** Das Dashboard nutzt `weather.forecast_home`. Wie deine Wetter-Entität heißt, siehst du unter Einstellungen → Geräte & Dienste → Entitäten (Suche „weather“). Heißt sie anders, `weather.forecast_home` in `dashboard.yaml` ersetzen.
8. **Tablet** – App *Fully Kiosk Browser*, Startseite: `http://<deine-home-assistant-adresse>:8123/dashboard-familienplaner/heute?hide_sidebar`.
   Eigenen Home-Assistant-Benutzer fürs Tablet anlegen (Einstellungen → Personen → „Person hinzufügen“ → „Anmeldung erlauben“): „Administrator“ **aus**, „Nur lokaler Zugriff“ **an**.

## Mehr oder weniger Kinder (oder andere Personen)
Jede Person kommt in den Dateien an festen Stellen vor. Am Beispiel **Leo**:

**Eine Person weglassen** (z. B. nur ein Kind):
1. Kalender „Leo“ und Liste „Aufgaben Leo“ gar nicht erst anlegen.
2. In `dashboard.yaml` jeden Block mit `calendar.leo` löschen – das sind die Zeile `- entity: calendar.leo` bzw. `- calendar.leo` **und** die direkt darunter eingerückten Zeilen (`name:`, `color:`, `accent_color:`, `label:`).
3. In `dashboard.yaml` in der langen Vorschau-Zeile (oben, „Termine“) den Eintrag `('calendar.leo','Leo')` löschen – samt dem Komma, das ihn vom Nachbarn trennt (z. B. `…('calendar.mia','Mia'),('calendar.leo','Leo')]` → `…('calendar.mia','Mia')]`).
4. Auf der Seite „Aufgaben“ die Karte mit `todo.aufgaben_leo` löschen. Die Seite hat vier Spalten (`repeat(4, …)` und `p1 p2 p3 p4`) – bei drei Personen die `4` in `3` ändern und `p4` streichen. War die gelöschte Karte nicht die letzte, bei den übrigen Karten `grid-area` neu durchnummerieren (`p1`, `p2`, `p3`).
5. In `packages/familienplaner.yaml` die Zeile `- Leo` (Auswahl „Für“) und im Ablauf „Termin speichern“ den Eintrag `'Leo': 'calendar.leo',` löschen.

**Eine Person dazunehmen** (z. B. drittes Kind „Emma“):
1. Kalender „Emma“ und Liste „Aufgaben Emma“ anlegen.
2. Überall, wo bei Schritt 2–5 oben Leo vorkommt, den Leo-Block **kopieren** und `Leo`/`leo` durch `Emma`/`emma` ersetzen (eigene Farbe bei `color`/`accent_color` wählen).
3. Aufgaben-Seite: `repeat(4, …)` → `repeat(5, …)`, in `grid-template-areas` ein `p5` (und ein weiteres `bar`) ergänzen und bei der neuen Karte `grid-area: p5` eintragen.

Danach speichern bzw. Home Assistant neu starten (Paket). Tipp: vorher eine Kopie der Dateien machen.

## Zweites Tablet
Wenn zwei Tablets gleichzeitig benutzt werden, braucht jedes eigene Eingabefelder – sonst tippt man im Flur und in der Küche ändert sich das Feld mit.
Dafür `packages/familienplaner_tablet2.yaml` zusätzlich kopieren und `dashboard_tablet2.yaml` als zweites Dashboard mit der Adresse `familienplaner-tablet2` anlegen. Kalender und Listen sind auf beiden Tablets dieselben.

# Teil 2: Listen aufs Handy – per Telegram oder per App

Die Einkaufsliste (und die Aufgaben) aufs Handy schicken, dort abhaken, neue Einträge per Nachricht hinzufügen – und optional ausdrucken. Wer Teil 1 eingerichtet hat, muss das Dashboard **nicht** neu einfügen: Die Knöpfe „Drucken“ und „Telegram“ sind schon drin und erscheinen von selbst, sobald das passende Paket installiert ist.

| Datei | Wofür |
|---|---|
| `packages/familienplaner_telegram.yaml` | Liste per Telegram senden, abhaken per Antippen, Befehle `/e`, `/liste`, `/aufgaben`, `/familie` |
| `packages/familienplaner_drucken.yaml` + `familienplaner/drucken.py` | Liste ausdrucken (freiwillig, nur mit **Netzwerkdrucker**) |

> **Namen anpassen:** Wie in Teil 1 stehen auch in diesen beiden Paketen die Beispielnamen (Mama, Papa, Mia, Leo – bei den Aufgaben-Listen). Per Suchen & Ersetzen genauso ändern wie in `familienplaner.yaml` (groß **und** klein: Mia → Anna, mia → anna). Eine Person weggelassen? Dann in der Zeile mit `todo.aufgaben_…` ihren Eintrag samt Komma löschen (in `familienplaner_telegram.yaml` an zwei Stellen: die Zeile mit `'todo.aufgaben_mama': ['Mama', '3']` … und die Zeile `listen: {…}`).

> **Ehrlich zum Datenschutz:** Chats mit Telegram-Bots sind **nicht** Ende-zu-Ende-verschlüsselt. Was auf der Liste steht, liegt also auch auf den Servern von Telegram. Wer das nicht möchte: weiter unten „Die private Variante: Home-Assistant-App“.

## Telegram einrichten
1. **Bot anlegen** – in Telegram den Chat mit `@BotFather` öffnen, `/newbot` senden, Namen vergeben. Am Ende bekommst du ein **Token** (geheim halten wie ein Passwort).
2. **Familiengruppe** – in Telegram eine Gruppe anlegen (z. B. „Familie“), alle Familienmitglieder und den Bot hinzufügen. Der Bot braucht **keine** Administrator-Rechte. Einmal eine beliebige Nachricht in die Gruppe schreiben.
3. **Integration** – Einstellungen → Geräte & Dienste → Integration hinzufügen → „Telegram bot“.
   Plattform: **Polling** auswählen (die Voreinstellung „Broadcast“ kann nur senden, dann geht Abhaken nicht). Token einfügen.
4. **Gruppe erlauben** – bei der Integration „Zulässige Chat-ID hinzufügen“. Das Feld „Chat-ID“ füllt Home Assistant selbst aus („Letzter Chat: …“) – prüfen, dass es die Gruppe ist, dann bestätigen.
   Wichtig: die **Gruppe** erlauben, nicht nur dich selbst – sonst kommen Befehle aus der Gruppe zwar an, aber die Antwort scheitert.
5. **Paket** – `packages/familienplaner_telegram.yaml` in den Ordner `packages` kopieren, Home Assistant **neu starten**.
6. **Befehls-Menü (optional, aber bequem)** – beim `@BotFather`: `/setcommands` → deinen Bot wählen → diesen Text senden:
   ```
   liste - Einkaufsliste anzeigen
   e - Etwas auf die Einkaufsliste setzen
   aufgaben - Aufgaben anzeigen
   familie - Familien-To-dos anzeigen
   ```
   Danach erscheint in der Gruppe nach dem Tippen von `/` ein Menü.

**Benutzen:** Knopf „Telegram“ am Tablet (Seite Essen oder Aufgaben) → Liste kommt in die Gruppe. Eintrag antippen = abgehakt, auch am Tablet. `/e Milch, Eier, Brot` setzt drei Dinge auf die Einkaufsliste.

## Drucken (freiwillig)
Geht nur mit einem Drucker im Netzwerk (WLAN/LAN, „AirPrint“ oder „IPP Everywhere“) – ein reiner USB-Drucker geht nicht.
1. Ordner `familienplaner` im Konfigurationsordner anlegen, `drucken.py` hineinkopieren.
2. `packages/familienplaner_drucken.yaml` in `packages` kopieren und bei `drucker:` die IP-Adresse des Druckers eintragen (steht im Router oder im Drucker-Menü unter Netzwerk/WLAN).
   Zum Ausprobieren ohne Papier: `drucker: "vorschau"` – dann landet ein Bild der Seite im Ordner `familienplaner`.
3. Home Assistant **neu starten**. Knopf „Drucken“ am Tablet.

## Die private Variante: Home-Assistant-App
Ohne Telegram geht es auch – mit der kostenlosen **Home-Assistant-App** (iPhone und Android). Die Daten bleiben dann bei dir zu Hause.
1. App installieren, mit deinem Home Assistant verbinden.
2. Im Menü links **„To-do-Listen“** öffnen, oben die Liste auswählen → **Einkaufsliste mit dem Listen-Symbol**. Abhaken und Hinzufügen gilt sofort auch am Tablet.
   Achtung: Es gibt dort **zwei** „Einkaufslisten“. Die mit dem **Einkaufswagen** bringt Home Assistant von Haus aus mit – die hat mit dem Familienplaner nichts zu tun. Wer sie nicht braucht, kann sie löschen: Einstellungen → Geräte & Dienste → „Einkaufsliste“ → beim Eintrag „Shopping list“ auf ⋮ → „Löschen“ (was darauf steht, ist dann weg).
   (Das Tablet-Dashboard selbst ist für große Bildschirme gebaut – auf dem Handy lieber die To-do-Listen nehmen.)
3. **Unterwegs** (im Supermarkt) braucht die App einen Weg nach Hause:
   - **eigenes VPN** (z. B. WireGuard) – kostenlos, alles bleibt bei dir.
   - **Home Assistant Cloud** (ab Dezember 2026 umbenannt in „Home Assistant Link“) – kostet Geld, dafür ohne Router-Einstellungen; laut Anbieter Ende-zu-Ende-verschlüsselt, das Geld unterstützt die Entwicklung von Home Assistant.

# Teil 3: Essensplan per Foto

Essensplan fotografieren → Home Assistant liest ihn → die Gerichte stehen im Kalender „Essensplan“ (mit Zubereitung, falls auf dem Plan). Gelesen wird **bei dir zu Hause** mit Tesseract – kein Cloud-Dienst, keine KI im Internet.

| Datei | Wofür |
|---|---|
| `fotoleser/` | die App „Familienplaner Fotoleser“ (liest das Foto) |
| `familienplaner/essensplan_foto.py` | schickt das Foto an den Fotoleser und rechnet die Daten aus |
| `packages/familienplaner_essensplan.yaml` | Abläufe: Foto per Telegram oder aus „Medien“ |
| `vorlage/` | Essensplan-Vorlagen zum Ausdrucken (1 und 2 Wochen) |

**Was der Fotoleser versteht:** gedruckt, getippt oder Screenshot – **keine Handschrift**. Wochentage am Zeilenanfang (`Montag …` oder `Mo …`). Entweder eine Tabelle mit Spalte **„Gericht“** (oder „Essen“), optional „Zubereitung“ / „Kurzanleitung“ / „Rezept“ – oder eine einfache Liste `Montag: Spaghetti`. Zwei Wochen untereinander gehen auch (jede mit eigener Überschrift „Gericht“). Am sichersten: eine der Vorlagen.
**Startdatum:** Schreib „ab 7.12.“ in die Bildunterschrift (bzw. in den Dateinamen). Ohne Datum gilt: heute, wenn Montag ist – sonst der nächste Montag. Der Import **ergänzt** nur, vorhandene Einträge bleiben.

## Einrichten
1. **App installieren** (Home Assistant OS): Einstellungen → **Apps** → Knopf **„App installieren“** (unten rechts) → im App-Store Menü **⋮** oben rechts → **„Repositorys“** → **„Hinzufügen“** → Adresse dieses Repos einfügen: `https://github.com/homelab-fuer-normalos/familienplaner` → **„Hinzufügen“**.
   Zurück im App-Store „Fotoleser“ suchen (steht unter „Familienplaner (Homelab für Normalos)“) → öffnen → **„Installieren“** (wird auf deinem Gerät gebaut, dauert ein bis ein paar Minuten) → **„Starten“**. „Beim Systemstart starten“ ist schon an.
   *Home Assistant als Docker-Container?* Dann statt der App: `docker build -t familienplaner-fotoleser fotoleser/` und `docker run -d --name fotoleser --restart unless-stopped --network host familienplaner-fotoleser`.
2. **Datei kopieren** – `essensplan_foto.py` in den Ordner `familienplaner` (gibt es schon, falls du in Teil 2 Drucken eingerichtet hast; sonst anlegen).
3. **Paket** – `packages/familienplaner_essensplan.yaml` in den Ordner `packages`, Home Assistant **neu starten**.

### Weg 1: per Telegram (braucht Teil 2)
4. Beim `@BotFather`: `/setprivacy` → deinen Bot wählen → **Disable**. Sonst bekommt der Bot Fotos aus der Gruppe gar nicht mit (Befehle wie `/liste` schon – deshalb ging Teil 2 ohne).
5. Den Bot danach **aus der Gruppe entfernen und neu hinzufügen** – erst dann gilt die Einstellung (so steht es bei Telegram: core.telegram.org/bots/features).
6. Foto vom Essensplan in die Gruppe schicken, z. B. mit Text `ab 7.12.` → nach bis zu einer halben Minute kommt die Vorschau → **„✅ Übernehmen“**.
   Datenschutz wie in Teil 2: Das Foto liegt dann auch bei Telegram.

### Weg 2: ohne Telegram (Home-Assistant-App)
4. Foto so benennen, dass der Name mit **„Essensplan“** beginnt – am besten gleich mit Startdatum, z. B. `Essensplan ab 7.12.jpg`.
5. In Home Assistant (Browser oder App): **Medien** → **„My media“** → **„Verwalten“** (oben rechts) → **„Medien hinzufügen“** → Foto auswählen.
6. Einstellungen → Automationen & Szenen → Reiter **Skripte** → bei **„Familienplaner – Essensplan aus Medien-Foto“** auf **⋮** → **„Ausführen“**. Nach etwa einer halben Minute steht das Ergebnis unter **Benachrichtigungen** (Glocke links unten).
   Gelesen wird immer das **neueste** Foto mit „Essensplan“ im Namen.

**Falsch gelesen?** Am Tablet auf der Seite „Essen“ das Gericht antippen und korrigieren. Bei ⚠️ war der Fotoleser unsicher.

# Teil 4: Andere Kalender einbinden – Apple, Google, Müll, Ferien, Geburtstage

Entstanden aus euren Kommentaren – danke! Ziel: Termine, die schon im iPhone- oder Google-Kalender stehen, landen automatisch auf dem Tablet, dazu Müllabfuhr, Schulferien und Geburtstage.

> Getestet mit Home Assistant 2026.11, Calendar Card Pro 6.1.1, Waste Collection Schedule 2.36.0.

**Was geht wohin?**

| Kalender | Am Tablet sehen | Am Tablet neu eintragen | Ändern/Löschen am Tablet |
|---|---|---|---|
| Lokal (Teil 1) | ✅ | ✅ | ✅ |
| Apple/iCloud (CalDAV) | ✅ | ✅ | ❌ (am iPhone) |
| Google – offizielle Integration | ✅ | ✅ | nur Löschen |
| Google – geheime iCal-Adresse | ✅ | ❌ | ❌ |
| Müll, Ferien, Geburtstage | ✅ | – | – |

Home Assistant gleicht externe Kalender regelmäßig ab – ein neuer Termin am Handy kann ein paar Minuten brauchen, bis er am Tablet steht.

## Apple / iCloud
1. Auf **account.apple.com** ein **app-spezifisches Passwort** erstellen (Anleitung von Apple: https://support.apple.com/de-de/102654). Braucht Zwei-Faktor-Schutz für den Apple Account.
2. Home Assistant: Einstellungen → Geräte & Dienste → Integration hinzufügen → **„CalDAV“**.
   URL `https://caldav.icloud.com`, Benutzername = deine Apple-ID (E-Mail), Passwort = das app-spezifische Passwort.
3. CalDAV holt **alle** iCloud-Kalender und auch die **Erinnerungen**. Was du nicht brauchst, abschalten: bei CalDAV auf „… Entitäten“ → Eintrag → Zahnrad → Schalter **„Aktiviert“** aus → „Aktualisieren“.
4. Tipp: Den Eintrag (heißt wie deine E-Mail) über ⋮ → „Umbenennen“ z. B. in „iCloud“ umbenennen.

## Google – zwei Wege
**Weg 1: nur anzeigen (5 Minuten)**
1. Google Kalender am Computer → Einstellungen → links den Kalender anklicken → **„Kalender integrieren“** → Link unter **„Privatadresse im iCal-Format“** kopieren (Hilfe: https://support.google.com/calendar/answer/37648).
2. Home Assistant: Integration **„Externer Kalender“** → Kalendername z. B. `Google Familie`, Link unter „Kalender-URL“ einfügen.
   Den Link wie ein Passwort behandeln. Weitergegeben? In Google auf „Zurücksetzen“.

**Weg 2: offizielle Integration (am Tablet eintragen)**
1. Google Cloud Console: Projekt anlegen, „Google Calendar API“ aktivieren, OAuth-Zugang vom Typ **Webanwendung** mit Weiterleitungs-Adresse `https://my.home-assistant.io/redirect/oauth`. Genaue Schritte: https://www.home-assistant.io/integrations/google/
   Zielgruppe auf **„App veröffentlichen“** stellen – sonst läuft die Anmeldung nach 7 Tagen ab. Die Warnung „App nicht von Google überprüft“ ist bei eigenem Projekt normal.
2. Home Assistant: Integration **„Google Kalender“** → Client-ID und Client-Secret eintragen → bei Google anmelden.
   **Falle:** Landet die Weiterleitung auf einer Adresse, die nicht lädt, prüfe die Adresse in der Adresszeile (z. B. Port) – sie muss die sein, unter der du Home Assistant gerade im Browser offen hast.
3. Auch hier kommen **alle** Google-Kalender – nicht benötigte wie bei Apple abschalten.

## Person auf iCloud/Google umstellen (ohne YAML)
Das Dashboard und „Termin eintragen“ benutzen `calendar.mama`, `calendar.papa` usw. Statt Dateien zu ändern, gibst du dem neuen Kalender einfach diesen Namen:
1. Einstellungen → Geräte & Dienste → Reiter **Entitäten** → alten lokalen Kalender suchen (z. B. „Mama“) → Zahnrad:
   Name `Mama (alt)`, Entitäts-ID `calendar.mama_alt`, **„Aktiviert“ aus** → „Aktualisieren“.
2. Den iCloud-/Google-Kalender suchen → Zahnrad: Name `Mama`, Entitäts-ID `calendar.mama` → „Aktualisieren“.
3. Bei beiden im Feld **„Kalenderfarbe“** die Dashboard-Farbe eintragen, damit auch die Monatsansicht passt:
   Familie `#4FB3A9` · Mama `#F06292` · Papa `#5C9DFF` · Mia `#B388FF` · Leo `#FFB74D` · Essensplan `#81C784` · Ferien `#FFD54F` · Müll `#A1887F` · Geburtstage `#FF8A80`.

Alte Termine bleiben im abgeschalteten Kalender erhalten – wieder einschalten genügt.

## Schulferien
Integration **„Externer Kalender“**, Kalendername `Schulferien` (→ `calendar.schulferien`), Kalender-URL für dein Bundesland, z. B. Berlin:
`https://www.feiertage-deutschland.de/kalender-download/ics/schulferien-berlin.ics`
Andere Bundesländer: https://www.feiertage-deutschland.de/kalender-download/ (Termine vorher mit deinem Bundesland vergleichen).

## Müllabfuhr – zwei Wege
Ziel ist ein Kalender mit der Entitäts-ID **`calendar.muell`** (umbenennen wie oben).

**Weg 1: Kalender-Link oder -Datei deiner Gemeinde**
- Gibt es einen **Link zum Abonnieren**: Integration „Externer Kalender“, Name `Müll`.
- Gibt es nur eine **Datei zum Herunterladen** (.ics): Integration „Lokaler Kalender“ → Kalendername `Müll`, bei „Anfangsdatenbestand“ **„Eine iCalendar-Datei (.ics) hochladen“** wählen. Nachteil: Nach Ablauf (meist Jahresende) neue Datei holen.

**Weg 2: Waste Collection Schedule (holt die Termine automatisch)**
1. Marketplace → suchen nach „Waste Collection Schedule“ (in der Liste: „Hacs Waste Collection Schedule“) → Installieren → **Einrichten**.
2. Land wählen, dann bei „Quelle“ deinen Abfallbetrieb (z. B. „Berliner Stadtreinigungsbetriebe (bsr_de)“), die abgefragten Angaben eintragen – was dein Anbieter braucht, steht in der im Fenster verlinkten Anleitung. Kalendertitel z. B. `Müllabfuhr`.
3. Den neuen Kalender in `calendar.muell` umbenennen.

Steht bei dir **„Unbekannter Müll (…)“**? Dann kennt das Modul eine Abfallart deines Anbieters noch nicht (bei der BSR z. B. „BM“ an Gewerbe-Adressen) – ist gemeldet.

## Geburtstage – zwei Wege
- **Mit Google (offizielle Integration):** Sie bringt den Kalender **„Geburtstage“** (aus deinen Google-Kontakten) mit – einfach aktivieren und in `calendar.geburtstage` umbenennen.
- **Ohne Google:** „Lokaler Kalender“ → Name `Geburtstage` (→ `calendar.geburtstage`). Geburtstag als ganztägigen Termin eintragen und **jährlich wiederholen** lassen.

## Feiertage (nicht im Video – Wunsch aus den Kommentaren)
Geht ganz ohne Link, Home Assistant bringt das mit:
1. Einstellungen → Geräte & Dienste → Integration hinzufügen → **„Feiertag“** suchen (englisch „Holiday“).
2. Land **Deutschland** (ist meist schon gewählt), im nächsten Schritt bei **„Landesteil“** dein Bundesland wählen – sonst fehlen die Feiertage deines Landes (in Bayern z. B. Heilige Drei Könige, Fronleichnam, Allerheiligen).
3. Der neue Kalender heißt z. B. `calendar.deutschland_by` – in **`calendar.feiertage`** umbenennen (wie oben bei Mama/Papa), Kalenderfarbe z. B. `#90A4AE`.
4. Er ist **nicht** in der `dashboard.yaml` – selbst ergänzen, siehe „Ins Dashboard“ (`calendar.feiertage`, Farbe `#90A4AE`, Symbol `mdi:flag-variant`).

## Ins Dashboard
- **Neue `dashboard.yaml`** (wie in Teil 1 Schritt 6 einfügen): Ferien, Müll und Geburtstage sind schon drin – in der Termine-Liste, der Woche, dem Monat und als Zeilen links („Hausmüll morgen“, „Oma Erika in 10 Tagen“).
- **Eigenes Dashboard angepasst?** Dann im Raw-Konfigurationseditor bei jedem `calendar.essensplan` darunter ergänzen:
  ```yaml
      - entity: calendar.schulferien
        color: var(--primary-text-color)
        accent_color: '#FFD54F'
        label: mdi:beach
      - entity: calendar.muell
        color: var(--primary-text-color)
        accent_color: '#A1887F'
        label: mdi:trash-can
      - entity: calendar.geburtstage
        color: var(--primary-text-color)
        accent_color: '#FF8A80'
        label: mdi:cake-variant
      - entity: calendar.feiertage   # nur wenn eingerichtet (Feiertage)
        color: var(--primary-text-color)
        accent_color: '#90A4AE'
        label: mdi:flag-variant
  ```
  (das ist die Form der Termine-Listen; in der Woche heißt es `name:` + `color:`, im Monat nur `- calendar.muell` usw. – am einfachsten vergleichen mit `dashboard.yaml`).
- **Einen der drei Kalender gar nicht eingerichtet?** Termine-Liste und Woche überspringen ihn einfach; nur die **Monatsansicht** zeigt dann „Termine konnten nicht abgerufen werden“ – dort die Zeile löschen.

# Teil 5: Kinder-Modus – jeder mit eigener PIN, Fremdes nur mit Freigabe

Entstanden aus euren Kommentaren unter Teil 1 – danke! Jede Person meldet sich am Tablet mit ihrer **eigenen PIN** an. Die Regel: **Eigenes ändert jeder selbst – Fremdes nur mit Zustimmung.**

| Was | direkt ändern darf | alle anderen |
|---|---|---|
| eigener Kalender, eigene Aufgaben | die Person selbst (auch Kinder) | Anfrage, freigeben kann nur der Besitzer – oder er meldet sich kurz selbst an |
| Kalender und Aufgaben der Kinder | das Kind **und** die Eltern | Anfrage an Kind oder Eltern |
| Gemeinsames: Familie, Essensplan, Einkaufsliste, Familien-To-dos | Eltern | Kinder fragen, Eltern geben frei |
| niemand angemeldet | – | alles **anschauen**, nichts ändern |

Anfragen landen auf einer **Warteliste** und werden am Tablet oder per **Telegram** (✅ / ❌) freigegeben – aber nur von dem, dem es gehört. Nach 3 Minuten ohne Eingabe meldet sich das Tablet von selbst ab.
Eigene Termine **ändern oder löschen**: Seite „Anmelden“ → „Meine Termine“ (dort stehen nur die Kalender, die du direkt ändern darfst).

Dazu: 3× falsche PIN → Tastenfeld 1 Minute gesperrt (mit Telegram-Hinweis). Der Kinder-Modus lässt sich von den Eltern jederzeit ausschalten.

**Ehrlich gesagt:** Das ist ein Schutz gegen Quatsch am Familien-Tablet, kein Tresor. In Home Assistant kann man keine Rechte pro Liste oder Kalender vergeben (nur „Administrator“ ja/nein) – wer einen eigenen Home-Assistant-Zugang hat, kommt an alles heran. Darum: Kinder bekommen **keinen** eigenen Home-Assistant-Zugang, das Tablet nutzt den Tablet-Benutzer aus Teil 1 („Administrator“ aus).

## Neue und geänderte Dateien
| Datei | Was |
|---|---|
| `packages/familienplaner_kinder.yaml` | **neu** – PIN, Warteliste, Freigabe, Telegram-Knöpfe |
| `dashboard.yaml` / `dashboard_tablet2.yaml` | neue Seite „Anmelden“; Listen und Kalender sind gesperrt, solange niemand angemeldet ist |
| `packages/familienplaner_telegram.yaml` (Teil 2) | Kinder-Befehle `/e` gehen auf die Warteliste, Kinder haken nur eigene Aufgaben ab |
| `packages/familienplaner_essensplan.yaml` (Teil 3) | „Übernehmen“ beim Foto-Essensplan nur durch Eltern |

Ohne das neue Paket verhalten sich Dashboard und Pakete genau wie vorher.

## Einrichten
1. **PINs festlegen** – mit dem File editor die Datei `secrets.yaml` öffnen (liegt schon im Konfigurationsordner) und unten anfügen:
   ```yaml
   familienplaner_pins:
     Mama: "1234"
     Papa: "5678"
     Mia: "1111"
     Leo: "2222"
   ```
   Genau **4 Ziffern**, immer **in Anführungszeichen** (sonst wird aus `0123` die Zahl 83). Jede PIN nur einmal vergeben. Die Namen müssen genauso geschrieben sein wie im Familienplaner.
   **Wichtig:** Zuerst diesen Eintrag, dann das Paket. Fehlt der Eintrag, meldet „Konfiguration prüfen“ den Fehler `Secret familienplaner_pins not defined` – dann nicht neu starten, sondern den Eintrag ergänzen.
2. **Wer ist Eltern, wer Kind?** – in `packages/familienplaner_kinder.yaml` oben bei „Familienplaner Personen“:
   ```yaml
   eltern: "{{ {'Mama': 0, 'Papa': 0} }}"
   kinder: "{{ {'Mia': 0, 'Leo': 0} }}"
   ```
   Die `0` ist die Telegram-Nummer (siehe Schritt 5). Ohne Telegram einfach `0` lassen.
   Darunter steht `eltern_duerfen_kinder: "{{ true }}"` – Eltern schreiben direkt in Kalender und Aufgaben der Kinder. Mit `false` muss auch dafür das Kind zustimmen.
3. **Dateien kopieren** – `familienplaner_kinder.yaml` in den Ordner `packages`. Wer Teil 2 und 3 nutzt: auch die neuen Fassungen von `familienplaner_telegram.yaml` und `familienplaner_essensplan.yaml` drüberkopieren.
   Dann Einstellungen → Werkzeuge → YAML → „Konfiguration prüfen“ – erst wenn dort kein Fehler gemeldet wird, Home Assistant **neu starten**.
4. **Dashboard** – die neue `dashboard.yaml` wie in Teil 1 Schritt 6 einfügen (zweites Tablet: `dashboard_tablet2.yaml`).
   Danach ist der Kinder-Modus noch **aus**. Einschalten: Seite „Anmelden“ → rechts unter „Eltern“ den Schalter **Kinder-Modus** an (solange er aus ist, braucht das keine PIN). Ab dann ist das Tablet gesperrt; ausschalten geht nur noch nach Anmeldung mit einer Eltern-PIN.
5. **Telegram (freiwillig, braucht Teil 2)** – jede Person schreibt dem Bot (oder in die Familiengruppe) `/ich`. Der Bot antwortet mit der eigenen Telegram-Nummer. Diese Nummer in Schritt 2 statt der `0` eintragen, dann Einstellungen → Werkzeuge → YAML → „Template-Entitäten“ antippen (lädt neu).
   Ab dann: Anfragen kommen mit ✅/❌-Knöpfen in die Gruppe, dabei steht, wer freigeben darf. Tippt jemand anderes, sagt der Bot freundlich nein. Wer gar nicht eingetragen ist, darf nichts direkt ändern und nichts freigeben.
6. **Tablet-Adresse ergänzen** – in Fully Kiosk die Startseite um `&hide_search&hide_assistant` erweitern:
   `http://<deine-home-assistant-adresse>:8123/dashboard-familienplaner/heute?hide_sidebar&hide_search&hide_assistant`
   Damit verschwinden oben Suche und Sprachassistent – sonst könnte man per Sprachbefehl an der Sperre vorbei Einträge anlegen.

## Alle Wege, auf denen man etwas ändern kann – und was der Kinder-Modus daraus macht
| Weg | ohne Anmeldung | angemeldet |
|---|---|---|
| Formular „Termin speichern“ / „Essen eintragen“ / „Auf eine Liste setzen“ | Hinweis „Bitte anmelden“ | eigenes direkt, sonst Warteliste |
| Listen (Einkauf, To-dos, Aufgaben): hinzufügen, abhaken, umbenennen, löschen | nur anschauen | nur Listen, die man direkt ändern darf – die anderen nur anschauen |
| Termine antippen (Termine-Liste, Monat) | Details ohne „Löschen“, Monat als Übersicht | genauso – ändern/löschen nur unter „Anmelden“ → „Meine Termine“ |
| Sprachassistent / Suche oben | ausgeblendet (Schritt 6) | ausgeblendet |
| Telegram `/e`, Abhaken, Foto übernehmen | – | wie am Tablet: eigenes direkt, sonst Warteliste bzw. nein |

## Anpassen
- **Mehr oder andere Personen:** Namen per Suchen & Ersetzen wie in Teil 1 – jetzt zusätzlich in `familienplaner_kinder.yaml` und `secrets.yaml`. Neue Person: in `secrets.yaml` eine PIN, in Schritt 2 bei Eltern oder Kinder eintragen; im Paket den Leo-Block bei „Familienplaner darf Aufgaben Leo“ und die Zeile `- Aufgaben Leo` kopieren; im Dashboard die Leo-Blöcke auf „Aufgaben“ und „Anmelden“ („Meine Termine“) kopieren.
- **Andere Abmelde-Zeit:** im Paket bei `familienplaner_abmelden` → `duration: "00:03:00"`.
- **Kinder-Modus ganz aus:** Schalter unter „Anmelden“ → „Eltern“. Dann ist alles frei wie vor Teil 5.

## Weiter geht's
- Ideen und Fragen gern in die Kommentare unter den Videos.

## Lizenz
MIT – siehe `LICENSE`. Nutzung auf eigene Verantwortung.
