# Protokoll App ↔ Leser (Stand 28.11.2026, Werkstatt N „Stufe 3“, Toolkit 2026-11-28a; zuerst R4-Leser 22.11.2026)

> **Neu in Stufe 3 (v1.89):** „Vorschlag machen“ im Leser (`digiVorschlagAn`, `digiLernen.vorschlag` herein; `digiVorschlag` hinaus;
> `digiVorschlagOk`/`digiVorschlagFehler` herein). Eine falsche Antwort öffnet das nächste Kapitel nicht mehr (unten, „Kapitel fertig“).

> **Neu in R9 (Sase, Punkt 9):** Schlüssel `lesen.k<n>` („Kapitel n gelesen“) in `digiFortschritt` und `digiFortschrittSetzen`, eine gemeinsame Regel für „Kapitel fertig“ (unten) und die Handy-Fassung der Abbildungen (`handy.<sprache>.json`, nur Lader ↔ Leser).

Der Leser (`lesen.html` der Hülle, `toolkit/reader/js/reader/`) steht in der App im Rahmen `iframe.lesen`. Er ruft **keine
Server-API** auf. Alles, was zwischen App und Leser geht, geht per `postMessage`. Dieses Blatt ist für die App-Werkstatt: was der
Leser schickt, was er annimmt, und was die App dafür bauen muss.

## Herkunft (beide Richtungen)

- **Leser → App:** nur, wenn der Leser in einem Rahmen steht (`parent !== window`) und die Herkunft des Elternfensters erlaubt ist:
  `location.ancestorOrigins[0]`, sonst Referrer, sonst `?app=`. Erlaubt ist die eigene Herkunft (`rahmen: offen`) oder gleiches
  Schema + gleicher Host mit anderem Port (`rahmen: eigen`, Leser-Eingang Port+3 bzw. https:10000). Gesendet wird an **genau diese
  Herkunft**, nie an `'*'`.
- **App → Leser:** angenommen wird nur, wenn `e.source === parent` **und** die Herkunft erlaubt ist (wie oben). Ein Popup, ein
  anderer Rahmen oder eine fremde Seite wird still ignoriert (Test `r4_leser` L19, `app_echt` „fremde Quelle“).
- Werte werden nur aus festen Listen übernommen (z. B. `genauigkeit ∈ gentle|standard|strict`, `schrift ∈ 1…4`); unbekannte Felder
  werden ignoriert. Keine Nachricht führt Code aus oder lädt etwas nach.

## Leser → App

