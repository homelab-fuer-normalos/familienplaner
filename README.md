# Familienplaner für Home Assistant – Teil 1: Das Tablet-Dashboard

Dateien zum Video **„Familienplaner selbst bauen – Teil 1“** von *Homelab für Normalos*.
Termine der ganzen Familie, Essensplan, Einkaufsliste und Aufgaben auf einem Wand-Tablet – lokal in Home Assistant, ohne Abo.

> Getestet mit Home Assistant 2026.11. Beispielfamilie: Mama, Papa, Mia und Leo.

## Inhalt

| Datei | Wofür |
|---|---|
| `packages/familienplaner.yaml` | Eingabefelder und Abläufe („Termin speichern“, „Essen eintragen“) |
| `themes/familienplaner.yaml` | Farbschema |
| `dashboard.yaml` | das Dashboard (6 Seiten: Heute, Woche, Monat, Aufgaben, Essen, Eintragen) |
| `packages/familienplaner_tablet2.yaml` + `dashboard_tablet2.yaml` | nur für ein **zweites Tablet** (eigene Eingabefelder) |

## Schritt für Schritt

1. **Erweiterungen installieren** – Einstellungen → Marketplace (bei älteren Versionen: HACS):
   Mushroom, Layout Card, card-mod, Calendar Card Pro, Week Planner Card, Kiosk Mode. Danach Seite neu laden.
   Meldung „GitHub-Limit erreicht“? Kein Fehler – etwas später weitermachen.
2. **Kalender anlegen** – Einstellungen → Geräte & Dienste → Integration hinzufügen → „Lokaler Kalender“:
   `Familie`, `Mama`, `Papa`, `Mia`, `Leo`, `Essensplan`.
3. **Listen anlegen** – gleiche Stelle, Integration „Lokales To-do“:
   `Einkaufsliste`, `Familien-To-dos`, `Aufgaben Mama`, `Aufgaben Papa`, `Aufgaben Mia`, `Aufgaben Leo`.
4. **Schulferien (optional)** – Integration „Externer Kalender“ mit einem Ferien-Kalender (ICS-Link) für dein Bundesland, Name `Schulferien`.
   Danach in `dashboard.yaml` unter den Kalendern (bei `calendar.essensplan`) einen Eintrag `calendar.schulferien` ergänzen – fehlt der Kalender, aber der Eintrag steht drin, zeigt die Termine-Karte nur einen Fehler.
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

## Weiter geht's
- Ideen und Fragen gern in die Kommentare unter den Videos.

## Lizenz
MIT – siehe `LICENSE`. Nutzung auf eigene Verantwortung.
