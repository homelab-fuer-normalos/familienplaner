# Familienplaner Fotoleser

Liest einen fotografierten Essensplan und gibt die Gerichte an Home Assistant weiter – **komplett bei dir zu Hause**, ohne Cloud und ohne Konto. Teil 3 der Anleitung „Familienplaner selbst bauen“.

## So benutzt du die App
1. Installieren und **Starten** – mehr ist hier nicht einzustellen.
2. Dann im Repo-README unter „Teil 3“ weitermachen: Datei `essensplan_foto.py` und Paket `familienplaner_essensplan.yaml` kopieren, Home Assistant neu starten.

## Gut zu wissen
- Die App nimmt nur Anfragen von Home Assistant selbst an (Adresse `127.0.0.1`, Port 8742) – aus dem Heimnetz ist sie nicht erreichbar.
- Am besten klappt es mit den Vorlagen aus dem Ordner `vorlage/`. Gedruckt, getippt oder Screenshot geht, **Handschrift nicht**.
- Ein Foto dauert je nach Gerät etwa 20–60 Sekunden.
- Im Reiter **Protokoll** siehst du, ob Anfragen ankommen.

Fragen und Ideen: https://github.com/homelab-fuer-normalos/familienplaner