| Nachricht | Wann | Inhalt |
|---|---|---|
| `{digiBereit: {nb, version, kapitel, protokoll: 1}}` | einmal, wenn der Leser steht | `kapitel` = Zahl der Kapitel. **Neu.** Danach darf die App `digiLernen`/`digiSprung` schicken. |
| `{digiFortschritt: {nb, version, stand, voll, gesamt}}` | beim Öffnen einmal `voll: true` (ganzer Stand); danach jede Änderung (250 ms gebündelt) | wie R2 (`schnittstelle-fortschritt.md`). **Neu im Stand je Aufgabe:** `versuche` (Zahl der Prüfungen), `zeit` (Sekunden an der Aufgabe, ≤ 7200), `fehler` (letzte Fehlerart ≤ 80 Zeichen, z. B. `vorzeichen`, `groessenordnung`, `knapp`, `tausch`, `grad`, `quadrat`, `falsche Auswahl`, bei Code der Python-Fehler `TypeError` oder der Satz der Prüfung). `gesamt` = Aufgaben, die mit den Übungs-Einstellungen sichtbar sind. |
| `stand["lesen.k<n>"] = {status: "gelesen"}` (in `digiFortschritt`) | **R9.** Ein Kapitel ohne Aufgabe der Einstellung gilt als fertig, wenn es gelesen ist: Kapitelende im Bild (der Kasten „Kapitel geschafft“ ragt ≥ 40 px herein) oder zum nächsten Kapitel weitergeblättert. Der Leser merkt es sich als `digichemjn.<id>.reader.gelesen.k<n>` = `1` und meldet es mit dem Stand (wie eine Aufgabe, mit `geaendert`); „Zurücksetzen“ schickt `null`. `n` = 1…999. |
| `{digiOrt: {nb, version, kapitel, seite, abschnitt, titel, von}}` | wenn sich die Lesestelle ändert (Kapitel- oder Abschnittswechsel), 1 s gebündelt | **Neu** für „Weitermachen bei …“. `kapitel` = 1…n oder `null` (Fazit, Quellen, Einführung), `seite` = `k3`, `fazit`, `quellen`, `einf`, `abschnitt` ∈ `text`, `abbildung`, `uebung`, `code`, `ende`, `glossar`; `von` = Zahl der Kapitel. **Unterschied zu den Nadeln:** hat kein `fx/fy`. Die heutige App nimmt `digiOrt` nur mit gültigem `fx/fy` (Nadeln, wenn „Bearbeiten“ an ist) — eine Ortsmeldung ohne `fx/fy` verwirft sie heute still; **App-Werkstatt:** `digiOrt` ohne `fx` als Lesestelle speichern (z. B. `ort.lesen` im Fortschritt, Server-Wunsch 2 im Bauplan). |
| `{digiOrt: {fx, fy, zelle: null, abschnitt, was, kapitel}}` | nur wenn die App `{digiStift: true}` geschickt hat und jemand in den Text klickt (nicht auf Knöpfe/Felder) | Nadeln (O1c), wie der Stand-in-Leser. `abschnitt` = „Kapiteltitel · uebung“. |
| `{digiZurueck: true}` | Klick auf „‹ Übersicht“ im Kopf | **Neu.** Die App zeigt dann die Notebook-Startseite. Der Knopf erscheint **nur**, wenn die App `digiLernen` geschickt hat (so steht er nie ohne Gegenseite da). |
| `{digiVorschlag: {bereich: "notebooks", baustein, text, element: {ort, selektor, text, bild}}}` | **Stufe 3.** Jemand hat im Leser „Vorschlag machen“ gewählt, eine Stelle angeklickt und Text geschrieben. Nur wenn die App ein Konto gemeldet hat (unten). | `ort` = `/lesen/<id>/<fassung>/<seite>[/<abschnitt>]` (ohne `?`/`#`, ≤ 300), `selektor` = CSS-Pfad im Leser (≤ 300), `text` = sichtbarer Text der Stelle (≤ 500, ohne `<`), `bild` = PNG als `data:image/png;base64,…` ≤ 300 KB (fehlt, wenn das Bild nicht ging), `baustein` = `leser:<id>:<seite>` (≤ 80), `text` (oben) ≤ 2000. Die App schickt es unverändert an `POST /api/vorschlaege` (Vertrag `werkstatt/wz/ABGABE/VERTRAG-vorschlag-element.md`) und antwortet mit `digiVorschlagOk`/`digiVorschlagFehler`. Der Leser selbst ruft keine Server-API. |
| ~~`{digiThema}`~~ | **Entfällt (29.11.2026, Runde 4).** Der Leser hat keinen Hell/Dunkel-Schalter mehr, schickt kein `digiThema` und schreibt `digi.thema` nicht mehr. |

## App → Leser

| Nachricht | Wirkung |
|---|---|
| `{digiLernen: {rechnen, code, genauigkeit, schrift, thema, sprache}}` | **Neu.** `rechnen`/`code` (bool): Rechen- bzw. Programmieraufgaben zeigen; beide `false` = nur lesen (alle Kapitel offen). `genauigkeit` ∈ `gentle`/`standard`/`strict` (Toleranz der Zahlen; `strict` ohne Hinweise). `schrift` ∈ 1…4 (Klein, Normal, Groß, Sehr groß). `thema` ∈ `dark`/`light`. `sprache` ∈ `de`/`en`. Alle Felder freiwillig. Danach: Aa-Menü nur noch Schrift + Erscheinung + ein Satz „Sprache, Übungen und Konto stellst du in der App ein.“; „‹ Übersicht“ erscheint. Der Leser merkt sich die Werte je Notebook (`…reader.app.lernen`), damit beim nächsten Öffnen nichts flackert, bis die App sie wieder schickt. |
| `{digiSprung: {kapitel, abschnitt}}` oder `{digiSprung: {seite, abschnitt}}` | **Neu.** Öffnet Kapitel `kapitel` (1…n) bzw. `seite` (`fazit`, `quellen`, `einf`, `k3`) am Abschnitt (`text`, `abbildung`, `uebung`, `code`, `ende`). Ein gesperrtes Kapitel zeigt seine Sperrseite (Grund + zwei Wege). Ohne `digiSprung` öffnet der Leser an der eigenen letzten Stelle (`…reader.ort`), beim ersten Mal in Kapitel 1. |
| `{digiThema: 'dark'\|'light'}` | **Runde 4 (29.11.2026): der einzige Weg zu hell/dunkel in der App.** Die App schickt es nach `digiBereit` (oder mit `digiLernen.thema`) **und bei jedem Wechsel ihres Schalters** (auch dem Wechsel „System“ → hell/dunkel). Ohne Nachricht liest der Leser in `lesen.html` `localStorage['digi.thema']` der App (gleicher Ursprung; `storage`/`digi-thema` wirken sofort), sonst folgt er der Umgebung wie außerhalb der App. |
| `{digiSprache: 'de'\|'en'}` | wie R2; schaltet die Wörter sofort (beide Sprachen stehen im Markup). Die App lädt bei einem Sprachwechsel den Rahmen ohnehin mit `&lang=` neu — dann kommen auch die Zahlen und Rückmeldungen des Kernels in der neuen Sprache. |
| `{digiStift: true\|false}` | wie R2 (Nadeln an/aus). |
| `{digiVorschlagAn: true\|false}` oder `digiLernen.vorschlag` | **Stufe 3.** `true` = dieses Konto darf Vorschläge machen: der Leser zeigt „Vorschlag machen“ (Kopf, am Handy unten). Ohne diese Nachricht (Leser allein, Lab, IDE, kein Konto) gibt es den Knopf nicht. |
| `{digiVorschlagOk: {id}}` / `{digiVorschlagFehler: {grund}}` | **Stufe 3.** Antwort der App auf `digiVorschlag`: der Leser zeigt „Danke …“ bzw. „Das hat nicht geklappt …“ im Feld. |
| `{digiFortschrittSetzen: {nb, stand}}` | wie R2; neu werden `versuche`, `zeit`, `fehler` im Stand mit übernommen. Je Aufgabe gewinnt der neuere `geaendert`; kein Echo. |
| `{digiFortschrittSetzen: {nb, stand: {"lesen.k<n>": {stand: {status: "gelesen"} \| null, geaendert}}}}` | **R9.** „gelesen“ aus dem Konto (anderes Gerät) bzw. zurückgesetzt; je Schlüssel gewinnt der neuere `geaendert`, wie bei Aufgaben. Andere Werte als `{status: "gelesen"}` oder `null` ignoriert der Leser. |

## Was die App-Werkstatt bauen muss (Gegenseite)

1. Beim `load` des Lese-Rahmens (oder nach `digiBereit`): `rahmenPost(f, {digiLernen: {…}})` mit den Einstellungen fürs Lernen
   aus dem Profil (Konzept 2.2), danach optional `{digiSprung: {kapitel, abschnitt}}` aus „Weitermachen bei …“.
2. `digiOrt` **ohne** `fx` als Lesestelle merken (je Konto und Notebook; für die Startseite „Weitermachen — Kapitel 3, bei der
   Übung“). Mit `fx/fy` bleibt es die Nadel wie heute.
3. `digiZurueck` → Notebook-Startseite (Konzept 2.1) zeigen.
4. **Runde 4:** `{digiThema: 'dark'|'light'}` an den Lese-Rahmen schicken: nach `digiBereit` und bei jedem Wechsel des App-Schalters (bei „System“ den aufgelösten Wert, auch wenn das System wechselt). Aus dem Leser kommt kein `digiThema` mehr.
5. `versuche`/`zeit`/`fehler` kommen schon heute über `/api/fortschritt` an (gemessen: `app_echt.py`, POST trägt `versuche`).

## Gemessen (`werkzeuge/app_echt.py`, echte App `$S/neu22/server`, Testkonto, Desktop + iPhone 13, `rahmen: offen` und `eigen`)

Ergebnis: **56 von 56** Punkten grün (je 28 bei `offen` und `eigen`). Bilder `bilder/nachher-app-*.png`. Siehe `messung.json` → `app_echt`: Leser startet im Lese-Rahmen der App (Reiter „Lesen“), Herkunft wie eingestellt, sandbox laut
Befund O1, 0 Seitenfehler, 0 CSP-Meldungen; `digiBereit`, `digiFortschritt` (voll), `digiOrt` kommen an; Thema der App wirkt;
gelöste Aufgabe liegt mit `versuche` auf dem Server; `digiLernen`, `digiSprung`, `digiZurueck` wirken (App-Seite mit
`rahmenPost` nachgestellt); eine fremde Quelle wird nicht angenommen.


## „Kapitel fertig“ — eine Regel für Leser und App (R9, Sase 24.11.2026)

Ein Kapitel ist **fertig**, wenn **alle seine Aufgaben der Einstellung** gelöst oder übersprungen sind: die Rechenaufgabe (wenn „Rechnen“ an ist)
und die Programmieraufgaben (wenn „Programmieren“ an ist). Ein Kapitel **ohne** solche Aufgabe (auch: beides aus = nur lesen) ist fertig, wenn es
**gelesen** ist (`lesen.k<n>`). Eine falsche Antwort macht ein Kapitel nicht fertig und **öffnet das nächste nicht** (Stufe 3, 28.11.2026; vorher öffnete sie es). Offen wird es mit gelöst oder übersprungen (auch: Lösung angesehen). Nur im Leser; im Lab bleibt es, wie es ist. Programmieraufgaben wie bisher.
- Leser: `toolkit/reader/js/reader/11-gating.js` `kapFertig()`. App: `app.html` `kapStand()` mit den Aufgaben je Kapitel aus der Startseite des Servers
  (`/api/lesen?start=1` → `start.kapitel[i].rechnen` = Schlüssel der Rechenaufgabe oder `""`, `.code` = Liste der Programmieraufgaben).
- Server: `/api/fortschritt` nimmt `lesen.k<n>` nur mit `{"status": "gelesen"}` oder `null` (sonst 400) und zählt es nirgends als Aufgabe
  (Übersicht, Kurs-Statistik, Zahlen). Ohne Konto bleibt „gelesen“ im Browser.
- Beispiel ML (13 Kapitel, 6 Programmieraufgaben, keine Rechenaufgabe): am Anfang 0 von 13, nach dem Lesen von Kapitel 1 dann 1 von 13.

## Abbildungen am Handy (R9, nur Hülle ↔ Inhaltspaket, keine Nachricht)

Jede Abbildung trägt `data-hk="<10 Zeichen>"` (sha1 ihrer Desktop-Fassung). Für breite Abbildungen legt der Bau eine Handy-Fassung (4,0 Zoll breit,
Felder untereinander) in `dist/inhalt/<id>/<v>/handy.<sprache>.json` (`{"format": "digichemjn-handy/1", "anzahl", "z": base64(zlib(JSON))}`).
Der Lader holt sie nur bei `(max-width: 760px)`; der Leser tauscht dann in `zeigeFrame()` das SVG. Ein Regler, der live mit Python zeichnet,
bekommt am Handy `_NBRW_HANDY_JETZT = True` und gibt gleich die Handy-Fassung zurück. Am Desktop ändert sich nichts.


## Stufe 3 (28.11.2026): was die App dafür bauen muss (Werkstatt Z)
1. `digiLernen` um `vorschlag: true` ergänzen, wenn `/api/ich` ein Konto meldet (nicht `gast`), sonst `false` — oder getrennt `{digiVorschlagAn: true}` schicken.
2. Auf `{digiVorschlag: {…}}` aus dem Lese-Rahmen (Herkunft prüfen wie bei `digiFortschritt`): `POST /api/vorschlaege` mit `bereich`, `baustein`, `text`, `element` wie geliefert; danach `rahmenPost(f, {digiVorschlagOk: {id}})` bzw. `{digiVorschlagFehler: {grund}}`.
3. Den eigenen Nadel-Weg im Leser-Rahmen (`digiStift`) nicht zusätzlich als „Vorschlag“ anbieten (nichts doppelt).
4. `kapStand()`: eine falsche Rechenaufgabe öffnet das nächste Kapitel nicht (wie der Leser).


## Runde 4 (29.11.2026): hell und dunkel nur aus der Umgebung
- Kein Schalter mehr im Notebook: der Leser (Aa-Fenster) und die Lab-Fassung (◐, Taste D, Favorit, Einstellung) haben keinen.
- Außerhalb der App folgt der Leser der Umgebung, in dieser Reihenfolge: `body[data-jp-theme-light]` (JupyterLab, Lite, Notebook 7;
  auch an der Elternseite eines Ausgabe-iframes), `body.vscode-dark|vscode-light|vscode-high-contrast(-light)` bzw.
  `--vscode-editor-background`, Colab `html[theme]` bzw. `--colab-primary-surface-color`, sonst `prefers-color-scheme`.
  Wechsel zur Laufzeit: MutationObserver (body, html) und `matchMedia('(prefers-color-scheme: dark)')`.
- In der App: `{digiThema}` der App (siehe oben) geht vor; ohne Nachricht `digi.thema` der App; erst dann die Umgebung.


## Runde 5 (29.11.2026): ein Vorschlagsweg in der App, Bausteine
**Leser → App**
| Nachricht | Wann | Inhalt |
|---|---|---|
| `{digiVorschlagStartOk: true}` | einmal beim Laden, nur im Rahmen der App (geprüfte App-Herkunft) | Der Leser versteht `{digiVorschlagStart}`. Die App darf ihren Stift „Vorschlag machen“ auch im Lesemodus zeigen. Ab dieser Meldung zeigt der Leser **keinen eigenen Knopf** „Vorschlag machen“ (Kopf und Leiste unten am Handy). |
| `{digiVorschlag: {bereich: "notebooks", baustein, text, element: {ort, selektor, text, baustein, name, bild}}}` | wie Stufe 3 | **Neu im Element:** `baustein` = allgemeiner Schlüssel (`nb-titel`, `nb-kapitel`, `nb-absatz`, `nb-abbildung`, `nb-uebung`, `nb-code`, `nb-formel`, `nb-gliederung`; Namen in `bausteine.json`, Patch: `patch/bausteine-leser.json`), `name` = allgemein, dann konkret, ≤ 120 Zeichen (z. B. „Abbildung: ‚2.1 Punkt, Länge und Winkel‘“, „Übung: ‚Kapitel 3, Übung 1‘“, „Absatz in Kapitel 2“, „Notebook-Titel: ‚Komplexe Zahlen‘“, „Kapitel: ‚Über dieses Notebook‘“, „Gliederung“). Jedes wählbare Element trägt während der Auswahl `data-baustein`. |

| ~~`{digiRueckmeldung}`~~ | **Entfällt (Sase 29.11., 06:09):** keine Rückmeldungszeile am Kapitelende, Feedback nur über „Vorschlag machen“. | — |

**App → Leser**
| Nachricht | Wirkung |
|---|---|
| `{digiVorschlagStart: true}` | Startet die Auswahl, als hätte man den Knopf „Vorschlag machen“ gedrückt (Hinweis, Hover, Klick öffnet das Feld, Esc bricht ab). Nur von der App (gleiche Herkunftsprüfung wie `digiVorschlagAn`) und nur, wenn vorher `{digiVorschlagAn: true}` bzw. `digiLernen.vorschlag: true` kam; sonst ohne Wirkung. |

**Was die App (Z) und der Server (K) dafür brauchen**
1. App: nach `{digiVorschlagStartOk: true}` ihren Stift auch im Lesemodus zeigen; ein Klick schickt `{digiVorschlagStart: true}` an den Lese-Rahmen.
2. Server: `element_pruefen` muss `baustein` (Schlüssel aus `bausteine.json`, ≤ 40 Zeichen) und `name` (≤ 120 Zeichen, kein `<`) annehmen. **Heute (Stand Werkstatt K/Z) gibt ein unbekannter Element-Schlüssel 400.** Bis das umgestellt ist, kommt ein Vorschlag aus dem Leser mit Baustein nicht an.
3. Außerhalb der App (Download, Lab, IDE) gibt es weder Knopf noch Stift: dort kommt kein `{digiVorschlagAn: true}`, es gibt keinen Server.
4. Gemeinsamer Token `--dv-gold` (Markierung „Vorschlag machen“, Werte von K): hell `#9a6b00` (4,4 : 1 auf `#f6f7f9`), dunkel `#e8b730` (10,0 : 1 auf `#101318`); Schein `rgba(…, .28)` hell, `.38` dunkel.


## Runde 6 (29.11.2026): Hinweis im Kopf, Feld wie im Katalog
- `{digiVorschlagStart: true}` startet die Auswahl **mit** dem Hinweis des Lesers (im Kopf des Lesers, eine Zeile, verdeckt nichts).
  `{digiVorschlagStart: {hinweis: false}}` startet sie **ohne** — für den Fall, dass die App schon einen eigenen Hinweis zeigt (nicht
  doppelt). Esc und Abbrechen wirken in beiden Fällen; die Tastatur liegt danach im Leser.
- Das Feld sieht aus wie im Katalog (Werkstatt K): Kopf „Vorschlag machen“, darunter nur der Typ der Stelle („Absatz“, „Abbildung“,
  „Übung“ … = allgemeiner Name des Bausteins), Platzhalter „Was soll sich hier ändern?“, Knöpfe rechts: Abbrechen, Senden.
- Kein Schalter hell/dunkel im Leser; der Leser folgt `{digiThema}` der App (Runde 4). Der Schalter der App darf im Lesemodus bleiben.

## Runde 6 Leser (10.12.2026, Werkstatt N): der Kopf der App beim Lesen

Sase 10.12.: Der Leser nutzt die ganze Seitenbreite, der Kopf sieht aus wie auf dem Schreibtisch (gleiche Höhe, Stift, Thema, Konto rechts am Rand), ✕ in der Ecke führt zum Schreibtisch. Den Kopf zeigt die App (Werkstatt A, stufe3v-app); der Leser blendet seinen eigenen dann aus.

| Richtung | Nachricht | Wirkung |
|---|---|---|
| App → Leser | `{digiKopfApp: true}` | Der Leser blendet seinen Kopf aus (`.l-appkopf`, `--kopf: 0`) und nutzt die ganze Höhe. Mehrfach schicken schadet nicht. |
| Leser → App | `{digiKopfAppOk: true}` | Antwort darauf. Erst dann lässt die App ihren Kopf im Lesemodus stehen (ein älterer Leser antwortet nicht → kein doppelter Kopf). |
| App → Leser | `{digiLeserOeffne: 'suche' \| 'inhalt' \| 'aa'}` | Die Knöpfe Suchen, Inhalt und Aa im Kopf der App. `suche` öffnet die Suche, `aa` Schrift und Erscheinung. `inhalt`: ist das Inhaltsverzeichnis links zu sehen (ab 1181 px), klappt es ein bzw. wieder auf (`.l-ohne-inhalt`); sonst öffnet sich das Inhalt-Blatt. Andere Werte werden ignoriert. |

Geprüft wie alle Nachrichten: nur vom Elternfenster aus App-Herkunft (`vonApp`). Keine neuen Daten, keine Server-API.
