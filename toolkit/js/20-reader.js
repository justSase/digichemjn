/* R4 (22.11.2026, Werkstatt R4-Leser) — DER LESER. Ersetzt das Lesefenster von E26–R2 (Deckblatt, Modus-Wahl, Start,
   Werkzeugspalte, Zeitleiste, Schubladen). Konzept und Bauplan: werkstatt/r3-notebook/ABGABE/{KONZEPT,BAUPLAN}.md.
   Was bleibt wie bisher (Verträge): die Lesefassung (.nbreading, E26) als Quelle; Aufgaben .nbrw-task[data-kind][data-task]
   [data-st][data-a], Code .nbrw-copy[data-check][data-guard], Regler .nbrw-slider[data-z]; Schlüssel digichemjn.<id>.reader.*
   (task. code. hint. dset. src); Fortschritt per postMessage (digiFortschritt / digiFortschrittSetzen, R2) mit
   Herkunftsprüfung; Pyodide nur im Browser (eigener Server in lesen.html, sonst jsDelivr); nie eine Server-API.
   Neu: der Leser öffnet im Text an der letzten Stelle. Kopf: ‹ Übersicht · Suchen · Inhalt · Aa. Kapitel als Seiten
   (#k3, #k3-uebung …), Inhaltsverzeichnis mit Abschnitten und Fortschritt, Randnotizen (Quellen, Glossar; am Handy
   aufklappbare Fußnoten), Abbildungen mit großen Zahlen und Reglern (am Handy neu beschriftet: Text ≥ 14 px),
   Übungen mit Rückmeldung je Feld, Hinweisen in Stufen, Überspringen, Lösung; Programmieraufgaben mit Editor, Ausgabe und
   Prüfliste; gesperrte Kapitel mit Grund und zwei Wegen; „Kapitel geschafft“; Suche; Tastatur (← → / Esc).
   App ↔ Leser (ABGABE/protokoll-app-leser.md): {digiLernen}, {digiSprung}, {digiThema}, {digiSprache}, {digiStift},
   {digiFortschrittSetzen} herein; {digiBereit}, {digiOrt}, {digiZurueck}, {digiFortschritt} hinaus — nur Elternfenster und
   App-Herkunft, nie '*'. Im Lab (JupyterLab/Notebook 7 mit unseren Widgets) startet der Leser nicht (hosted, wie bisher). */
(function () {
  var V = '__NBREADV__', ID = '__NBREADID__';
  var me = document.currentScript, root = null;
  if (me) { var p0 = me.previousElementSibling; if (p0 && p0.classList && p0.classList.contains('nbreading')) root = p0; }
  if (!root && me && me.closest) root = me.closest('.nbreading');
  if (!root) { var all0 = document.querySelectorAll('.nbreading:not([data-nbrw])'); root = all0.length ? all0[all0.length - 1] : null; }
  if (!root || root.getAttribute('data-nbrw')) return;
  var D = root.ownerDocument, W = D.defaultView;
  var HOSTED = '.jp-NotebookPanel,.jp-Notebook,#notebook';
  function hosted() { return !!(root.closest && root.closest(HOSTED)) || (!!D.querySelector(HOSTED) && !!D.querySelector('.acc-root,.nb-live')); }
  if (hosted()) return;
  root.setAttribute('data-nbrw', V);
  var HULL = !!(W.DIGICHEMJN && D.documentElement.hasAttribute('data-nbl'));
  var RM = false; try { RM = W.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  // ---------------------------------------------------------------- Speicher
  var K = 'digichemjn.' + (ID || 'nb') + '.reader';
  // Stufe 9g (20.12.2026, Sase): Gäste prüfen im Browser; Ergebnis, Hinweise, Eingaben und „gelesen“ bleiben nur bis zum Neuladen
  // (MEM, nicht localStorage). Die Lesestelle (ort), eigener Code (src) und Einstellungen bleiben im Browser wie bisher.
  var MEM = null;
  function nurSpeicher(k) { return !!MEM && /^(task|code|hint|dset|zahl|eingabe|gelesen)\./.test(k); }
  function load(k, d) { if (nurSpeicher(k)) return k in MEM ? MEM[k] : d; try { var v = W.localStorage.getItem(K + '.' + k); return v == null ? d : v; } catch (e) { return d; } }
  function save(k, v) { if (nurSpeicher(k)) { MEM[k] = String(v); fpSoon(); return; } try { W.localStorage.setItem(K + '.' + k, String(v)); } catch (e) {} if (/^(task|code|hint|dset|zahl)\./.test(k)) fpSoon(); }
  function del(k) { if (nurSpeicher(k)) { delete MEM[k]; fpSoon(); return; } try { W.localStorage.removeItem(K + '.' + k); } catch (e) {} if (/^(task|code|hint|dset|zahl)\./.test(k)) fpSoon(); }
  function gload(k, d) { try { var v = W.localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function gsave(k, v) { try { if (v == null) W.localStorage.removeItem(k); else W.localStorage.setItem(k, String(v)); } catch (e) {} }
  function jload(k, d) { try { var v = JSON.parse(load(k, '')); return v && typeof v === 'object' ? v : d; } catch (e) { return d; } }
  // alte Schlüssel des Lesefensters (Stile, Lupe, Bedienung, Höhe, Panel, Lesehöhe) still aufräumen
  ['skin', 'theme', 'z', 'gs', 'h', 'pw', 'panel', 'rl', 'view'].forEach(function (k) { try { W.localStorage.removeItem(K + '.' + k); } catch (e) {} });
  try { W.localStorage.removeItem(K + '.fs'); } catch (e) {}

  // ---------------------------------------------------------------- Daten des Pakets
  function daten() {
    var d = W.DIGICHEMJN && W.DIGICHEMJN.daten;
    if (d && typeof d === 'object' && (!d.id || d.id === ID)) return d;
    var s = root.querySelector('script[type="application/json"][data-nbrw-daten]');
    if (s) { try { return JSON.parse(s.textContent); } catch (e) {} }
    return null;
  }
  var DAT = daten();
  var LES = null;
  (function () { var s = root.querySelector('script[type="application/json"][data-nbrw-leser]'); if (s) { try { LES = JSON.parse(s.textContent); } catch (e) {} } })();
  // die alten Vorlagen (Deckblatt, Zeitleiste) braucht dieser Leser nicht
  [].forEach.call(root.querySelectorAll('.nbrw-cover,template.nbrw-rail,script[data-nbrw-put]'), function (x) { x.parentNode && x.parentNode.removeChild(x); });

  // ---------------------------------------------------------------- Wörter (du)
  var WT = {
    de: {
      uebersicht: 'Übersicht', uebersichtT: 'Zur Übersicht des Notebooks auf der digiChemJN Webseite', suchen: 'Suchen', suchenT: 'Im Notebook suchen (Taste /)',
      inhalt: 'Inhalt', inhaltT: 'Inhaltsverzeichnis', inhaltAuf: 'Inhalt öffnen', inhaltZu: 'Inhalt schließen', aa: 'Einstellungen', aaT: 'Einstellungen: Üben, Sprache, Fortschritt',
      kapVon: 'Kapitel %d von %d', kap: 'Kapitel %d', etwa: 'etwa %d Minuten', abb1: '1 Abbildung', abbN: '%d Abbildungen',
      ueb1: '1 Übung', code1: '1 Programmieraufgabe', text: 'Text', abbN1: 'Abbildung %s', uebN: 'Übung %d', codeN: 'Programmieraufgabe %d',
      protKopf: 'Rollen %d · Höhe %d · gehalten %d · vh %d · dicht %d', protZeile: 'y %d / %d · Fenster %d · Halter %d',
      protW: { start: 'Start', nach: 'später', Fenster: 'Fenster', Schriften: 'Schriften', seite: 'Seite', rollt: 'rollt', 'Größe': 'Größe', gehalten: 'gehalten', dicht: 'dicht', vorher: 'vorher', Halter: 'Halter' },
      ende: 'Kapitelende', fazit: 'Fazit und Glossar', quellen: 'Quellen und Lizenz', einf: 'Über dieses Notebook', einfK: 'Bevor es losgeht',
      amEnde: 'Am Ende', anhang: 'Anhang', fertigVon: 'von %d Kapiteln fertig', geloestVon: '%d von %d Aufgaben gelöst',
      lokal: 'Ohne Konto bleibt dein Fortschritt in diesem Browser.', gastHin: 'Fortschritt und Kurse mit Konto', gastHinK: 'Mit Konto: Fortschritt', fertig: 'fertig', zu: 'noch zu', hier: 'hier bist du',
      zuT: 'Öffnet sich nach der Übung in Kapitel %d', zuTc: 'Öffnet sich nach der Programmieraufgabe in Kapitel %d',
      schliessen: 'Schließen', merksatz: 'Merksatz', achtung: 'Achtung', begriffe: 'Begriffe', hinweisK: 'Gut zu wissen',
      quelle: 'Quelle %s', glossar: 'Glossar', glossarT: 'Erklärung im Glossar',
      // Abbildung
      abbZiehen: 'Ziehe am Regler oder nutze die Pfeiltasten.', tafelZiehen: 'Greif einen Punkt in der Abbildung und zieh ihn, oder nutze die Regler.',
      vorschlag: 'Vorschlag machen', vorschlagT: 'Zeig auf eine Stelle und schreib, was anders sein sollte', vorschlagKurz: 'Vorschlag',
      vorschlagHinweis: 'Klick auf die Stelle, um die es geht.',      // Runde 6: kurz, eine Zeile (im Kopf)
      vorschlagFrage: 'Was soll sich hier ändern?', senden: 'Senden', abbrechen: 'Abbrechen',
      vorschlagDanke: 'Danke. Dein Vorschlag ist beim Team.', vorschlagLeer: 'Schreib bitte kurz, was du vorschlägst.',
      vorschlagFehler: 'Das hat nicht geklappt. Versuch es bitte noch einmal.', abbTippen: 'Tippe auf eine Stufe oder ziehe am Regler.',
      zurueck: 'Zurücksetzen', abbCode: 'Code der Abbildung', abbCodeT: 'So entsteht die Abbildung (Python, matplotlib)',
      abbLive: 'Die Abbildung rechnet jetzt genau mit deinem Wert.', abbLaedt: 'Python lädt, damit die Abbildung genau rechnen kann …',
      abbStufen: 'Die Abbildung zeigt vorberechnete Stufen. Ohne Python sind das die nächsten Werte.',
      // Übung
      uebung: 'Übung', rechnen: 'Rechnen', auswahl: 'Auswahl', offen: 'Offen', geloest: 'Gelöst', ueberspr: 'Übersprungen', falsch: 'Noch nicht gelöst',
      deineZahl: 'Deine Zahl: %s', deineZahlen: 'Deine Zahlen: %s', jede: 'Jede Person bekommt eigene Werte.',
      pruefen: 'Prüfen', hinweisN: 'Hinweis %d von %d', hinweis: 'Hinweis %d', hinweiseZu: 'Hinweise verbergen', hinweiseAuf: 'Hinweise zeigen',
      ueberspringen: 'Überspringen', loesung: 'Lösung zeigen', loesungZu: 'Lösung verbergen', erstHinweise: 'Erst die Hinweise ansehen.',
      stimmt: 'Stimmt', stimmtNicht: 'Stimmt noch nicht', leer: 'Noch leer', keineZahl: 'Keine Zahl',
      richtig: 'Richtig.', richtigS: 'Alle Felder stimmen.', richtigC: 'Diese Antwort stimmt.', jetztOffen: 'Kapitel %d ist jetzt offen.', anteilT: '%d % geschafft',
      nichtGanz: 'Noch nicht ganz.', unterJedem: 'Unter jedem Feld steht, ob es schon stimmt.', hinweisHilft: 'Hinweis 1 zeigt dir, wie du anfangen kannst.',
      waehle: 'Wähle zuerst eine Antwort.', zahlBitte: 'Bitte trage in jedes Feld eine Zahl ein, zum Beispiel 2,5.',
      falschC: 'Diese Antwort stimmt nicht. Lies die Frage noch einmal und vergleiche die Möglichkeiten.',
      weiterK: 'Weiter zu Kapitel %d', weiterF: 'Weiter zum Fazit', zumEnde: 'Zum Kapitelende',
      uebersprungen: 'Übersprungen. Das nächste Kapitel ist offen. Du kannst die Übung jederzeit hier nachholen.',
      loesungIst: 'Lösung: %s', loesungZaehlt: 'Die Übung zählt jetzt als übersprungen. Das nächste Kapitel öffnet sich trotzdem.',
      dezimal: 'Mit Komma oder Punkt, zum Beispiel 1,414.',
      // Fehler-Sätze
      fVorz: 'Der Betrag stimmt, aber das Vorzeichen nicht.', fGroesse: 'Die Ziffern passen, aber die Größenordnung nicht. Prüfe die Einheiten und Zehnerpotenzen.',
      fKnapp: 'Knapp daneben. Rechne genauer und runde erst am Ende.', fTausch: 'Das ist der Wert für das Feld „%s“. Hast du zwei Felder vertauscht?',
      fGrad: 'Das sieht nach Grad aus. Gefragt ist das Bogenmaß.', fRad: 'Das sieht nach Bogenmaß aus. Gefragt ist der Winkel in Grad.',
      fQuadrat: 'Das ist das Quadrat des gesuchten Werts. Zieh noch die Wurzel.', fWurzel: 'Das ist die Wurzel des gesuchten Werts. Quadriere noch.',
      fKehr: 'Das ist der Kehrwert. Prüfe, was durch was geteilt wird.', fAnders: 'Dieser Wert stimmt noch nicht.',
      // Code
      prog: 'Programmieraufgabe', python: 'Python', freiwillig: 'Freiwillig', schreibe: 'Schreibe die Funktion %s.', deinCode: 'Dein Code',
      neu: 'Neu anfangen', ausfuehren: 'Ausführen und prüfen', ausgabe: 'Ausgabe', vonPr: '%d von %d Prüfungen bestanden',
      prLaeuft: 'Der Code läuft ohne Fehler', prLaeuftNicht: 'Der Code bricht mit einem Fehler ab', prFn: 'Die Funktion %s ist da', prFnNicht: 'Die Funktion %s fehlt noch',
      prErg: 'Das Ergebnis stimmt', prErgNicht: 'Das Ergebnis stimmt noch nicht', prNicht: 'nicht geprüft, weil der Schritt davor fehlt',
      pyNote: 'Python läuft in deinem Browser. Beim ersten Ausführen lädt es einmal, das dauert ein paar Sekunden.',
      pyLaedt: 'Python lädt, einmalig etwa 10 Sekunden …', pyPakete: 'Pakete werden geladen: %s', pyLaeuft: 'Läuft …', pyFertig: 'Fertig.',
      pyOff: 'Python kann hier nicht laden (kein Internet oder gesperrt). Kopiere den Code in eine neue Zelle und prüfe ihn dort mit %s. Der Fortschritt zählt genauso.',
      kopieren: 'Code kopieren', kopiert: 'Kopiert. Füge ihn in eine neue Zelle ein.', nichtKopiert: 'Markiere den Code und kopiere ihn mit Strg+C.',
      loesungCode: 'So könnte eine Lösung aussehen. Wer sie ansieht, bevor die eigene läuft, gibt die Aufgabe auf; das nächste Kapitel bleibt trotzdem offen.',
      codeZu: 'Diese Programmieraufgabe öffnet sich, wenn Programmieraufgabe %d gelöst oder übersprungen ist.', zuCode: 'Zu Programmieraufgabe %d',
      codeSkip: 'Übersprungen. Die nächste Programmieraufgabe ist offen.',
      ok: 'Richtig.', nochNicht: 'Noch nicht.', codeOk: 'Deine Funktion besteht alle Prüfungen.',
      // Kapitelende
      geschafft: 'Kapitel %d geschafft', abgeschlossen: 'Kapitel %d abgeschlossen', nochEine: 'Noch eine Übung bis Kapitel %d',
      nochEineC: 'Noch eine Programmieraufgabe bis Kapitel %d', geschafftS: 'Das Wichtigste aus diesem Kapitel steht hier noch einmal. Alles zusammen findest du im Fazit am Ende.',
      uebersprS: 'Die Übung hast du übersprungen. Du kannst sie jederzeit oben nachholen. ', falschS: 'Die Aufgabe stimmt noch nicht. Du kannst sie oben jederzeit noch einmal versuchen. ',
      uebFalsch: 'Übung noch nicht gelöst', nochmal: 'versuche es jederzeit noch einmal',
      nochEineS: 'Löse die Übung oben oder überspringe sie. Dann öffnet sich Kapitel %d: %s.',
      nochEineSc: 'Löse die Programmieraufgabe oben oder überspringe sie. Dann öffnet sich Kapitel %d: %s.',
      lesenS: 'Du liest ohne Übungen. Alle Kapitel sind offen.',
      erstHinweisT: 'Zuerst ein Hinweis', erstHinweisS: 'Drei Versuche ohne Treffer. Öffne zuerst Hinweis %d, dann kannst du wieder prüfen.',   // nb192
      kapEnde: 'Ende von Kapitel %d', gastEndeS: 'Ohne Konto sind alle Kapitel offen. Was du prüfst, gilt bis zum Neuladen der Seite.',   // nb191
      wichtig: 'Das Wichtigste', deineUeb: 'Deine Übungen', uebGeloest: 'Übung gelöst', uebUeber: 'Übung übersprungen', uebOffen: 'Übung offen',
      codeGeloest: 'Programmieraufgabe gelöst', codeUeber: 'Programmieraufgabe übersprungen', codeOffen: 'Programmieraufgabe offen', codeFalsch: 'Programmieraufgabe noch nicht gelöst',
      ersterV: 'beim ersten Versuch', nterV: 'beim %d. Versuch', nachholen: 'du kannst sie jederzeit nachholen', freiw: 'freiwillig', allePr: 'alle Prüfungen bestanden',
      zumSchreib: 'Schreibtisch', fuerKap: 'für dieses Kapitel', notiz: 'Deine Notiz zu Kapitel %d', notizPh: 'Was willst du dir merken oder später fragen?',
      notizLokal: 'Die Notiz bleibt in diesem Browser.', weiterMit: 'Weiter mit Kapitel %d', weiterFazit: 'Weiter mit dem Fazit',
      oeffnetNach: 'Kapitel %d öffnet sich nach der Übung', oeffnetNachC: 'Kapitel %d öffnet sich nach der Programmieraufgabe', kapZurueck: 'Kapitel %d',
      // gesperrt
      darum: 'Darum geht es', sperrT: 'Dieses Kapitel öffnet sich nach der Übung in Kapitel %d', sperrTc: 'Dieses Kapitel öffnet sich nach der Programmieraufgabe in Kapitel %d',
      sperrS: 'Die Sperre gibt nur das Tempo vor, sie ist keine Bewertung. Löse die Übung am Ende von Kapitel %d oder überspringe sie, dann geht es hier weiter.',
      sperrSc: 'Die Sperre gibt nur das Tempo vor, sie ist keine Bewertung. Löse die Programmieraufgabe am Ende von Kapitel %d oder überspringe sie, dann geht es hier weiter.',
      zurUeb: 'Zur Übung in Kapitel %d', zurProg: 'Zur Programmieraufgabe in Kapitel %d', ueberWeiter: 'Übung überspringen und weiterlesen', ueberWeiterC: 'Aufgabe überspringen und weiterlesen',
      // Fazit, Einführung
      fazitS: 'Alles aus den Kapiteln auf einer Seite. Diese Seite ist immer offen.', quellenS: 'Woher der Inhalt kommt und wie du ihn weitergeben darfst.',
      einfS: 'Was du danach kannst und wie das Notebook aufgebaut ist.', soLiest: 'So liest du dieses Notebook',
      soLiestL: ['Jedes Kapitel erklärt eine Idee: mit Text, Formeln und einer Abbildung, an der du drehen kannst.',
        'Am Ende eines Kapitels steht eine Übung. Löse sie oder überspringe sie, dann öffnet sich das nächste Kapitel.',
        'Programmieraufgaben sind freiwillig. Sie laufen direkt hier im Browser.',
        'Über das Inhaltsverzeichnis kommst du zu jedem Kapitel, die Suche findet jedes Wort.'],
      soLiestG: 'Am Ende eines Kapitels steht eine Übung. Prüf deine Antwort; ohne Konto sind alle Kapitel offen.',   // nb191: Punkt 2 für Gäste
      lernziele: 'Was du danach kannst', losGehts: 'Mit Kapitel 1 beginnen', weiterLesen: 'Weiterlesen bei Kapitel %d',
      stufen: { K1: 'Erinnern', K2: 'Verstehen', K3: 'Anwenden', K4: 'Analysieren', K5: 'Bewerten', K6: 'Erschaffen' },
      niveau: { basic: 'Grundlagen', intermediate: 'Mittel', advanced: 'Fortgeschritten' },
      // Suche
      suchePh: 'Wort oder Formel', sucheL: 'Im Notebook suchen', treffer: '%d Treffer für „%s“', treffer1: '1 Treffer für „%s“',
      nichts: 'Nichts gefunden. Versuche ein anderes Wort.', mehrTreffer: 'Es gibt noch %d weitere Treffer. Mach das Suchwort genauer.',
      sucheLeer: 'Tippe ein Wort. Treffer erscheinen beim Tippen, mit Kapitel und Stelle.',
      artText: 'Text', artMerk: 'Merksatz', artBegr: 'Begriffe', artAbb: 'Abbildung', artUeb: 'Übung', artCode: 'Programmieraufgabe', artTitel: 'Titel', artGlossar: 'Glossar', artFazit: 'Fazit',
      // Aa
      ueben: 'Üben', uebenS: 'Ohne die digiChemJN Webseite stellst du hier ein, welche Aufgaben du sehen willst. Beides aus heißt: nur lesen.',
      rechenA: 'Rechenaufgaben', rechenAS: 'Mit Stift und Papier rechnen und das Ergebnis eintippen', progA: 'Programmieraufgaben', progAS: 'Kleine Python-Aufgaben, die direkt im Browser laufen',
      sprache: 'Sprache', fortschritt: 'Fortschritt', fortS: 'Dein Fortschritt bleibt in diesem Browser. Mit dem Fortschrittscode nimmst du ihn auf ein anderes Gerät mit.',
      codeZeigen: 'Fortschrittscode zeigen', codeEin: 'Code einfügen', codeEinPh: 'Fortschrittscode hier einfügen', codeLaden: 'Aus Code wiederherstellen',
      codeKeep: 'Bewahre diesen Code auf. Zum Wiederherstellen fügst du ihn hier wieder ein.', codeKopiert: 'Kopiert.',
      cBad: 'Das sieht nicht wie ein Fortschrittscode aus.', cTag: 'Dieser Code stimmt nicht. Er wurde verändert oder stammt aus einer älteren Fassung.',
      cOther: 'Dieser Code gehört zu %s, nicht zu diesem Notebook.', cLen: 'Der Code umfasst %d Aufgaben, dieses Notebook hat %d. Er stammt wohl aus einer älteren Fassung.',
      cOk: 'Wiederhergestellt: %d Aufgaben wie im Code.', cInsec: 'Fortschrittscodes brauchen eine sichere Seite (https oder localhost). Diese Seite ist keine.',
      vonVorn: 'Dieses Notebook zurücksetzen', vonVornS: 'Löscht Antworten, Hinweise und Notizen dieses Notebooks in diesem Browser und sperrt die Kapitel wieder.',
      sicher: 'Wirklich zurücksetzen?', ja: 'Ja, zurücksetzen', nein: 'Abbrechen', zurueckgesetzt: 'Zurückgesetzt. Alle Aufgaben sind wieder offen.',
      konto: 'Mit einem Konto auf der digiChemJN Webseite wird der Fortschritt von selbst auf allen Geräten gespeichert.',
      // sonst
      geladen: 'Kapitel %d', sprung: 'Springe zu %s', imKapitel: 'Kapitel %d, %s', nochZuS: 'noch zu',
      tasten: 'Tasten: ← und → blättern die Kapitel, / öffnet die Suche, Esc schließt.'
    },
    en: {
      uebersicht: 'Overview', uebersichtT: 'Back to the notebook\'s page on the digiChemJN Website', suchen: 'Search', suchenT: 'Search this notebook (key /)',
      inhalt: 'Contents', inhaltT: 'Table of contents', inhaltAuf: 'Open contents', inhaltZu: 'Close contents', aa: 'Settings', aaT: 'Settings: practice, language, progress',
      kapVon: 'Chapter %d of %d', kap: 'Chapter %d', etwa: 'about %d minutes', abb1: '1 figure', abbN: '%d figures',
      ueb1: '1 exercise', code1: '1 coding exercise', text: 'Text', abbN1: 'Figure %s', uebN: 'Exercise %d', codeN: 'Coding exercise %d',
      protKopf: 'Scroll %d · height %d · held %d · vh %d · dense %d', protZeile: 'y %d / %d · window %d · holder %d',
      protW: { start: 'start', nach: 'later', Fenster: 'window', Schriften: 'fonts', seite: 'page', rollt: 'scrolls', 'Größe': 'size', gehalten: 'held', dicht: 'dense', vorher: 'before', Halter: 'holder' },
      ende: 'End of chapter', fazit: 'Summary and glossary', quellen: 'Sources and licence', einf: 'About this notebook', einfK: 'Before you start',
      amEnde: 'At the end', anhang: 'Appendix', fertigVon: 'of %d chapters done', geloestVon: '%d of %d exercises solved',
      lokal: 'Without an account your progress stays in this browser.', gastHin: 'Progress and courses with an account', gastHinK: 'With an account: progress', fertig: 'done', zu: 'still locked', hier: 'you are here',
      zuT: 'Opens after the exercise in chapter %d', zuTc: 'Opens after the coding exercise in chapter %d',
      schliessen: 'Close', merksatz: 'Key point', achtung: 'Watch out', begriffe: 'Terms', hinweisK: 'Good to know',
      quelle: 'Source %s', glossar: 'Glossary', glossarT: 'Explanation in the glossary',
      abbZiehen: 'Drag the slider or use the arrow keys.', tafelZiehen: 'Grab a point in the figure and drag it, or use the sliders.',
      vorschlag: 'Make a suggestion', vorschlagT: 'Point at a place and write what should be different', vorschlagKurz: 'Suggest',
      vorschlagHinweis: 'Click the place this is about.',
      vorschlagFrage: 'What should change here?', senden: 'Send', abbrechen: 'Cancel',
      vorschlagDanke: 'Thank you. Your suggestion has reached the team.', vorschlagLeer: 'Please write briefly what you suggest.',
      vorschlagFehler: 'That did not work. Please try again.', abbTippen: 'Tap a step or drag the slider.',
      zurueck: 'Reset', abbCode: 'Code of the figure', abbCodeT: 'How the figure is made (Python, matplotlib)',
      abbLive: 'The figure now computes exactly with your value.', abbLaedt: 'Loading Python so the figure can compute exactly …',
      abbStufen: 'The figure shows precomputed steps. Without Python these are the nearest values.',
      uebung: 'Exercise', rechnen: 'Calculate', auswahl: 'Choice', offen: 'Open', geloest: 'Solved', ueberspr: 'Skipped', falsch: 'Not solved yet',
      deineZahl: 'Your number: %s', deineZahlen: 'Your numbers: %s', jede: 'Everyone gets their own values.',
      pruefen: 'Check', hinweisN: 'Hint %d of %d', hinweis: 'Hint %d', hinweiseZu: 'Hide hints', hinweiseAuf: 'Show hints',
      ueberspringen: 'Skip', loesung: 'Show solution', loesungZu: 'Hide solution', erstHinweise: 'Look at the hints first.',
      stimmt: 'Correct', stimmtNicht: 'Not right yet', leer: 'Still empty', keineZahl: 'Not a number',
      richtig: 'Correct.', richtigS: 'Every box is right.', richtigC: 'That answer is right.', jetztOffen: 'Chapter %d is open now.', anteilT: '%d % done',
      nichtGanz: 'Not quite.', unterJedem: 'Under each box it says whether it is right yet.', hinweisHilft: 'Hint 1 shows you how to start.',
      waehle: 'Pick an answer first.', zahlBitte: 'Enter a number in every box, for example 2.5.',
      falschC: 'That answer is not right. Read the question again and compare the options.',
      weiterK: 'On to chapter %d', weiterF: 'On to the summary', zumEnde: 'To the end of the chapter',
      uebersprungen: 'Skipped. The next chapter is open. You can come back to this exercise any time.',
      loesungIst: 'Solution: %s', loesungZaehlt: 'The exercise now counts as skipped. The next chapter opens anyway.',
      dezimal: 'With a point or a comma, for example 1.414.',
      fVorz: 'The size is right, but the sign is not.', fGroesse: 'The digits fit, but the order of magnitude does not. Check the units and powers of ten.',
      fKnapp: 'Close. Compute more precisely and round only at the end.', fTausch: 'That is the value for the box “%s”. Did you swap two boxes?',
      fGrad: 'That looks like degrees. The question asks for radians.', fRad: 'That looks like radians. The question asks for degrees.',
      fQuadrat: 'That is the square of the value you need. Take the square root.', fWurzel: 'That is the square root of the value you need. Square it.',
      fKehr: 'That is the reciprocal. Check what is divided by what.', fAnders: 'This value is not right yet.',
      prog: 'Coding exercise', python: 'Python', freiwillig: 'Optional', schreibe: 'Write the function %s.', deinCode: 'Your code',
      neu: 'Start again', ausfuehren: 'Run and check', ausgabe: 'Output', vonPr: '%d of %d checks passed',
      prLaeuft: 'The code runs without an error', prLaeuftNicht: 'The code stops with an error', prFn: 'The function %s is there', prFnNicht: 'The function %s is still missing',
      prErg: 'The result is right', prErgNicht: 'The result is not right yet', prNicht: 'not checked, because the step before is missing',
      pyNote: 'Python runs in your browser. The first run loads it once, which takes a few seconds.',
      pyLaedt: 'Loading Python, once, about 10 seconds …', pyPakete: 'Loading packages: %s', pyLaeuft: 'Running …', pyFertig: 'Done.',
      pyOff: 'Python cannot load here (no internet, or blocked). Copy the code into a new cell and check it there with %s. The progress counts the same.',
      kopieren: 'Copy code', kopiert: 'Copied. Paste it into a new cell.', nichtKopiert: 'Select the code and copy it with Ctrl+C.',
      loesungCode: 'This is one possible solution. Looking at it before your own runs gives the exercise up; the next chapter stays open anyway.',
      codeZu: 'This coding exercise opens once coding exercise %d is solved or skipped.', zuCode: 'To coding exercise %d',
      codeSkip: 'Skipped. The next coding exercise is open.',
      ok: 'Correct.', nochNicht: 'Not yet.', codeOk: 'Your function passes every check.',
      geschafft: 'Chapter %d done', abgeschlossen: 'Chapter %d finished', nochEine: 'One exercise until chapter %d',
      nochEineC: 'One coding exercise until chapter %d', geschafftS: 'Here is the key point of this chapter once more. Everything together is in the summary at the end.',
      uebersprS: 'You skipped the exercise. You can come back to it above at any time. ', falschS: 'The task is not right yet. You can try again above at any time. ',
      uebFalsch: 'Exercise not solved yet', nochmal: 'try again any time',
      nochEineS: 'Solve the exercise above or skip it. Then chapter %d opens: %s.',
      nochEineSc: 'Solve the coding exercise above or skip it. Then chapter %d opens: %s.',
      lesenS: 'You are reading without exercises. Every chapter is open.',
      erstHinweisT: 'A hint first', erstHinweisS: 'Three tries without a hit. Open hint %d first, then you can check again.',   // nb192
      kapEnde: 'End of chapter %d', gastEndeS: 'Without an account every chapter is open. What you check lasts until you reload the page.',   // nb191
      wichtig: 'Key points', deineUeb: 'Your exercises', uebGeloest: 'Exercise solved', uebUeber: 'Exercise skipped', uebOffen: 'Exercise open',
      codeGeloest: 'Coding exercise solved', codeUeber: 'Coding exercise skipped', codeOffen: 'Coding exercise open', codeFalsch: 'Coding exercise not solved yet',
      ersterV: 'at the first try', nterV: 'at try %d', nachholen: 'you can come back to it any time', freiw: 'optional', allePr: 'every check passed',
      zumSchreib: 'Desk', fuerKap: 'for this chapter', notiz: 'Your note on chapter %d', notizPh: 'What do you want to remember or ask later?',
      notizLokal: 'The note stays in this browser.', weiterMit: 'On with chapter %d', weiterFazit: 'On with the summary',
      oeffnetNach: 'Chapter %d opens after the exercise', oeffnetNachC: 'Chapter %d opens after the coding exercise', kapZurueck: 'Chapter %d',
      darum: 'What it is about', sperrT: 'This chapter opens after the exercise in chapter %d', sperrTc: 'This chapter opens after the coding exercise in chapter %d',
      sperrS: 'The lock only sets the pace, it is not a mark. Solve the exercise at the end of chapter %d or skip it, then you can go on here.',
      sperrSc: 'The lock only sets the pace, it is not a mark. Solve the coding exercise at the end of chapter %d or skip it, then you can go on here.',
      zurUeb: 'To the exercise in chapter %d', zurProg: 'To the coding exercise in chapter %d', ueberWeiter: 'Skip the exercise and read on', ueberWeiterC: 'Skip the exercise and read on',
      fazitS: 'Everything from the chapters on one page. This page is always open.', quellenS: 'Where the content comes from and how you may share it.',
      einfS: 'What you can do afterwards and how the notebook is built.', soLiest: 'How to read this notebook',
      soLiestL: ['Each chapter explains one idea: with text, formulas and a figure you can move.',
        'Each chapter ends with an exercise. Solve it or skip it, then the next chapter opens.',
        'Coding exercises are optional. They run right here in the browser.',
        'The contents take you to any chapter, and the search finds any word.'],
      soLiestG: 'Each chapter ends with an exercise. Check your answer; without an account every chapter is open.',   // nb191
      lernziele: 'What you can do afterwards', losGehts: 'Start with chapter 1', weiterLesen: 'Continue with chapter %d',
      stufen: { K1: 'Remember', K2: 'Understand', K3: 'Apply', K4: 'Analyse', K5: 'Evaluate', K6: 'Create' },
      niveau: { basic: 'Basic', intermediate: 'Intermediate', advanced: 'Advanced' },
      suchePh: 'Word or formula', sucheL: 'Search this notebook', treffer: '%d results for “%s”', treffer1: '1 result for “%s”',
      nichts: 'Nothing found. Try another word.', mehrTreffer: 'There are %d more results. Make the search word more precise.',
      sucheLeer: 'Type a word. Results appear as you type, with chapter and place.',
      artText: 'Text', artMerk: 'Key point', artBegr: 'Terms', artAbb: 'Figure', artUeb: 'Exercise', artCode: 'Coding exercise', artTitel: 'Title', artGlossar: 'Glossary', artFazit: 'Summary',
      ueben: 'Practice', uebenS: 'Without the digiChemJN Website you choose here which exercises you see. Both off means: reading only.',
      rechenA: 'Calculating exercises', rechenAS: 'Work it out with pen and paper and type the result', progA: 'Coding exercises', progAS: 'Small Python exercises that run right in the browser',
      sprache: 'Language', fortschritt: 'Progress', fortS: 'Your progress stays in this browser. With the progress code you take it to another device.',
      codeZeigen: 'Show progress code', codeEin: 'Paste code', codeEinPh: 'Paste a progress code here', codeLaden: 'Restore from code',
      codeKeep: 'Keep this code. To restore, paste it here again.', codeKopiert: 'Copied.',
      cBad: 'That does not look like a progress code.', cTag: 'This code does not check out. It was changed or comes from an older version.',
      cOther: 'This code belongs to %s, not to this notebook.', cLen: 'The code covers %d exercises, this notebook has %d. It probably comes from an older version.',
      cOk: 'Restored: %d exercises as in the code.', cInsec: 'Progress codes need a secure page (https or localhost). This page is not one.',
      vonVorn: 'Reset this notebook', vonVornS: 'Clears answers, hints and notes of this notebook in this browser and locks the chapters again.',
      sicher: 'Really reset?', ja: 'Yes, reset', nein: 'Cancel', zurueckgesetzt: 'Reset. Every exercise is open again.',
      konto: 'With an account on the digiChemJN Website your progress is saved by itself on all your devices.',
      geladen: 'Chapter %d', sprung: 'Go to %s', imKapitel: 'Chapter %d, %s', nochZuS: 'still locked',
      tasten: 'Keys: ← and → turn the chapters, / opens the search, Esc closes.'
    } };
  var de = true;
  function w(k) { var v = WT[de ? 'de' : 'en'][k]; return v == null ? WT.de[k] : v; }
  function f(k) { var s = String(w(k)), a = [].slice.call(arguments, 1), i = 0; return s.replace(/%[sd]/g, function () { var x = a[i++]; return x == null ? '' : String(x); }); }

  // ---------------------------------------------------------------- kleine Helfer
  function mk(tag, cls, txt) { var e = D.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function mkh(tag, cls, html) { var e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/[<]/g, '&lt;').replace(/[>]/g, '&gt;').replace(/"/g, '&quot;'); }
  function btn(cls, html, fn, title) {
    var b = mk('button', cls); b.type = 'button'; b.innerHTML = html;
    if (title) { b.title = title; b.setAttribute('aria-label', title); }
    if (fn) b.addEventListener('click', function (e) { e.preventDefault(); fn(b, e); });
    return b;
  }
  var IC = {
    links: '<path d="M12.5 4.5 7 10l5.5 5.5"/>', rechts: '<path d="M7.5 4.5 13 10l-5.5 5.5"/>', haken: '<path d="m4.5 10.5 3.6 3.6 7.4-8.2"/>',
    schloss: '<rect x="4.5" y="8.5" width="11" height="8" rx="2"/><path d="M7 8.5V6.3a3 3 0 0 1 6 0v2.2"/>',
    suche: '<circle cx="8.8" cy="8.8" r="5.3"/><path d="m12.8 12.8 3.7 3.7"/>', liste: '<path d="M7.5 5.5h9M7.5 10h9M7.5 14.5h9"/><circle cx="4" cy="5.5" r=".6"/><circle cx="4" cy="10" r=".6"/><circle cx="4" cy="14.5" r=".6"/>',
    zu: '<path d="m5 5 10 10M15 5 5 15"/>', uhr: '<circle cx="10" cy="10" r="7"/><path d="M10 6v4.3l2.8 1.7"/>',
    stift: '<path d="M4 16h3.2L16 7.2 12.8 4 4 12.8z"/><path d="m11 5.8 3.2 3.2"/>', code: '<path d="m7 6-4 4 4 4M13 6l4 4-4 4"/>',
    abb: '<path d="M3.5 16.5h13M3.5 16.5v-13"/><path d="M5.5 13c2.5-7 6-7 9.5-1"/>', merk: '<path d="M6 3.5h8v13l-4-3-4 3z"/>',
    start: '<path d="M6.5 4.5v11l9-5.5z"/>', zurueck: '<path d="M4 10a6 6 0 1 0 2-4.5"/><path d="M4 3.5v3.5h3.5"/>',
    lampe: '<path d="M7.5 14.5h5M8.3 17h3.4M10 3a5 5 0 0 0-3 9c.6.5 1 1.2 1 2h4c0-.8.4-1.5 1-2a5 5 0 0 0-3-9z"/>',
    auge: '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>',
    info: '<circle cx="10" cy="10" r="7"/><path d="M10 9v5M10 6.5v.1"/>', ueber: '<path d="M4 10h9M10 6l4 4-4 4M16.5 4.5v11"/>',
    pfeilr: '<path d="M4 10h11M11 6l4 4-4 4"/>', person: '<circle cx="10" cy="7" r="3.2"/><path d="M4 17c.8-3.2 3.2-4.8 6-4.8s5.2 1.6 6 4.8"/>',
    kopie: '<rect x="7" y="7" width="9.5" height="9.5" rx="2"/><path d="M13 7V5a1.5 1.5 0 0 0-1.5-1.5h-6A1.5 1.5 0 0 0 4 5v6A1.5 1.5 0 0 0 5.5 12.5H7"/>',
    buch: '<path d="M4 4.5h4.5a2 2 0 0 1 1.5 1v11a2 2 0 0 0-1.5-1H4zM16 4.5h-4.5a2 2 0 0 0-1.5 1v11a2 2 0 0 1 1.5-1H16z"/>',
    warn: '<path d="M10 3.5 17 16H3z"/><path d="M10 8.5v3.5M10 14v.1"/>'
  };
  IC.einst = '<circle cx="10" cy="10" r="2.6"/><path d="M10 2.8v2.4M10 14.8v2.4M2.8 10h2.4M14.8 10h2.4M4.9 4.9l1.7 1.7M13.4 13.4l1.7 1.7M4.9 15.1l1.7-1.7M13.4 6.6l1.7-1.7"/>';   // Runde 12: Einstellungen (statt „Aa“)
  function ic(n, k) { return '<svg class="l-ic' + (k ? ' ' + k : '') + '" viewBox="0 0 20 20" aria-hidden="true" focusable="false">' + (IC[n] || '') + '</svg>'; }
  function now() { return Date.now(); }
  function zahlTxt(x, nd) {
    if (!isFinite(x)) return String(x);
    var s = nd != null ? x.toFixed(nd) : String(Math.round(x * 1e6) / 1e6);
    if (de) s = s.replace('.', ',');
    return s.replace(/^-/, '−');
  }
  function num(s) {
    s = String(s == null ? '' : s).replace(/\s+/g, '').replace(/[−–]/g, '-');
    if (/^[-+]?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, '');
    s = s.replace(',', '.');
    return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s) ? parseFloat(s) : null;
  }
  function dec(s) { try { return JSON.parse(W.atob(s || '')); } catch (e) { return null; } }
  function decTxt(s) {
    try { var b = W.atob(s || ''), u = new W.Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new W.TextDecoder().decode(u); }
    catch (e) { return ''; }
  }
  // die sichtbaren Wörter eines Elements in der gewählten Sprache (die Lesefassung trägt beide: [data-nbrw-l])
  function txt(el) {
    if (!el) return '';
    var c = el.cloneNode(true), sl = de ? 'en' : 'de';
    [].forEach.call(c.querySelectorAll('[data-nbrw-l="' + sl + '"],svg,script,style,.l-sr'), function (x) { x.remove(); });
    return (c.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function erstP(box) {        // der erste Absatz in der Sprache der Seite (nicht der im Markup versteckten anderen)
    var ps = box.querySelectorAll('p.l-lt');
    for (var i = 0; i < ps.length; i++) { var s = ps[i].closest('[data-nbrw-l]'); if (!s || s.getAttribute('data-nbrw-l') === lg) return ps[i]; }
    return ps[0] || null;
  }
  function plain(html) { var d = mk('div'); d.innerHTML = html; return txt(d); }
  var EMO = null; try { EMO = new RegExp('^[\\s\\p{Extended_Pictographic}\\uFE0F\\u200D]+', 'u'); } catch (e) {}
  function ohneEmoji(s) { return EMO ? String(s).replace(EMO, '') : String(s); }
  function stilWeg(el) {
    if (!el || el.nodeType !== 1) return;
    var list = el.querySelectorAll ? [el].concat([].slice.call(el.querySelectorAll('[style],[data-nbrw-s],[align],[width],[bgcolor]'))) : [el];
    list.forEach(function (x) {
      if (x instanceof W.SVGElement && x.tagName.toLowerCase() !== 'svg') return;
      if (x.tagName && x.tagName.toLowerCase() === 'svg') { var st = x.getAttribute('style') || ''; if (/height|width|vertical-align/.test(st)) { x.classList.add('l-svgf'); } return; }
      if (x.hasAttribute('hidden') && x.hasAttribute('data-nbrw-l')) { x.removeAttribute('style'); return; }
      x.removeAttribute('style'); x.removeAttribute('data-nbrw-s'); x.removeAttribute('align'); x.removeAttribute('width'); x.removeAttribute('bgcolor');
    });
  }

  // ---------------------------------------------------------------- Herkunft (R2-Sicherheit O1)
  function originOk(o) {
    if (!o || o === 'null') return false;
    if (o === W.location.origin) return true;
    try { var a = new W.URL(o); return a.protocol === W.location.protocol && a.hostname === W.location.hostname && /^https?:$/.test(a.protocol); } catch (e) { return false; }
  }
  function appOrigin() {
    var c = [];
    try { if (W.location.ancestorOrigins && W.location.ancestorOrigins.length) c.push(W.location.ancestorOrigins[0]); } catch (e) {}
    if (!c.length) {
      try { if (D.referrer) c.push(new W.URL(D.referrer).origin); } catch (e) {}
      try { var q = new W.URLSearchParams(W.location.search).get('app'); if (q) c.push(new W.URL(q).origin); } catch (e) {}
    }
    for (var i = 0; i < c.length; i++) if (originOk(c[i])) return c[i];
    return '';
  }
  function imRahmen() { try { return W.parent && W.parent !== W && /^https?:$/.test(W.location.protocol) && W.location.origin && W.location.origin !== 'null'; } catch (e) { return false; } }
  var APPO = imRahmen() ? appOrigin() : '';
  var STARTOK = false;      // Runde 5: {digiVorschlagStartOk} an die App gemeldet → kein eigener Knopf „Vorschlag machen“
  function anApp(msg) { if (!APPO) return; try { W.parent.postMessage(msg, APPO); } catch (e) {} }
  function vonApp(e) { try { return !!APPO && e.source === W.parent && W.parent !== W && originOk(e.origin); } catch (x) { return false; } }

  // ---------------------------------------------------------------- Einstellungen (App oder hier)
  // ohne App: rechnen/code je Notebook (K.rechnen, K.code), alte Modus-Wahl einmal umsetzen;
  // Erscheinung digi.thema; Sprache K.lang. (Stufe 7: keine Schriftgröße mehr)
  (function () {
    var m = load('mode', '');
    if (m && load('rechnen', '') === '' && load('code', '') === '') {
      save('rechnen', m === 'calc' || m === 'both' ? '1' : '0'); save('code', m === 'code' || m === 'both' ? '1' : '0');
    }
    if (m) del('mode');
  })();
  var APPL = jload('app.lernen', null);           // die letzten Werte der App (vor ihrer Nachricht, gegen Flackern)
  var LV = ['gentle', 'standard', 'strict'];
  var ST = {
    rechnen: load('rechnen', '1') !== '0', code: load('code', '1') !== '0',
    genauigkeit: 'standard',      // Stufe 9i (21.12.2026, Sase): keine Wahl der Genauigkeit mehr, immer „Normal“
    app: false
  };
  // Stufe 7 (13.12.2026): keine Schriftgröße mehr — die App schickt digiLernen.schrift nicht mehr; gemerkte Werte werden verworfen
  gsave('digi.lesen.schrift', null);
  if (APPL && 'schrift' in APPL) { delete APPL.schrift; try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify(APPL)); } catch (e) {} }
  // Stufe 9i: die alte Wahl (K.diff) und die gemerkte Genauigkeit der App einmal löschen
  try { W.localStorage.removeItem(K + '.diff'); } catch (e) {}
  if (APPL && 'genauigkeit' in APPL) { delete APPL.genauigkeit; try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify(APPL)); } catch (e) {} }
  if (APPL && APPO) { ST.app = true; uebernehme(APPL, false); }
  // Stufe 9e (17.12.2026, Sase): GAST. Öffentlich: lesen, „Lösung zeigen“, im Browser ausführen, herunterladen; nichts geht an den Server.
  // Ohne Konto keine automatische Prüfung, kein Fortschritt, keine Kapitelsperre; dort steht je eine Zeile mit Link zur Registrierung der
  // Webseite (Stufe 9i: /anmelden). Gast ist: in der Webseite {digiLernen} mit konto:false (gemerkt gegen Flackern), allein lesen.html über
  // das Netz (ohne Rahmen der Webseite). Wie bisher (mit allem): {digiLernen} ohne konto (ältere Webseite) oder konto:true, am PC selbst
  // (localhost), offline (file:) und in Jupyter/VS Code (keine Hülle).
  function lokal() { try { return W.location.protocol === 'file:' || /^(localhost|127(\.\d{1,3}){3}|\[::1\])$/.test(W.location.hostname); } catch (e) { return true; } }
  var GAST = HULL && (APPO ? !!(APPL && APPL.konto === false) : !lokal());
  if (GAST) MEM = {};
  function uebernehme(o, merken) {
    if (typeof o.rechnen === 'boolean') ST.rechnen = o.rechnen;
    if (typeof o.code === 'boolean') ST.code = o.code;
    if (merken) { try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify({ rechnen: ST.rechnen, code: ST.code, konto: !GAST })); } catch (e) {} }
  }
  function diffLv() { return 'standard'; }      // Stufe 9i: Hinweise immer (außer Programmieraufgaben), Toleranz der Stufe „standard“ (5e-3)

  // ---------------------------------------------------------------- Sprache
  var lgDoc = /^de/.test(root.getAttribute('lang') || D.documentElement.lang || '') ? 'de' : 'en';
  var BI = true;              // nach _NBRW_REHYD trägt die Lesefassung beide Sprachen ([data-nbrw-l] Paare)
  var lg = /^(en|de)$/.test(load('lang', '')) && !HULL ? load('lang', '') : lgDoc;
  de = lg === 'de';

  // ---------------------------------------------------------------- Gerüst
  var wrap = mk('div', 'nbrw l-app');
  wrap.setAttribute('data-nbrw-lang', lg); wrap.setAttribute('lang', lg);
  wrap.setAttribute('data-host', HULL ? 'seite' : 'ausgabe');
  var kopf = mk('header', 'l-kopf'), raster = mk('div', 'l-raster'), nav = mk('nav', 'l-inhalt'), main = mk('main', 'l-lesen'), unten = mk('nav', 'l-unten');
  var schwebe = mk('div', 'l-schwebe'), live = mk('div', 'l-sr'), fort = mk('span', 'l-lesefort');
  live.setAttribute('role', 'status'); live.setAttribute('aria-live', 'polite');
  main.setAttribute('tabindex', '-1'); main.id = 'nbrw-lesen-' + (ID || 'nb');
  var halter = mk('div', 'l-halter'); halter.setAttribute('aria-hidden', 'true');   // Runde 12: hält die Rollposition am Seitenende
  raster.appendChild(nav); raster.appendChild(main);
  wrap.appendChild(kopf); wrap.appendChild(raster); wrap.appendChild(unten); wrap.appendChild(schwebe); wrap.appendChild(live);
  root.parentNode.insertBefore(wrap, root);
  root.style.setProperty('display', 'none', 'important');
  if (HULL) D.body.classList.add('l-body');
  if (GAST) wrap.setAttribute('data-l-gast', '');
  // Stufe 3: „Vorschlag machen“ (23-auswahl.js) — der Knopf erscheint erst, wenn die App ein Konto meldet
  var AUSW = W.__nbAuswahl ? W.__nbAuswahl.neu({ D: D, W: W, wrap: wrap, ID: ID, mk: mk, esc: esc, txt: txt, w: function (k) { return w(k); }, lang: function () { return lg; },
    btn: function (c, h, fn, t) { return btn(c, h, fn, t); }, anApp: function (m) { anApp(m); },
    ort: function (el) {
      var s = el.closest('.l-seite'), a = el.closest('[data-abschnitt]'), m = W.DIGICHEMJN && W.DIGICHEMJN.meta;
      return '/lesen/' + ID + '/' + ((m && (m.nb_version || m.version)) || '') + '/' + (s ? s.getAttribute('data-seite') : '') + (a ? '/' + a.getAttribute('data-abschnitt') : '');
    } }) : null;
  var SC = HULL ? null : wrap;             // wer rollt: die Seite (lesen.html) oder der Kasten (Ausgabe in Jupyter, VS Code …)
  if (!HULL) {
    var hh = 0; try { hh = (W.screen && (W.screen.availHeight || W.screen.height)) || 0; } catch (e) {}
    wrap.style.setProperty('--nbrw-h', Math.max(520, Math.min(1400, (hh || 900) - 200)) + 'px');
  }
  function scrollTop() { return SC ? SC.scrollTop : (W.pageYOffset || D.documentElement.scrollTop || 0); }
  function scrollTo(y, sanft) {
    var o = { top: Math.max(0, y), behavior: sanft && !RM ? 'smooth' : 'auto' };
    if (SC) SC.scrollTo(o); else W.scrollTo(o);
  }
  function kopfH() { return wrap.classList.contains('l-appkopf') ? 0 : (kopf.offsetHeight || 56); }   // 10.12.2026: in der App ist der Kopf der App oben, der Leser hat keinen
  function zuEl(el, sanft) {
    if (!el) return;
    var r = el.getBoundingClientRect(), base = SC ? SC.getBoundingClientRect().top : 0;
    scrollTo(scrollTop() + r.top - base - kopfH() - 20, sanft);
  }

  // ---------------------------------------------------------------- Modell: Titel, Teile, Kapitel
  function kopfText(det) { var s = det.querySelector(':scope > summary'); return ohneEmoji(txt(s)).trim(); }
  var TITEL = txt(root.querySelector('.nbr-nbtitle-h')) || (W.DIGICHEMJN && W.DIGICHEMJN.meta && W.DIGICHEMJN.meta.title && (W.DIGICHEMJN.meta.title[lg] || W.DIGICHEMJN.meta.title.en)) || D.title || 'Notebook';
  var UNTER = txt(root.querySelector('.nbr-nbtitle-sub'));
  var LEAD = txt(root.querySelector('.nbr-nbtitle-lead'));
  var FG = { n: root.getAttribute('data-nbrw-fg') || '', h: root.getAttribute('data-nbrw-fgh') || '', name: root.getAttribute('data-nbrw-fgn') || '' };
  var gruppen = [].slice.call(root.querySelectorAll('details[data-kind=group]'));
  var istInhalt = function (g) { return !!g.querySelector('details[data-kind=practice],details[data-kind=viz],details[data-kind=code],.nbrw-task,.nbrw-slider,.nbrw-copy'); };
  var gi = -1; gruppen.forEach(function (g, i) { if (gi < 0 && istInhalt(g)) gi = i; });
  function kapitelVon(g) { return [].slice.call(g.querySelectorAll(':scope > details[data-kind=chapter]')); }
  var KAP = [], EINF = [], ANH = [];
  gruppen.forEach(function (g, i) { var c = kapitelVon(g); if (i < gi) EINF = EINF.concat(c); else if (i === gi) KAP = KAP.concat(c); else ANH = ANH.concat(c); });
  if (gi < 0) KAP = [].slice.call(root.querySelectorAll('details[data-kind=chapter]'));
  var N = KAP.length;
  var LK = (LES && LES.kapitel) || [];
  function lk(i) { return LK[i] || {}; }

  // Aufgaben (Engine wie bisher, neue Gestalt)
  var DONE = { solved: 1, wrong: 1, skipped: 1 };
  var tasks = [];
  function taskBy(kind, key) { for (var i = 0; i < tasks.length; i++) if (tasks[i].kind === kind && tasks[i].key === key) return tasks[i]; return null; }
  function stOf(t) {
    var v = load((t.kind === 'code' ? 'code.' : 'task.') + t.key, '');
    return DONE[v] ? v : 'open';
  }
  function stKey(kind, key) { var v = load((kind === 'code' ? 'code.' : 'task.') + key, ''); return DONE[v] ? v : 'open'; }

  // Seiten: einf, k1 … kN, fazit, quellen
  var SEITEN = [], SB = {};
  function seite(id, art, titel) { var s = { id: id, art: art, titel: titel, el: mk('section', 'l-seite'), abschnitte: [] }; s.el.setAttribute('data-seite', id); s.el.hidden = true; SEITEN.push(s); SB[id] = s; main.appendChild(s.el); return s; }

  // ---------------------------------------------------------------- Inhalt umbauen (Text, Formel, Begriffe, Merksatz)
  var eqn = 0;
  function nurFormel(el) {
    if (!el || el.nodeType !== 1 || el.tagName === 'svg') return false;
    var svg = el.querySelectorAll('svg');
    if (svg.length !== 1 || el.querySelector('svg svg')) return false;
    var c = el.cloneNode(true); [].forEach.call(c.querySelectorAll('svg'), function (x) { x.remove(); });
    return !(c.textContent || '').trim();
  }
  function istInline(n) {
    if (n.nodeType === 3) return true;
    if (n.nodeType !== 1) return false;
    var t = n.tagName.toLowerCase();
    if (t === 'svg') return !(n.parentNode && nurFormel(n.parentNode) && n.parentNode.children.length === 1 && n.parentNode.tagName === 'DIV');
    if (/^(span|b|i|em|strong|a|code|sub|sup|small|u|mark|abbr|kbd|var|s|q)$/.test(t)) {
      if (t === 'span' && n.querySelector('div,table,ul,ol,p')) return false;
      return true;
    }
    return false;
  }
  function absatz(out, nodes, cls) {
    var keep = nodes.filter(function (n) { return n.nodeType === 1 || (n.textContent || '').trim(); });
    if (!keep.length) return null;
    var p = mk('p', cls || 'l-lt');
    nodes.forEach(function (n) { p.appendChild(n); });
    stilWeg(p);
    // [ <a cite> ] → hochgestellte Zahl (Klammern weg)
    [].forEach.call(p.querySelectorAll('a.nbr-cite-link'), function (a) {
      var pr = a.previousSibling, nx = a.nextSibling;
      if (pr && pr.nodeType === 3 && /\[\s*$/.test(pr.nodeValue)) pr.nodeValue = pr.nodeValue.replace(/\s*\[\s*$/, '');
      if (nx && nx.nodeType === 3 && /^\s*\]/.test(nx.nodeValue)) nx.nodeValue = nx.nodeValue.replace(/^\s*\]/, '');
      else if (nx && nx.nodeType === 3 && /^\s*,\s*$/.test(nx.nodeValue)) nx.nodeValue = '';
    });
    out.appendChild(p);
    return p;
  }
  function begriffeAus(grid) {
    var kids = [].slice.call(grid.children), dl = mk('dl', 'l-begriffe-dl');
    for (var i = 0; i + 1 < kids.length; i += 2) {
      var dt = mk('dt'), dd = mk('dd');
      while (kids[i].firstChild) dt.appendChild(kids[i].firstChild);
      while (kids[i + 1].firstChild) dd.appendChild(kids[i + 1].firstChild);
      var last = dt.lastChild; if (last && last.nodeType === 3) last.nodeValue = last.nodeValue.replace(/\s*:\s*$/, '');
      stilWeg(dt); stilWeg(dd); dl.appendChild(dt); dl.appendChild(dd);
    }
    var box = mk('div', 'l-begriffe'); box.appendChild(mkh('p', 'l-label', esc(w('begriffe')))); box.appendChild(dl);
    return box;
  }
  // R9 (Sase 24.11.): Lernziele schreiben Formeln als Text („z = |z|e^{iφ}“) — hoch- und tiefgestellt setzen, nichts sonst ändern
  function texHoch(el) {
    var RX = /\^\{([^{}]{1,24})\}|_\{([^{}]{1,24})\}/, w = D.createTreeWalker(el, 4), n, alle = [];
    while ((n = w.nextNode())) if (RX.test(n.nodeValue)) alle.push(n);
    alle.forEach(function (n) {
      var t = n.nodeValue, f = D.createDocumentFragment(), m;
      while ((m = RX.exec(t))) {
        if (m.index) f.appendChild(D.createTextNode(t.slice(0, m.index)));
        f.appendChild(mk(m[1] != null ? 'sup' : 'sub', 'l-hoch', m[1] != null ? m[1] : m[2])); t = t.slice(m.index + m[0].length);
      }
      if (t) f.appendChild(D.createTextNode(t)); n.parentNode.replaceChild(f, n);
    });
  }
  function tabelle(tab, ctx) {
    var rows = [].slice.call(tab.querySelectorAll('tr'));
    var cols = rows.length ? Math.max.apply(null, rows.map(function (r) { return r.children.length; })) : 0;
    var lern = rows.length && /^K[1-6]$/.test(txt(rows[0].children[0] || mk('i')));
    if (lern) {          // Lernziele: Stufe · Niveau · Satz → Liste mit Wörtern
      var ul = mk('ul', 'l-ziele');
      rows.forEach(function (r) {
        var c = r.children, k = txt(c[0]), n = txt(c[1]), li = mk('li'), s = mk('span', 'l-ziel-t');
        while (c[2] && c[2].firstChild) s.appendChild(c[2].firstChild);
        stilWeg(s); texHoch(s); li.appendChild(s);
        var m = mk('span', 'l-ziel-m', [w('stufen')[k] || k, w('niveau')[n] || n].filter(Boolean).join(', '));
        m.title = k; li.appendChild(m); ul.appendChild(li);
      });
      return ul;
    }
    if (cols === 2) {
      var dl = mk('dl', 'l-begriffe-dl');
      rows.forEach(function (r) {
        var dt = mk('dt'), dd = mk('dd');
        while (r.children[0] && r.children[0].firstChild) dt.appendChild(r.children[0].firstChild);
        while (r.children[1] && r.children[1].firstChild) dd.appendChild(r.children[1].firstChild);
        stilWeg(dt); stilWeg(dd); dl.appendChild(dt); dl.appendChild(dd);
      });
      var box = mk('div', 'l-begriffe' + (ctx && ctx.breit ? ' l-breit' : '')); box.appendChild(dl);
      return box;
    }
    stilWeg(tab); tab.classList.add('l-tab');
    var sc = mk('div', 'l-tab-box'); sc.appendChild(tab); sc.setAttribute('tabindex', '0');
    return sc;
  }
  // ein Kasten der Lesefassung → Bausteine in out
  function inhalt(box, out, ctx) {
    var run = [];
    function flush() { if (run.length) { var p = absatz(out, run, ctx.pcls); if (p && ctx.onP) ctx.onP(p); } run = []; }
    function walk(parent) {
      [].slice.call(parent.childNodes).forEach(function (n) {
        if (n.nodeType === 8) return;
        if (n.nodeType === 1 && n.tagName === 'BR') { if (run.length && run[run.length - 1].nodeType === 1 && run[run.length - 1].tagName === 'BR') { run.pop(); flush(); } else run.push(n); return; }
        if (istInline(n)) { run.push(n); return; }
        if (n.nodeType !== 1) return;
        var t = n.tagName.toLowerCase();
        if (t === 'svg') { flush(); var fd = mk('div'); fd.appendChild(n); out.appendChild(formel(fd, ctx)); return; }
        if (t === 'table') { flush(); out.appendChild(tabelle(n, ctx)); return; }
        if (t === 'ul' || t === 'ol') { flush(); stilWeg(n); n.classList.add('l-liste'); out.appendChild(n); return; }
        if (t === 'details') { flush(); return; }
        if (n.hasAttribute('data-nbrw-l')) {     // ein Sprachstück mit Blöcken darin: die Sprache bleibt an einem Behälter
          flush(); var sp = mk('div', 'l-spr'); sp.setAttribute('data-nbrw-l', n.getAttribute('data-nbrw-l')); if (n.hasAttribute('hidden')) sp.setAttribute('data-l-aus', '1');
          out.appendChild(sp); inhalt(n, sp, ctx); return;
        }
        if (t === 'hr') { flush(); return; }
        if (/^h[1-6]$/.test(t)) { flush(); var h = mk('h3', 'l-zw'); while (n.firstChild) h.appendChild(n.firstChild); stilWeg(h); out.appendChild(h); return; }
        if (nurFormel(n) && n.querySelector('svg.nbr-nbplot')) { flush(); var pf = mk('figure', 'l-abb l-abb-frei'); out.appendChild(pf); frei(pf, n.querySelector('svg').outerHTML); return; }
        if (nurFormel(n)) { flush(); out.appendChild(formel(n, ctx)); return; }
        var grid = (n.getAttribute('style') || '').indexOf('inline-grid') >= 0 ? n : n.querySelector(':scope > div[style*="inline-grid"]');
        if (grid && grid.children.length >= 2 && !n.querySelector('svg + svg')) { flush(); out.appendChild(begriffeAus(grid)); return; }
        if (n.id && !(n.textContent || '').trim() && !n.querySelector('svg')) { flush(); var a = mk('span', 'l-anker'); a.id = n.id; out.appendChild(a); return; }
        if (n.id && /ref\d+/.test(n.id)) { flush(); var q = mk('p', 'l-quelle'); q.id = n.id; while (n.firstChild) q.appendChild(n.firstChild); stilWeg(q); out.appendChild(q); return; }
        flush(); walk(n); flush();
      });
    }
    walk(box); flush();
  }
  function formel(div, ctx) {
    var svg = div.querySelector('svg'), f = mk('div', 'l-formel');
    f.setAttribute('role', 'math');
    if (svg) { svg.classList.add('l-formel-svg'); f.appendChild(svg); var lab = svg.getAttribute('aria-label'); if (lab) f.setAttribute('aria-label', lab); }
    if (ctx && ctx.nr && !ctx.ohneNr) { eqn++; var n = mk('span', 'l-eqnr', '(' + ctx.nr + '.' + eqn + ')'); n.setAttribute('aria-hidden', 'true'); f.appendChild(n); }
    return f;
  }
  function kasten(nb) {     // .nbr-nbbox → art
    var c = nb.className || '';
    if (/nbbox-interp|nbkey/.test(c)) return 'merk';
    if (/nbbox-warn/.test(c)) return 'warn';
    if (/nbbox-ex/.test(c)) return 'ex';
    if (/nbbox-viz/.test(c)) return 'viz';
    return 'text';
  }
  function bloecke(src, out, ctx) {
    [].slice.call(src.childNodes).forEach(function (n) {
      if (n.nodeType !== 1) { if (n.nodeType === 3 && n.nodeValue.trim()) { var p = mk('p', 'l-lt'); p.appendChild(n); out.appendChild(p); } return; }
      if (n.tagName === 'SUMMARY') return;
      if (n.tagName === 'DETAILS') {
        var k = n.getAttribute('data-kind');
        if (k === 'viz') return abbildung(n, out, ctx);
        if (k === 'practice') return uebung(n, out, ctx);
        if (k === 'code') return codeKarte(n, out, ctx);
        var sub = mk('div', 'l-teil'); var h = mk('h2', 'l-zw2', kopfText(n)); sub.appendChild(h); bloecke(n, sub, ctx); out.appendChild(sub); return;
      }
      if (n.hasAttribute('data-nbrw-gate')) {
        var g = n; var inner = [].slice.call(g.childNodes); var holder = mk('div'); inner.forEach(function (x) { holder.appendChild(x); });
        g.removeAttribute('style'); g.classList.add('l-tor'); out.appendChild(g); bloecke(holder, g, ctx); ctx.tor = g; return;
      }
      if (n.classList.contains('nbrw-task') || n.classList.contains('nbrw-copy')) return;
      var nb = n.querySelector(':scope > .nbr-nbbox') || (n.classList.contains('nbr-nbbox') ? n : null);
      if (nb) {
        var art = kasten(nb);
        if (art === 'merk' || art === 'warn') {
          var as = mk('aside', 'l-merk' + (art === 'warn' ? ' l-warn' : ''));
          as.setAttribute('aria-label', w(art === 'warn' ? 'achtung' : 'merksatz'));
          as.appendChild(mkh('p', 'l-label', ic(art === 'warn' ? 'warn' : 'merk') + esc(w(art === 'warn' ? 'achtung' : 'merksatz'))));
          var inn = mk('div', 'l-merk-t'); inhalt(nb, inn, { nr: ctx.nr, ohneNr: true, pcls: 'l-mt', onP: ctx.onP }); as.appendChild(inn);
          if (art === 'merk' && ctx.merk) ctx.merk.push(inn);
          out.appendChild(as); return;
        }
        inhalt(nb, out, ctx); return;
      }
      var ink = n.querySelector('.nbr-nbink');
      if (ink) { if (!ctx.inkWeg) { var q = mk('p', 'l-notiz-klein'); while (ink.firstChild) q.appendChild(ink.firstChild); stilWeg(q); out.appendChild(q); } return; }
      var an = n.querySelector(':scope > span[id]');
      if (an && !(n.textContent || '').trim() && !n.querySelector('svg')) { var a = mk('span', 'l-anker'); a.id = an.id; out.appendChild(a); return; }
      if (!(n.textContent || '').trim() && !n.querySelector('svg,img,table')) return;
      inhalt(n, out, ctx);
    });
  }

  // ---------------------------------------------------------------- Abbildungen
  var ABB = [];
  function abbildung(det, out, ctx) {
    var sl = det.querySelector('.nbrw-slider'), hold = mk('div');
    [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY' && c !== sl) hold.appendChild(c); });
    var plots = [].slice.call(hold.querySelectorAll('svg.nbr-nbplot,img.nbr-nbplot')).map(function (p) {
      var box = p.closest('.nbread-b') || p.parentNode, html = p.outerHTML; p.remove();
      if (box && !(box.textContent || '').trim() && !box.querySelector('svg,img')) box.remove();
      return html;
    });
    bloecke(hold, out, { nr: ctx.nr, ohneNr: true, abschnitte: [], onP: ctx.onP });
    ctx.abb = (ctx.abb || 0) + 1;
    var nr = ctx.nr + '.' + ctx.abb, li = lk(ctx.i);
    var fig = mk('figure', 'l-abb'); fig.id = 'l-' + ID + '-k' + ctx.nr + '-abbildung' + (ctx.abb > 1 ? '-' + ctx.abb : '');
    fig.setAttribute('data-abschnitt', 'abbildung');
    var kz = mk('div', 'l-kopfz'), h = mk('h3', 'l-abb-t', li.figur || f('abbN1', nr)); h.id = fig.id + '-t';
    kz.appendChild(h); kz.appendChild(mkh('span', 'l-label', ic('abb') + esc(f('abbN1', nr)))); fig.appendChild(kz);
    fig.setAttribute('aria-labelledby', h.id);
    ctx.abschnitte.push({ id: fig.id, art: 'abbildung', name: f('abbN1', nr) });
    out.appendChild(fig);
    plots.forEach(function (h0) { frei(fig, h0); });
    if (!sl) return;
    var abl = mk('div', 'l-ablesen'); abl.setAttribute('aria-live', 'polite');
    var bild2 = mk('div', 'l-abb-bild'), leg = mk('ul', 'l-legende');
    fig.appendChild(abl); fig.appendChild(bild2); fig.appendChild(leg);
    sl.classList.add('l-regler-box'); sl.removeAttribute('style'); fig.appendChild(sl);
    var fuss = mk('div', 'l-abb-fuss'); fig.appendChild(fuss);
    var A = { fig: fig, sl: sl, abl: abl, bild: bild2, leg: leg, fuss: fuss, nr: ABB.filter(function (x) { return x.sl; }).length, kap: ctx.nr };
    ABB.push(A);
    var fg = sl.querySelector('.nbrw-fig'); if (fg) { zeigeFrame(A, fg.innerHTML); fg.innerHTML = ''; fg.style.display = 'none'; }
  }
  // ein festes Bild (ohne Regler): wie ein Vorschaubild, am Handy ebenso neu beschriftet
  function frei(fig, html) {
    var A = { fig: fig, abl: mk('div', 'l-ablesen'), bild: mk('div', 'l-abb-bild'), leg: mk('ul', 'l-legende'), nr: -1, statisch: true };
    fig.appendChild(A.abl); fig.appendChild(A.bild); fig.appendChild(A.leg); ABB.push(A); zeigeFrame(A, html);
    return A;
  }
  // ein Bild (Vorschau oder live): Ablesewerte nach oben, SVG ins Bild, am Handy neu beschriftet
  // R9 (24.11.2026, Sase Punkt 10) — ABBILDUNGEN AM HANDY: hat der Bau eine Handy-Fassung (Felder untereinander, toolkit
  // fig_to_html → handy.<lang>.json, Schlüssel data-hk), zeigt der Leser am Handy (≤ 760 px) sie statt der breiten. Nur das SVG wird
  // getauscht; Kopfwerte und Legende bleiben. Wird das Fenster breit oder schmal, zeichnet abbAlle() die passende Fassung neu.
  function handyFassung(html) {
    var H = NSL.handy; if (!H || !hsJetzt()) return html;
    var m = /<svg\b[^>]*\sdata-hk="([0-9a-f]{10})"[^>]*>/.exec(html);
    if (!m || /\sdata-handy=/.test(m[0]) || typeof H[m[1]] !== 'string') return html;
    var i = html.indexOf(m[0]), j = html.indexOf('</svg>', i);
    return j < 0 ? html : html.slice(0, i) + H[m[1]] + html.slice(j + 6);
  }
  var NSL = W.DIGICHEMJN || {};
  function hsJetzt() { try { return W.matchMedia('(max-width: 760px)').matches; } catch (e) { return (W.innerWidth || 0) <= 760; } }   // wie der Lader
  // R9 (Dirigent): Kopfwerte auf Deutsch mit Dezimalkomma und echtem Minus — auch die, die Python im Browser zeichnet (das
  // Programm des Reglers stammt aus dem englischen Lauf). Englisch: nur das führende Minus wie bisher.
  function kopfZahl(v) {
    v = String(v || '');
    if (!de) return v.replace(/^-(?=\d)/, '\u2212');
    return v.replace(/(\d)\.(?=\d)/g, '$1,').replace(/(^|[^\w.,])-(?=\s?\d)/g, '$1\u2212');
  }
  function zeigeFrame(A, html) {
    A.h0 = html; A.hs = hsJetzt(); html = handyFassung(html);   // R9
    var t = D.createElement('template'); t.innerHTML = html;
    var ro = [].slice.call(t.content.querySelectorAll('.nbr-nbread'));
    var paare = [];
    ro.forEach(function (r) {
      [].forEach.call(r.querySelectorAll(':scope > span'), function (s) {
        var k = s.querySelector('.nbr-nbread-k'), b = s.querySelector('b');
        if (b) paare.push([k ? txt(k) : '', txt(b)]);
      });
      r.remove();
    });
    A.abl.innerHTML = '';
    paare.forEach(function (p) {
      var d = mk('div', 'l-zahl' + (/[A-Za-zÄÖÜäöü]{4,}/.test(p[1]) ? ' l-wort' : ''));
      d.appendChild(mk('b', '', kopfZahl(p[1]))); d.appendChild(mk('span', '', p[0] || ' '));
      A.abl.appendChild(d);
    });
    var svg = t.content.querySelector('svg');
    A.bild.innerHTML = '';
    if (svg) {
      svg.removeAttribute('width'); svg.removeAttribute('height');
      svg.setAttribute('class', (svg.getAttribute('class') || '') + ' l-plot');
      svg.removeAttribute('style'); svg.setAttribute('role', 'img');
      var al = txt(A.fig.querySelector('.l-abb-t') || mk('i')) + (paare.length ? ': ' + paare.map(function (p) { return (p[0] ? p[0] + ' ' : '') + p[1]; }).join(', ') : '');
      svg.setAttribute('aria-label', al);
      A.bild.appendChild(svg); A.svg = svg; A.w0 = 0;
      if (A.tafel && !tafelBinde(A, svg)) tafelAus(A);     // Stufe 3: die Tafel zeichnet in jedes neue Bild (Handy, Rahmen je Wert)
      abbFix(A);
      if (A.tafel) tafelMale(A);
    } else {
      var img = t.content.querySelector('img'); if (img) { img.removeAttribute('style'); img.className = 'l-plot-img'; A.bild.appendChild(img); }
    }
  }
  // Am Handy schrumpft die Abbildung mit der Spalte (Faktor ≈ 0,5; R2: Beschriftung 6–8 px). Hier wird sie für die Breite
  // neu beschriftet: jede Schrift so groß, dass sie auf dem Bildschirm ≥ 14,5 px misst; die Zeichenfläche wächst um den
  // Rand, den der größere Text braucht; Achsenbeschriftungen, die sich dann überdecken, fallen in Stufen aus (jede zweite);
  // eine Legende im Bild wird darunter als Liste gezeigt. Am Desktop bleibt alles, wie matplotlib es zeichnet (≥ 14,5 px).
  var ZIEL = 14.5;
  function abbFix(A) {
    var svg = A.svg; if (!svg || !svg.isConnected || !svg.viewBox || !svg.viewBox.baseVal) return;
    var vb0 = A.vb0 || (A.vb0 = [svg.viewBox.baseVal.x, svg.viewBox.baseVal.y, svg.viewBox.baseVal.width, svg.viewBox.baseVal.height]);
    if (svg.getAttribute('data-l-vb0') == null) svg.setAttribute('data-l-vb0', vb0.join(' '));
    var texts = [].slice.call(svg.querySelectorAll('text'));
    texts.forEach(function (t) {
      if (t.getAttribute('data-l-fs') == null) {
        var m = /font-size:\s*([\d.]+)px/.exec(t.getAttribute('style') || '') || [0, t.getAttribute('font-size') || '12'];
        t.setAttribute('data-l-fs', String(parseFloat(m[1]) || 12));
      }
    });
    var cw = A.bild.clientWidth || svg.getBoundingClientRect().width;
    if (!cw) return;
    A.w0 = cw;
    var vb = vb0.slice(), k = 0, s = cw / vb[2];
    function setz(fs) { texts.forEach(function (t) { var o = +t.getAttribute('data-l-fs'); t.style.fontSize = Math.max(o, fs) + 'px'; }); }
    var klein = s * Math.min.apply(null, texts.map(function (t) { return +t.getAttribute('data-l-fs'); }).concat([99])) < ZIEL - 0.01;
    svg.setAttribute('viewBox', vb0.join(' '));
    texts.forEach(function (t) { t.style.fontSize = ''; t.style.display = ''; });
    var lg = svg.querySelector('g[id*="legend"]'); if (lg) lg.style.display = '';
    A.leg.innerHTML = ''; A.leg.hidden = true; A.fig.removeAttribute('data-l-neu'); A.fsMin = 0;
    if (!klein) return;
    A.fig.setAttribute('data-l-neu', '1');
    if (lg) { legendeRaus(A, lg); lg.style.display = 'none'; }
    for (k = 0; k < 3; k++) {
      s = cw / vb[2];
      setz(ZIEL / s);
      ausduennen(svg, texts);
      var bb = null;
      texts.forEach(function (t) {
        if (t.style.display === 'none' || (lg && lg.contains(t))) return;
        var b; try { b = t.getBBox(); } catch (e) { return; }
        var m = t.getCTM && t.getCTM(), sm = svg.getCTM && svg.getCTM();
        var pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]];
        if (m && sm) {
          var inv = sm.inverse().multiply(m);
          pts = pts.map(function (p) { return [inv.a * p[0] + inv.c * p[1] + inv.e, inv.b * p[0] + inv.d * p[1] + inv.f]; });
        }
        pts.forEach(function (p) {
          if (!bb) bb = [p[0], p[1], p[0], p[1]];
          bb[0] = Math.min(bb[0], p[0]); bb[1] = Math.min(bb[1], p[1]); bb[2] = Math.max(bb[2], p[0]); bb[3] = Math.max(bb[3], p[1]);
        });
      });
      if (!bb) break;
      var nx = Math.min(vb0[0], bb[0] - 2), ny = Math.min(vb0[1], bb[1] - 2), nx2 = Math.max(vb0[0] + vb0[2], bb[2] + 2), ny2 = Math.max(vb0[1] + vb0[3], bb[3] + 2);
      var nv = [nx, ny, nx2 - nx, ny2 - ny];
      if (Math.abs(nv[2] - vb[2]) < 0.5 && Math.abs(nv[3] - vb[3]) < 0.5) break;
      vb = nv; svg.setAttribute('viewBox', vb.map(function (x) { return Math.round(x * 100) / 100; }).join(' '));
    }
    s = cw / vb[2]; setz(ZIEL / s); ausduennen(svg, texts); A.fsMin = ZIEL / s;   // Stufe 3: die Tafel schreibt ihre Texte ebenso groß
  }
  function ausduennen(svg, texts) {
    // Teilstriche je Achse: überdecken sich die Zahlen, bleibt jede zweite (dann jede dritte …), Anfang und Ende zuerst
    ['xtick', 'ytick'].forEach(function (ax) {
      var gs = [].slice.call(svg.querySelectorAll('g[id*="matplotlib.axis"]'));
      gs.forEach(function (axg) {
        var ts = [].slice.call(axg.querySelectorAll('g[id*="' + ax + '"] text'));
        if (ts.length < 3) return;
        ts.forEach(function (t) { t.style.display = ''; });
        var boxes = ts.map(function (t) { try { return t.getBBox(); } catch (e) { return null; } });
        if (boxes.some(function (b) { return !b; })) return;
        var horiz = ax === 'xtick';
        for (var step = 1; step < ts.length; step++) {
          var ok = true, last = null;
          for (var i = 0; i < ts.length; i += step) {
            var b = boxes[i];
            if (last && (horiz ? b.x < last.x + last.width + 3 && b.x + b.width > last.x - 3 : b.y < last.y + last.height + 1 && b.y + b.height > last.y - 1)) { ok = false; break; }
            last = b;
          }
          if (ok) { ts.forEach(function (t, i) { t.style.display = i % step ? 'none' : ''; }); return; }
        }
      });
    });
  }
  function legendeRaus(A, lg) {
    A.leg.innerHTML = '';
    var ts = [].slice.call(lg.querySelectorAll('text'));
    ts.forEach(function (t) {
      // das Muster davor: die letzte Linie/Marke vor dem Text in der Legende
      var col = '', node = t.closest('g') || t;
      var prev = node.previousElementSibling;
      for (var i = 0; i < 4 && prev && !col; i++) {
        var p = prev.querySelector('path,use,rect') || (/^(path|use|rect)$/i.test(prev.tagName) ? prev : null);
        if (p) { var cs = W.getComputedStyle(p); col = cs.stroke && cs.stroke !== 'none' ? cs.stroke : (cs.fill && cs.fill !== 'none' ? cs.fill : ''); }
        prev = prev.previousElementSibling;
      }
      var li = mk('li'), sw = mk('i'); if (col) sw.style.background = col; li.appendChild(sw); li.appendChild(mk('span', '', t.textContent)); A.leg.appendChild(li);
    });
    A.leg.hidden = !ts.length;
  }
  var abbT = 0;
  function abbAlle() {
    var hs = hsJetzt();   // R9: über die Grenze 760 px → die andere Fassung zeichnen (am Handy erst die Handy-Fassungen holen)
    if (hs && !NSL.handy && NSL.handyLaden && !abbAlle.holt) { abbAlle.holt = 1; NSL.handyLaden().then(function () { abbAlle(); }); }
    ABB.forEach(function (A) {
      if (A.h0 && A.hs !== hs) { zeigeFrame(A, A.h0); return; }
      if (A.svg && A.fig.offsetParent !== null && Math.abs((A.bild.clientWidth || 0) - (A.w0 || 0)) > 1) abbFix(A);
    });
    glosAbstand();
  }
  W.addEventListener('resize', function () { W.clearTimeout(abbT); abbT = W.setTimeout(abbAlle, 150); });

  // Regler: Vorschau (Bilder des Baus) zuerst, dann live mit Python (wie E38 J3, neue Gestalt)
  function inflate(b64) {
    var bin = W.atob(b64), u = new W.Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return new W.Response(new W.Blob([u]).stream().pipeThrough(new W.DecompressionStream('deflate'))).text().then(JSON.parse);
  }
  function j3Py(nr) {
    var R = DAT && DAT.regler, r = null;
    if (W.Array.isArray(R)) for (var i = 0; i < R.length; i++) if (R[i] && +R[i].nr === nr) r = R[i];
    var p = r && (r.py || r.live);
    if (!p || typeof p !== 'object') return null;
    var code = p.code || p.quelle, fn = p.fn || p.funktion, ps = p.params || p.parameter;
    if (typeof code !== 'string' || !/^[A-Za-z_]\w*$/.test(String(fn || '')) || !W.Array.isArray(ps)) return null;
    return { code: code, fn: fn, html: /^[A-Za-z_]\w*$/.test(String(p.html || '')) ? p.html : '', params: ps, spec: p.spec || [], pkgs: W.Array.isArray(p.pkgs) ? p.pkgs : ['numpy', 'matplotlib'] };
  }
  function jn(s) { var v = parseFloat(String(s).replace(',', '.').replace(/[−–]/g, '-')); return isFinite(v) && /^\s*[-+−–]?[\d.,]/.test(String(s)) ? v : null; }
  function regler(A) {
    if (tafelStart(A)) return;
    reglerPy(A);
  }
  // ---------------------------------------------------------------- Stufe 3: die Tafel (Abbildung im Browser, 21-tafel.js + 22-plaene.js)
  // Regler mit vollem Bereich ab dem ersten Moment, Punkt greifen und ziehen, Kopfwerte sofort; Python nur, wo kein Plan ist.
  function tafelDaten(el) {
    var b = el.getAttribute('data-tafel'); if (!b) return null;
    try { return JSON.parse(decTxt(b)); } catch (e) { return null; }
  }
  function tafelStart(A) {
    var el = A.sl, T = tafelDaten(el), PL = W.__nbPlaene, TF = W.__nbTafel;
    if (!T || !PL || !TF || !PL[T.p] || !A.svg) return false;
    var plan = PL[T.p], spec = (T.s || []).filter(function (x) { return x && x.name; });
    var v = {}; spec.forEach(function (x) { v[x.name] = x.value; }); for (var k0 in T.v) if (v[k0] == null) v[k0] = T.v[k0];
    var t = TF.neu({ plan: plan, daten: T, de: function () { return de; }, zahl: function (x) { return kopfZahl(x); },
      onZieh: function (neu) { tafelSetze(A, neu, true); }, onHover: function () { tafelMale(A); },
      onStart: function () { A.fig.setAttribute('data-zieht', '1'); }, onEnde: function () { A.fig.removeAttribute('data-zieht'); tafelMale(A); } });
    A.tafel = t; A.tv = v; A.tspec = spec; A.tplan = plan; A.tT = T; A.t0 = v; A.th0 = A.h0;
    A.tv0 = JSON.parse(JSON.stringify(v));
    if (!tafelBinde(A, A.svg) || !tafelMale(A)) { A.tafel = null; return false; }
    // die Regler: je Wert eine Zeile, Knöpfe für Stufen (Menü oder Plan), sonst ein Regler mit vollem Bereich
    [].forEach.call(el.querySelectorAll('.nbrw-range,.nbrw-val'), function (x) { x.remove(); });
    var zeilen = mk('div', 'l-regler'); A.tz = [];
    spec.forEach(function (x, q) {
      var z = mk('div', 'l-rz'); z.setAttribute('data-q', String(q)); z.setAttribute('data-name', x.name);
      var rid = 'l-r-' + ID + '-' + A.nr + '-' + q, lab = mk('label', 'l-rname', x.desc || x.name);
      var stufen = plan.regler && plan.regler[x.name], opts = x.art === 'menu' ? x.options : stufen ? stufen.map(function (l, i) { return [l, (x.min || 0) + i]; }) : null;
      var Z0 = { q: q, x: x, z: z };
      z.appendChild(lab);
      if (opts) {
        z.classList.add('l-rz-menu'); lab.id = rid;
        var seg = mk('div', 'l-seg'); seg.setAttribute('role', 'group'); seg.setAttribute('aria-labelledby', rid);
        opts.forEach(function (o) {
          var l = Array.isArray(o[0]) ? o[0][de ? 1 : 0] : String(o[0]), wv = o[1];
          var b = btn('l-segb', esc(l), function () { var n = {}; n[x.name] = wv; tafelSetze(A, n, false); }, null);
          b.setAttribute('data-wert', JSON.stringify(wv)); seg.appendChild(b);
        });
        z.appendChild(seg); Z0.seg = seg;
      } else {
        var r = mk('input', 'l-range'); r.type = 'range'; r.id = rid; lab.htmlFor = rid;
        r.min = String(x.min); r.max = String(x.max); r.step = x.step > 0 ? String(x.step) : 'any'; r.value = String(v[x.name]);
        var out = mk('output', 'l-rwert'); out.setAttribute('for', rid);
        r.addEventListener('input', function () { var n = {}; n[x.name] = +r.value; tafelSetze(A, n, false); });
        z.appendChild(r); z.appendChild(out);
        var sk = mk('div', 'l-skala'); sk.setAttribute('aria-hidden', 'true');
        sk.innerHTML = '<span>' + esc(tafelZahl(x, x.min)) + '</span><span>' + esc(tafelZahl(x, x.max)) + '</span>'; z.appendChild(sk);
        Z0.r = r; Z0.out = out;
      }
      zeilen.appendChild(z); A.tz.push(Z0);
    });
    el.insertBefore(zeilen, el.firstChild);
    el.setAttribute('data-live', 'tafel'); el.setAttribute('data-ready', '1');
    A.fig.setAttribute('data-tafel', T.p);
    var hinw = mk('span', 'l-abb-hinweis', w(plan.griffe ? 'tafelZiehen' : 'abbZiehen')); A.fuss.appendChild(hinw);
    var knoepfe = mk('span', 'l-abb-knoepfe'); A.fuss.appendChild(knoepfe);
    A.reset = function () { tafelSetze(A, JSON.parse(JSON.stringify(A.tv0)), false); };
    knoepfe.appendChild(btn('l-link', ic('zurueck', 'l-k') + esc(w('zurueck')), function () { A.reset(); }));
    codeKnopf(A, knoepfe);
    el.__nbrwShow = function (s, j) { var x = spec[s]; if (!x) return; var n = {}; n[x.name] = j; tafelSetze(A, n, false); };
    tafelRegler(A);
    return true;
  }
  function tafelZahl(x, val) {
    if (x.art === 'int') return kopfZahl(String(Math.round(val)));
    var s = +x.step, m = /\.(\d+)$/.exec(String(s)), d = s > 0 && s < 1 ? (m ? Math.min(6, m[1].length) : 3) : 1;
    return kopfZahl((+val).toFixed(d));
  }
  // Werte setzen: auf Stufe und Bereich des Reglers, dann malen (Ziehen: höchstens einmal je Bild)
  function tafelSetze(A, neu, ziehen) {
    var v = A.tv, rahmen = false, anders = false;
    A.tspec.forEach(function (x) {
      if (!(x.name in neu)) return;
      var val = neu[x.name];
      if (x.art !== 'menu') {
        val = +val; if (!isFinite(val)) return;
        var st = +x.step || 0;
        if (st > 0) val = x.min + Math.round((val - x.min) / st) * st;
        val = Math.min(x.max, Math.max(x.min, val));
        val = x.art === 'int' ? Math.round(val) : Math.round(val * 1e9) / 1e9;
      }
      if (v[x.name] !== val) { v[x.name] = val; anders = true; if ((A.tT.r || []).indexOf(x.name) >= 0) rahmen = true; }
    });
    if (!anders) return;
    if (rahmen) { tafelRahmen(A); return; }
    if (ziehen) { if (!A.traf) A.traf = W.requestAnimationFrame(function () { A.traf = 0; tafelMale(A); tafelRegler(A); }); }
    else { tafelMale(A); tafelRegler(A); }
  }
  // ein Regler, der den Rahmen ändert (Σ/Π): das Bild des Baus für diesen Wert, dann neu binden
  function tafelRahmen(A) {
    var T = A.tT, key = null;
    (T.r || []).forEach(function (n) { var k = n + '=' + String(A.tv[n]); if (T.f && T.f[k]) key = k; });
    A.tAchsen = key ? T.f[key].a : T.a;
    zeigeFrame(A, key ? T.f[key].h : A.th0);
    tafelRegler(A);
  }
  function tafelBinde(A, svg) { return A.tafel.binde(svg, A.tAchsen || (A.tT && A.tT.a)); }
  function tafelAus(A) { A.tafel = null; A.fig.removeAttribute('data-tafel'); }
  function tafelMale(A) {
    if (!A.tafel) return false;
    var ok = A.tafel.male(A.tv, A.fsMin || 0);
    if (ok) tafelKopf(A);
    A.fig.setAttribute('data-tafel-ms', String(Math.round(A.tafel.ms * 100) / 100));
    return ok;
  }
  // Kopfwerte aus dem Plan: dieselben Kästchen wie das Python-Bild (l-zahl), nur der Text ändert sich; Breite wächst nur (nichts springt)
  function tafelKopf(A) {
    var P = A.tplan.werte ? A.tplan.werte(A.tv) : [], box = A.abl;
    function sp(x) { return Array.isArray(x) ? x[de ? 1 : 0] : String(x); }
    if (box.children.length !== P.length || box.getAttribute('data-tafel-n') !== String(P.length)) {
      box.innerHTML = ''; box.setAttribute('data-tafel-n', String(P.length));
      P.forEach(function () { var d = mk('div', 'l-zahl'); d.appendChild(mk('b')); d.appendChild(mk('span')); box.appendChild(d); });
    }
    P.forEach(function (p, i) {
      var d = box.children[i], wert = sp(p[1]), wort = /[A-Za-zÄÖÜäöü]{4,}/.test(wert), b = d.firstChild, s = d.lastChild;
      d.className = 'l-zahl' + (wort ? ' l-wort' : '') + (p[2] ? ' l-' + p[2] : '');
      var t = kopfZahl(wert); if (b.textContent !== t) b.textContent = t;
      var l = sp(p[0]) || ' '; if (s.textContent !== l) s.textContent = l;
      if (!wort && !hsJetzt()) { var bw = b.offsetWidth; if (bw > (+d.getAttribute('data-mw') || 0)) { d.setAttribute('data-mw', String(bw)); d.style.minWidth = bw + 'px'; } }
    });
    if (A.svg) A.svg.setAttribute('aria-label', txt(A.fig.querySelector('.l-abb-t') || mk('i')) + ': ' + P.map(function (p) { return (sp(p[0]) ? sp(p[0]) + ' ' : '') + kopfZahl(sp(p[1])); }).join(', '));
  }
  function tafelRegler(A) {
    (A.tz || []).forEach(function (Z0) {
      var x = Z0.x, val = A.tv[x.name];
      if (Z0.r) {
        if (+Z0.r.value !== val) Z0.r.value = String(val);
        var pc = x.max > x.min ? (val - x.min) / (x.max - x.min) * 100 : 0; Z0.r.style.setProperty('--p', pc + '%');
        var vt = tafelZahl(x, val); Z0.out.textContent = vt; Z0.r.setAttribute('aria-valuetext', (x.desc || x.name) + ' ' + vt);
      }
      if (Z0.seg) [].forEach.call(Z0.seg.children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-wert') === JSON.stringify(val))); });
    });
  }
  function reglerPy(A) {
    var el = A.sl, rs = [].slice.call(el.querySelectorAll('.nbrw-range')), os = [].slice.call(el.querySelectorAll('.nbrw-val'));
    var LV0 = j3Py(A.nr), want = null;
    // Gestalt: je Regler eine Zeile (Name · Regler · Wert), Menüs als Segmente
    var zeilen = mk('div', 'l-regler');
    rs.forEach(function (r, q) {
      var o = os[q], desc = o ? o.getAttribute('data-desc') : (r.getAttribute('aria-label') || '');
      var z = mk('div', 'l-rz'); z.setAttribute('data-q', String(q));
      var lab = mk('label', 'l-rname', desc); var rid = 'l-r-' + ID + '-' + A.nr + '-' + q; r.id = rid; lab.htmlFor = rid;
      r.removeAttribute('style'); r.classList.add('l-range');
      if (o) { o.removeAttribute('style'); o.classList.add('l-rwert'); o.setAttribute('for', rid); }
      z.appendChild(lab); z.appendChild(r); if (o) z.appendChild(o);
      var sk = mk('div', 'l-skala'); sk.setAttribute('aria-hidden', 'true'); z.appendChild(sk);
      zeilen.appendChild(z);
      r.addEventListener('input', function () { if (!el.__nbrwShow) want = r; });
    });
    el.insertBefore(zeilen, el.firstChild);
    var hinw = mk('span', 'l-abb-hinweis', w('abbZiehen')); A.fuss.appendChild(hinw);
    var knoepfe = mk('span', 'l-abb-knoepfe'); A.fuss.appendChild(knoepfe);
    if (!W.DecompressionStream || !W.Blob || !W.Response) return;
    el.setAttribute('data-live', 'vorschau');
    inflate(el.getAttribute('data-z')).then(function (P) {
      var cur0 = -1, live = null, liveP = null, busy = false, again = false, lt = 0;
      var par = LV0 ? rs.map(function (r, q) {
        var c = P.c[q] || { l: [] }, p0 = LV0.params[q] || {}, nums = c.l.map(jn), isN = nums.every(function (x) { return x != null; });
        return { name: p0.name || r.getAttribute('aria-label'), num: isN && p0.min != null && p0.max != null, nums: nums,
                 min: +p0.min, max: +p0.max, step: +p0.step || 0, value: p0.value != null ? +p0.value : nums[c.d] };
      }) : null;
      var menu = rs.map(function (r, q) { var c = P.c[q] || { l: [] }; return !c.l.every(function (x) { return jn(x) != null; }); });
      function stageOf(q, x) { var n = par[q].nums, k = 0; for (var i = 1; i < n.length; i++) if (Math.abs(n[i] - x) < Math.abs(n[k] - x)) k = i; return k; }
      function fmt(q, x) { var s = par[q].step, m = /\.(\d+)$/.exec(String(s)), d = s > 0 && s < 1 ? (m ? Math.min(6, m[1].length) : 3) : 0; return zahlTxt(x, d); }
      function istLive(q) { return !!(par && par[q] && par[q].num && live); }
      function wert(q, v) { var c = P.c[q]; return istLive(q) ? fmt(q, +v) : String(c.l[v] != null ? c.l[v] : v).replace(/^-/, '−'); }
      function kw() {
        var o = {};
        rs.forEach(function (r, q) { o[par[q].name] = istLive(q) ? +r.value : (jn(P.c[q].l[+r.value]) != null ? jn(P.c[q].l[+r.value]) : P.c[q].l[+r.value]); });
        return o;
      }
      function pct(r) { var a = +r.min, b = +r.max, v = +r.value; return b > a ? (v - a) / (b - a) * 100 : 0; }
      function skala(q) {
        var r = rs[q], sk = zeilen.children[q].querySelector('.l-skala'), c = P.c[q];
        if (menu[q]) { sk.innerHTML = ''; return; }
        if (istLive(q)) sk.innerHTML = '<span>' + esc(zahlTxt(+r.min)) + '</span><span>' + esc(zahlTxt(+r.max)) + '</span>';
        else sk.innerHTML = '<span>' + esc(String(c.l[0]).replace(/^-/, '−')) + '</span><span>' + esc(String(c.l[c.l.length - 1]).replace(/^-/, '−')) + '</span>';
      }
      function malWerte() {
        rs.forEach(function (r, q) {
          var o = os[q]; r.style.setProperty('--p', pct(r) + '%');
          var vt = wert(q, r.value); if (o) o.textContent = vt;
          r.setAttribute('aria-valuetext', (o ? o.getAttribute('data-desc') + ' ' : '') + vt);
          var seg = zeilen.children[q].querySelector('.l-seg');
          if (seg) [].forEach.call(seg.children, function (b, i) { b.setAttribute('aria-pressed', String(String(i) === String(r.value))); });
        });
      }
      function show(s, j) {
        var c = P.c[s]; if (!c) return;
        rs[s].value = String(j);
        if (!live) rs.forEach(function (r, q) { if (q !== s) r.value = String(P.c[q].d); });     // Vorschau: ein Regler zur Zeit
        malWerte();
        if (!live) { var fi = c.i[+j] || 0; if (fi !== cur0 && P.f[fi] != null) { zeigeFrame(A, P.f[fi]); cur0 = fi; } el.setAttribute('data-frame', String(fi)); }
        if (LV0) ask();
      }
      function ask() {
        if (el.getAttribute('data-live') === 'aus') return;
        if (!live) {
          var darf = pyOk || (HULL && !schmal() && LV0);
          if (!liveP && darf) {
            el.setAttribute('data-live', 'laedt'); hinw.textContent = w('abbLaedt');
            liveP = py().then(function (Py) {
              return Py.loadPackage(LV0.pkgs).then(function () {
                var ns = Py.globals.get('dict')();
                return Py.runPythonAsync(LV0.code, { globals: ns }).then(function () {
                  live = { P: Py, ns: ns }; el.setAttribute('data-live', 'live'); hinw.textContent = w('abbLive');
                  rs.forEach(function (r, q) { if (par[q].num) { var v0 = par[q].nums[+r.value]; r.min = String(par[q].min); r.max = String(par[q].max); r.step = par[q].step > 0 ? String(par[q].step) : 'any'; r.value = String(v0 != null ? v0 : par[q].value); r.setAttribute('data-live-range', '1'); skala(q); } });
                  malWerte(); ask();
                });
              });
            }).then(null, function () { el.setAttribute('data-live', 'aus'); hinw.textContent = w('abbZiehen'); });
          }
          return;
        }
        if (busy) { again = true; return; }
        busy = true; var my = ++lt, args = JSON.stringify(kw());
        var call = LV0.html ? LV0.html + '(**__import__("json").loads(' + JSON.stringify(args) + '))' : '_nbrw_svg(' + LV0.fn + ', __import__("json").loads(' + JSON.stringify(args) + '))';
        call = '(globals().__setitem__("_NBRW_HANDY_JETZT", ' + (hsJetzt() ? 'True' : 'False') + '), ' + call + ')[1]';   // R9: am Handy die Handy-Fassung
        live.P.runPythonAsync(call, { globals: live.ns }).then(function (h) {
          h = String(h && h.toString ? h.toString() : h || '');
          if (my === lt && /<svg[\s>]/.test(h)) { zeigeFrame(A, h); cur0 = -1; el.setAttribute('data-frame', 'live'); el.setAttribute('data-live-kw', args); }
        }, function () {}).then(function () { busy = false; if (again) { again = false; ask(); } });
      }
      rs.forEach(function (r, q) {
        if (menu[q]) {        // ein Menü: Segmente statt Regler
          var seg = mk('div', 'l-seg'); seg.setAttribute('role', 'group'); seg.setAttribute('aria-label', os[q] ? os[q].getAttribute('data-desc') : '');
          P.c[q].l.forEach(function (lab, i) { seg.appendChild(btn('l-segb', esc(lab), function () { r.value = String(i); show(q, i); }, null)); });
          var z = zeilen.children[q]; z.classList.add('l-rz-menu'); r.hidden = true; if (os[q]) os[q].hidden = true; z.insertBefore(seg, z.querySelector('.l-skala'));
        }
        r.addEventListener('input', function () { show(q, istLive(q) ? +r.value : Math.round(+r.value)); });
        r.addEventListener('pointerdown', function () { if (LV0 && !live) ask(); });
        skala(q);
      });
      A.reset = function () { rs.forEach(function (r, q) { r.value = String(istLive(q) ? par[q].nums[P.c[q].d] : P.c[q].d); }); show(0, +rs[0].value); };
      knoepfe.appendChild(btn('l-link', ic('zurueck', 'l-k') + esc(w('zurueck')), function () { A.reset(); }));
      codeKnopf(A, knoepfe);
      el.setAttribute('data-ready', '1');
      el.__nbrwShow = function (s, j) { show(s, par && par[s] && par[s].num && live ? par[s].nums[j] : j); };
      malWerte();
      if (want) show(+want.getAttribute('data-s'), +want.value);
    }, function () {});
  }
  // „Code der Abbildung“: die Zeichenfunktion des Autors (Python) — auch bei der Tafel, damit man sieht, was gezeichnet wird
  function codeKnopf(A, knoepfe) {
    var LV0 = j3Py(A.nr); if (!LV0 || !ST.code) return;
    var src = renderQuelle(LV0.code);
    if (src) knoepfe.appendChild(btn('l-link', ic('code', 'l-k') + esc(w('abbCode')), function (b) {
      var da = A.fig.querySelector('.l-abb-code');
      if (da) { da.remove(); b.setAttribute('aria-expanded', 'false'); return; }
      var box = mk('div', 'l-editor l-abb-code');
      box.appendChild(mkh('div', 'l-ek', '<span>' + ic('code', 'l-k') + esc(w('abbCodeT')) + '</span>'));
      box.appendChild(zeilenBox(src, false)); A.fig.appendChild(box); b.setAttribute('aria-expanded', 'true');
    }));
  }
  function renderQuelle(code) {      // nur die Zeichenfunktion des Autors (def _render…), nicht die Helfer des Toolkits
    var m = /^def (_render\w*|render\w*)\([\s\S]*?(?=^\S)/m.exec(code + '\n#');
    return m ? m[0].replace(/\s+$/, '') : '';
  }

  // ---------------------------------------------------------------- Python (Pyodide, nur im Browser)
  var PYV = '0.27.7', PYCDN = 'https://cdn.jsdelivr.net/pyodide/v' + PYV + '/full/';
  function pyUrl() { var u = W.DIGICHEMJN && W.DIGICHEMJN.pyodide; return typeof u === 'string' && /^https?:\/\/[^\s]+\/$/.test(u) ? u : PYCDN; }
  var pyP = null, pyOk = false;
  function py() {
    if (pyP) return pyP;
    var URL0 = pyUrl();
    pyP = new W.Promise(function (ok, no) {
      var to = W.setTimeout(function () { no(new Error('timeout')); }, 90000);
      function go() {
        if (!W.loadPyodide) { W.clearTimeout(to); no(new Error('no loader')); return; }
        W.loadPyodide({ indexURL: URL0 }).then(function (P) { W.clearTimeout(to); pyOk = true; ok(P); }, function (e) { W.clearTimeout(to); no(e); });
      }
      if (W.loadPyodide) { go(); return; }
      var s = D.createElement('script'); s.src = URL0 + 'pyodide.js'; s.async = true; s.crossOrigin = 'anonymous';
      s.onload = go; s.onerror = function () { W.clearTimeout(to); no(new Error('load')); };
      (D.head || D.documentElement).appendChild(s);
    });
    pyP.then(null, function () { pyP = null; });
    return pyP;
  }

  // ---------------------------------------------------------------- Zähler je Aufgabe (versuche, zeit, fehler)
  function zahl(kind, key) { return jload('zahl.' + (kind === 'code' ? 'code.' : 'task.') + key, {}); }
  function zahlSetz(kind, key, o) { save('zahl.' + (kind === 'code' ? 'code.' : 'task.') + key, JSON.stringify(o)); }
  function zeitStart(t) { if (!t.t0) t.t0 = now(); }
  function zaehle(t, fehler, fertig) {
    var z = zahl(t.kind, t.key);
    if (fehler !== undefined) { z.versuche = (z.versuche || 0) + 1; if (fehler) z.fehler = String(fehler).slice(0, 80); else delete z.fehler; }
    if (t.t0) { z.zeit = Math.min(7200, (z.zeit || 0) + Math.round((now() - t.t0) / 1000)); t.t0 = fertig ? 0 : now(); }
    zahlSetz(t.kind, t.key, z);
  }

  // ---------------------------------------------------------------- Übungen (Rechnen, Auswahl)
  function j1Item(t) {
    var L0 = DAT && (t.kind === 'code' ? DAT.code : DAT.aufgaben);
    if (!W.Array.isArray(L0)) return null;
    for (var i = 0; i < L0.length; i++) if (L0[i] && L0[i].task === t.key) return L0[i];
    return null;
  }
  function j1Pick(x) {
    if (x == null) return null;
    if (typeof x === 'string') return x;
    if (W.Array.isArray(x)) return x.map(j1Pick).filter(function (y) { return y != null && y !== ''; });
    if (typeof x !== 'object') return String(x);
    if ('gentle' in x || 'standard' in x || 'strict' in x) { var l = diffLv(); return j1Pick(l in x ? x[l] : x.standard); }
    if ('en' in x || 'de' in x) return j1Pick(x[lg] != null ? x[lg] : (x.en != null ? x.en : x.de));
    return null;
  }
  function hints(t) {
    if (t.kind === 'code' || diffLv() === 'strict') return [];
    var it = j1Item(t), h = it ? j1Pick(it.hinweise != null ? it.hinweise : it.hints) : null;
    return W.Array.isArray(h) ? h : (typeof h === 'string' && h ? [h] : []);
  }
  function loesungDaten(t) {
    var it = j1Item(t), s = it ? (it.loesung != null ? it.loesung : it.solution) : null;
    if (s == null) return null;
    if (typeof s === 'object' && !W.Array.isArray(s) && ('code' in s || 'intro' in s)) return { intro: j1Pick(s.intro) || '', code: j1Pick(s.code) || '' };
    s = j1Pick(s);
    return typeof s === 'string' && s ? (t.kind === 'code' ? { intro: '', code: s } : { intro: s, code: '' }) : null;
  }
  var J2TOL = { gentle: 2e-2, standard: 5e-3, strict: 1e-3 };
  function stufen() { var s = DAT && DAT.schwierigkeit && DAT.schwierigkeit.stufen, o = {}; LV.forEach(function (l) { o[l] = s && s[l] && s[l].tol > 0 ? +s[l].tol : J2TOL[l]; }); return o; }
  function tol(t, x, i) {
    var lv = diffLv(), it = j1Item(t), tz = it && it.toleranz && it.toleranz[lv];
    if (W.Array.isArray(tz) && tz[i] > 0) return +tz[i];
    var S = stufen(), b = DAT && DAT.schwierigkeit && LV.indexOf(DAT.schwierigkeit.gebaut) >= 0 ? DAT.schwierigkeit.gebaut : 'standard';
    return Math.abs(x[2] - S[b]) < 1e-12 ? S[lv] : x[2];
  }
  // nb192 (22.12.2026, Sase: so streng, dass Herumprobieren nicht hilft): eine Zahl zählt, wenn sie richtig gerundet ist.
  // Toleranz = min(Toleranz der Aufgabe, halbe Einheit der letzten eingegebenen Stelle): wer mehr Stellen angibt, muss auch dort
  // richtig runden; die Toleranz der Aufgabe (Standard ±0,005 = zwei Nachkommastellen) bleibt die Obergrenze.
  function stellen(raw) {
    var s = String(raw == null ? '' : raw).replace(/\s+/g, '').replace(/[−–]/g, '-');
    if (/e/i.test(s)) return null;
    if (/^[-+]?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, '');
    var m = /[.,](\d*)$/.exec(s); return m ? m[1].length : 0;
  }
  function tolStreng(t, x, i, raw) {
    var tl = tol(t, x, i), d = stellen(raw);
    if (t.a && t.a.z) return tl;      // Zielaufgabe (Regler aufs Ziel): richtig ist alles im Zielkreis, Rundung zählt dort nicht
    return d == null ? tl : Math.min(tl, 0.5 * Math.pow(10, -d) + 1e-9 * Math.max(1, Math.abs(x[1])));
  }
  function nah(v, soll, tl, per) {
    var d = Math.abs(v - soll);
    if (per > 0) { d = ((v - soll) % per + per) % per; d = Math.min(d, per - d); }
    return d <= tl + 1e-12;
  }
  // ein Satz zum Fehler, aus dem Wert selbst (ohne Kernel): Vorzeichen, Größenordnung, knapp, vertauscht, Grad/Bogenmaß, Quadrat/Wurzel, Kehrwert
  function fehlerArt(v, x, alle, t, i, raw) {
    // nb192: die typischen Fehler (Vorzeichen, Zehnerpotenz, Grad, Quadrat …) nur, wenn der Wert genau dazu passt — so streng wie
    // die Prüfung selbst, nicht mehr ±1 %: sonst verriete der Satz, dass man nahe dran ist.
    var soll = x[1], tl = Math.max(tolStreng(t, x, i, raw), 1e-9), rel = function (a, b) { return Math.abs(a - b) <= Math.max(tl * Math.max(1, Math.abs(b / (soll || 1))), 1e-9 * Math.abs(b)) + 1e-12; };
    for (var j = 0; j < alle.length; j++) if (j !== i && Math.abs(alle[j][1] - soll) > tl && nah(v, alle[j][1], tol(t, alle[j], j), alle[j][3])) return ['tausch', f('fTausch', t.felder[j] ? t.felder[j].name : alle[j][0])];
    if (soll !== 0 && rel(-v, soll)) return ['vorzeichen', w('fVorz')];
    if (soll !== 0 && v !== 0) {
      var r = v / soll, lr = Math.log(Math.abs(r)) / Math.LN10;
      var k10 = Math.round(lr), d10 = stellen(raw), b10 = soll * Math.pow(10, k10);
      if (k10 !== 0 && r > 0 && Math.abs(v - b10) <= Math.max(tl * Math.pow(10, k10), d10 == null ? 0 : 0.5 * Math.pow(10, -d10)) + 1e-9 * Math.abs(b10)) return ['groessenordnung', w('fGroesse')];
      if (rel(v, soll * 180 / Math.PI)) return ['grad', w('fGrad')];
      if (rel(v, soll * Math.PI / 180)) return ['bogenmass', w('fRad')];
      if (Math.abs(soll) > 1e-9 && rel(v, soll * soll) && Math.abs(soll) !== 1) return ['quadrat', w('fQuadrat')];
      if (soll > 0 && rel(v, Math.sqrt(soll)) && soll !== 1) return ['wurzel', w('fWurzel')];
      if (rel(v, 1 / soll) && Math.abs(soll) !== 1) return ['kehrwert', w('fKehr')];
    }
    return ['anders', w('fAnders')];
  }
  function pille(st, kind) {
    if (GAST) return '';
    var cls = st === 'solved' ? 'ok' : st === 'skipped' ? 'warn' : '', h;
    if (st === 'solved') h = ic('haken') + esc(w('geloest'));
    else if (st === 'skipped') h = esc(w('ueberspr'));
    else if (st === 'wrong') h = esc(w('falsch'));      // ein Lauf mit Fehler ist „noch nicht gelöst“, nicht „aufgegeben“
    else if (st === 'locked') h = ic('schloss') + esc(w('zu').replace(/^./, function (c) { return c.toUpperCase(); }));
    else h = esc(kind === 'code' ? w('freiwillig') : w('offen'));
    return '<span class="l-pille ' + cls + '">' + h + '</span>';
  }
  function persoenlich(p) {      // „Ihr/Dein persönlicher Wert ist q = 16“ → die Zahl(en) als Merkzeile
    var s = txt(p);
    if (!/pers[öo]nlich|personal value/i.test(s)) return null;
    var bs = [].slice.call(p.querySelectorAll('b')).map(function (b) { return txt(b); }).filter(function (x) { return /=/.test(x) && x.length < 40; });
    if (!bs.length) return null;
    var z = mk('p', 'l-wert-zeile');
    z.innerHTML = '<span class="l-wert">' + ic('person', 'l-k') + esc(f(bs.length > 1 ? 'deineZahlen' : 'deineZahl', bs.join(de ? ' und ' : ' and '))) + '</span><span>' + esc(w('jede')) + '</span>';
    return z;
  }
  function uebung(det, out, ctx) {
    var el = det.querySelector('.nbrw-task');
    var card = mk('section', 'l-karte l-aufg'); card.id = 'l-' + ID + '-k' + ctx.nr + '-uebung'; card.setAttribute('data-abschnitt', 'uebung');
    card.setAttribute('data-nur', 'rechnen');
    var key = el ? el.getAttribute('data-task') : '';
    var tn = key ? parseInt(key.replace(/\D+/g, ''), 10) || ctx.nr : ctx.nr;
    var kz = mk('div', 'l-kopfz'); card.appendChild(kz);
    var label = mk('span', 'l-label'); kz.appendChild(label);
    var pl = mk('span', 'l-pille-platz'); kz.appendChild(pl);
    var body = mk('div', 'l-aufg-body'); card.appendChild(body);
    var frage = null, src = mk('div');
    [].slice.call(det.children).forEach(function (c) { if (c.tagName !== 'SUMMARY' && c !== el && !c.contains(el)) src.appendChild(c); });
    var tmp = mk('div'); bloecke(src, tmp, { nr: ctx.nr, ohneNr: true, abschnitte: [], merk: null, onP: null, inkWeg: false });
    // erste fette Zeile = Frage
    var first = erstP(tmp);
    if (first && first.querySelector('b') && txt(first) === txt(first.querySelector('b'))) {
      frage = mk('h3', 'l-frage'); var b = first.querySelector('b'); while (b.firstChild) frage.appendChild(b.firstChild); first.remove();
    }
    if (frage) { frage.id = card.id + '-t'; card.setAttribute('aria-labelledby', frage.id); body.appendChild(frage); }
    [].slice.call(tmp.childNodes).forEach(function (n) {
      if (n.nodeType === 1 && n.tagName === 'P' && n.classList.contains('l-lt')) { var pz = persoenlich(n); if (pz) body.appendChild(pz); }
      body.appendChild(n);
    });
    var notes = [].slice.call(body.querySelectorAll('.l-notiz-klein')); notes.forEach(function (n) { n.remove(); });
    ctx.abschnitte.push({ id: card.id, art: 'uebung', name: f('uebN', tn) });
    out.appendChild(card);
    if (!el) { label.innerHTML = ic('stift') + esc(w('uebung') + ' ' + tn); card.setAttribute('data-ohne', '1'); return; }
    el.removeAttribute('style'); el.classList.add('l-aufg-feld');
    var a = dec(el.getAttribute('data-a')) || {};
    var t = { el: el, card: card, kind: 'calc', key: key, nr: ctx.nr, tn: tn, a: a, felder: [], kap: ctx.i, hint: 0, hintAuf: false, sol: false };
    label.innerHTML = ic('stift') + esc(w('uebung') + ' ' + tn + ' · ' + (a.c != null ? w('auswahl') : w('rechnen')));
    t.pl = pl;
    // Felder: Name über dem Feld, Satz darunter
    if (a.c == null) {
      var felder = mk('div', 'l-felder'), labs = [].slice.call(el.querySelectorAll('.nbrw-flab'));
      [].slice.call(el.querySelectorAll('input.nbrw-input')).forEach(function (inp, i) {
        var fd = mk('div', 'l-feld'), id = 'l-f-' + ID + '-' + key + '-' + i, name = (labs[i] ? txt(labs[i]) : inp.getAttribute('aria-label') || '').replace(/\s*=\s*$/, '');
        var lb = mk('label', 'l-fname', name); lb.htmlFor = id; inp.id = id; inp.removeAttribute('style');
        inp.setAttribute('inputmode', 'decimal'); inp.setAttribute('enterkeyhint', 'done'); inp.setAttribute('aria-label', name);
        var fm = mk('span', 'l-fm'); fm.id = id + '-m'; inp.setAttribute('aria-describedby', fm.id);
        fd.appendChild(lb); fd.appendChild(inp); fd.appendChild(fm); felder.appendChild(fd);
        t.felder.push({ inp: inp, fm: fm, name: name, f: inp.getAttribute('data-f') });
        inp.addEventListener('focus', function () { zeitStart(t); });
        inp.addEventListener('input', function () { inp.removeAttribute('aria-invalid'); inp.classList.remove('l-ok'); fm.textContent = ''; fm.className = 'l-fm'; merkeEingabe(t); });
      });
      labs.forEach(function (l) { l.remove(); });
      el.insertBefore(felder, el.firstChild);
      if (notes.length || true) { var dz = mk('p', 'l-feld-hinweis', w('dezimal')); el.insertBefore(dz, felder.nextSibling); }
    } else {
      var grp = mk('div', 'l-wahl'); grp.setAttribute('role', 'radiogroup'); if (frage) grp.setAttribute('aria-labelledby', frage.id);
      [].slice.call(el.querySelectorAll('label.nbrw-opt')).forEach(function (l) { l.removeAttribute('style'); l.classList.add('l-opt'); grp.appendChild(l); var r = l.querySelector('input'); if (r) { r.addEventListener('change', function () { zeitStart(t); merkeEingabe(t); [].forEach.call(grp.children, function (x) { x.classList.toggle('l-an', x.contains(r) && r.checked); }); }); } });
      el.insertBefore(grp, el.firstChild);
    }
    var chk = el.querySelector('.nbrw-check'); chk.className = 'nbrw-check l-knopf l-haupt'; chk.innerHTML = esc(w('pruefen')); chk.removeAttribute('style');
    var akt = mk('div', 'l-aktionen'); akt.appendChild(chk);
    t.hb = btn('l-knopf nbrw-hintbtn', '', function () { hinweisKlick(t); }); akt.appendChild(t.hb);
    akt.appendChild(mk('span', 'l-abstand'));
    t.kb = btn('l-knopf l-leise nbrw-skipbtn', esc(w('ueberspringen')), function () { ueberspringe(t, true); }); akt.appendChild(t.kb);
    t.sb = btn('l-knopf l-leise nbrw-solbtn', esc(w('loesung')), function () { loesungKlick(t); }); akt.appendChild(t.sb);
    t.sz = mk('span', 'l-sol-zu', w('erstHinweise'));     // 10.12.2026 (Sase, Runde 7): an der Stelle des Knopfs, solange Hinweise fehlen
    el.appendChild(akt);
    t.fb = el.querySelector('.nbrw-fb') || mk('span', 'nbrw-fb'); t.fb.className = 'nbrw-fb l-sr';
    t.rueck = mk('div', 'l-rueck'); t.rueck.setAttribute('role', 'status'); t.rueck.setAttribute('aria-live', 'polite'); t.rueck.hidden = true;
    el.appendChild(t.rueck); el.appendChild(t.fb);
    t.hbox = mk('ol', 'l-hinweise'); t.hbox.hidden = true; el.appendChild(t.hbox);
    t.sbox = mk('div', 'l-loesung'); t.sbox.hidden = true; el.appendChild(t.sbox);
    notes.forEach(function (n) { if (!/Dezimal|decimal/i.test(txt(n))) el.appendChild(n); });
    chk.addEventListener('click', function (e) { e.preventDefault(); pruefe(t); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target && e.target.tagName === 'INPUT') { e.preventDefault(); pruefe(t); } });
    card.appendChild(el);
    t.hint = Math.max(0, parseInt(load('hint.' + key, '0'), 10) || 0);
    var alt = jload('eingabe.' + key, null);
    if (alt && W.Array.isArray(alt.v)) {
      if (a.c == null) t.felder.forEach(function (fd, i) { if (alt.v[i] != null) fd.inp.value = alt.v[i]; });
      else { var r = el.querySelectorAll('input[type=radio]')[alt.v[0]]; if (r) { r.checked = true; r.closest('label').classList.add('l-an'); } }
    }
    tasks.push(t);
  }
  function merkeEingabe(t) {
    var v = t.a.c == null ? t.felder.map(function (fd) { return fd.inp.value; }) : [[].indexOf.call(t.el.querySelectorAll('input[type=radio]'), t.el.querySelector('input[type=radio]:checked'))];
    save('eingabe.' + t.key, JSON.stringify({ v: v }));
  }
  function rueck(t, art, titel, satz, extra) {
    t.rueck.hidden = false; t.rueck.className = 'l-rueck l-' + art + (RM ? '' : ' l-sanft');
    t.rueck.innerHTML = ic(art === 'ok' ? 'haken' : art === 'no' ? 'info' : art === 'warn' ? 'ueber' : 'auge') + '<div><b>' + esc(titel) + '</b>' + (satz ? '<p>' + satz + '</p>' : '') + '</div>';
    if (extra) t.rueck.lastChild.appendChild(extra);
    t.fb.textContent = (art === 'ok' ? '\u2713 ' : '') + titel + (satz ? ' ' + plain(satz) : '');
    if (art === 'ok') t.fb.setAttribute('data-ok', '1'); else if (art === 'no') t.fb.setAttribute('data-ok', '0'); else t.fb.removeAttribute('data-ok');
  }
  function gastZeile() {      // Stufe 9e: eine Zeile, ein Link (die Seite oben wechselt zur Anmeldeseite der Webseite)
    // Ohne Rahmen ein normaler Link auf /anmelden; im Rahmen der Webseite springt er nicht (der Rahmen bleibt dicht), sondern meldet
    // {digiKonto:'anmelden'} (Stufe 9i; die Webseite nimmt 'anmelden' und 'registrieren')
    // an die Webseite (nur an ihre Herkunft) — sie entscheidet, wohin es geht.
    var p = mk('p', 'l-gast-hin'), a = mk('a', '', w('gastHin') + ' \u203a'); a.href = '/anmelden'; a.target = '_top'; p.appendChild(a);
    a.addEventListener('click', function (e) { var rahmen = true; try { rahmen = W.top !== W; } catch (x) {} if (!rahmen) return; e.preventDefault(); anApp({ digiKonto: 'anmelden' }); });
    return p;
  }
  // Stufe 9g.1 (20.12.2026): die Zeile bleibt einzeilig — bricht der lange Text um (Leiste bei 1366 px), steht der kurze da
  function zeileEinpassen() {
    [].forEach.call(nav.querySelectorAll('.l-gast-hin a'), function (a) {
      var lang = w('gastHin') + ' \u203a', kurz = w('gastHinK') + ' \u203a';
      if (a.textContent !== lang) a.textContent = lang;
      if (!a.getClientRects().length) return;
      if (a.getClientRects().length > 1) a.textContent = kurz;
    });
    // die feste Zeile deckt nichts zu: Springen und Fokus im Inhalt halten Abstand zu ihr (scroll-padding)
    var fu = nav.querySelector('.l-gast-fuss'); nav.style.scrollPaddingBottom = fu && fu.offsetHeight ? fu.offsetHeight + 8 + 'px' : '';
  }
  W.addEventListener('resize', function () { if (GAST) zeileEinpassen(); }, { passive: true });
  function naechsterKnopf(t) {
    var box = mk('div', 'l-aktionen');
    var ni = t.kap + 1;
    if (ni < N) box.appendChild(btn('l-knopf l-haupt', esc(f('weiterK', ni + 1)) + ic('rechts', 'l-k'), function () { geh('k' + (ni + 1)); }));
    else if (SB.fazit) box.appendChild(btn('l-knopf l-haupt', esc(w('weiterF')) + ic('rechts', 'l-k'), function () { geh('fazit'); }));
    box.appendChild(btn('l-knopf l-leise', esc(w('zumEnde')), function () { geh('k' + (t.kap + 1), 'ende'); }));
    return box;
  }
  function pruefe(t) {
    if (t.el.getAttribute('data-st') === 'locked') return;       // Stufe 9g: Prüfen auch als Gast (Ergebnis nur bis zum Neuladen)
    // nb192: nach drei falschen Versuchen zuerst der nächste Hinweis (gegen Herumprobieren); sind alle Hinweise offen, geht es weiter
    var hn = hints(t).length, hz = t.hint || 0;
    if (hn && hz < hn && (t.fehlv || 0) >= 3 * (hz + 1) && stOf(t) !== 'solved') { rueck(t, 'warn', w('erstHinweisT'), esc(f('erstHinweisS', hz + 1))); return; }
    zeitStart(t);
    var a = t.a || {}, ok, was = stOf(t);
    if (a.c != null) {
      var r = t.el.querySelector('input[type=radio]:checked');
      if (!r) { rueck(t, 'no', w('waehle'), ''); return; }
      ok = +r.value === +a.c;
      if (!ok) t.fehlv = (t.fehlv || 0) + 1;      // nb192
      [].forEach.call(t.el.querySelectorAll('.l-opt'), function (l) { l.classList.remove('l-ok', 'l-no'); });
      r.closest('label').classList.add(ok ? 'l-ok' : 'l-no');
      zaehle(t, ok ? '' : 'falsche Auswahl', ok);
      if (ok) { save('task.' + t.key, 'solved'); }
      else if (was !== 'solved') save('task.' + t.key, 'wrong');
      gate();
      if (ok) rueck(t, 'ok', w('richtig'), esc(w('richtigC')) + (naechsteOffen(t) ? ' ' + esc(f('jetztOffen', t.kap + 2)) : ''), naechsterKnopf(t));
      else rueck(t, 'no', w('nichtGanz'), esc(w('falschC')) + (hints(t).length && !t.hint ? ' ' + esc(w('hinweisHilft')) : ''));
      return;
    }
    var F = a.f || [], leer = false, erster = null, saetze = [];
    ok = F.length > 0;
    F.forEach(function (x, i) {
      var fd = t.felder[i] || t.felder.filter(function (y) { return y.f === x[0]; })[0]; if (!fd) { ok = false; return; }
      var raw = fd.inp.value, v = num(raw);
      fd.inp.classList.remove('l-ok');
      if (!String(raw).trim()) { leer = true; ok = false; fd.fm.textContent = w('leer'); fd.fm.className = 'l-fm'; fd.inp.setAttribute('aria-invalid', 'true'); return; }
      if (v == null) { leer = true; ok = false; fd.fm.textContent = w('keineZahl'); fd.fm.className = 'l-fm l-no'; fd.inp.setAttribute('aria-invalid', 'true'); return; }
      var gut = nah(v, x[1], tolStreng(t, x, i, raw), x[3]);   // nb192: streng
      fd.inp.setAttribute('aria-invalid', String(!gut)); if (gut) fd.inp.classList.add('l-ok');
      fd.fm.textContent = gut ? w('stimmt') : w('stimmtNicht'); fd.fm.className = 'l-fm ' + (gut ? 'l-ok' : 'l-no');
      if (!gut) { ok = false; var fa = fehlerArt(v, x, F, t, i, raw); if (!erster) erster = fa[0]; saetze.push((F.length > 1 ? '<i>' + esc(fd.name) + '</i>: ' : '') + esc(fa[1])); }
    });
    if (leer && !saetze.length) { rueck(t, 'no', w('nichtGanz'), esc(w('zahlBitte'))); return; }
    if (!ok) t.fehlv = (t.fehlv || 0) + 1;      // nb192
    zaehle(t, ok ? '' : (erster || 'leer'), ok);
    if (ok) save('task.' + t.key, 'solved'); else if (was !== 'solved') save('task.' + t.key, 'wrong');
    gate();
    if (ok) rueck(t, 'ok', w('richtig'), esc(w('richtigS')) + (naechsteOffen(t) ? ' ' + esc(f('jetztOffen', t.kap + 2)) : ''), naechsterKnopf(t));
    else rueck(t, 'no', w('nichtGanz'), saetze.join('<br>') + (leer ? ' ' + esc(w('unterJedem')) : '') + (hints(t).length && !t.hint ? ' ' + esc(w('hinweisHilft')) : ''));
    if (ok) ansage(w('richtig'));
    sichtbar(t.rueck);
  }
  function sichtbar(el) {          // die Rückmeldung ins Bild holen, wenn sie unter dem Rand liegt (Handy, Tastatur)
    W.requestAnimationFrame(function () { var r = el.getBoundingClientRect(), vh = (W.visualViewport && W.visualViewport.height) || W.innerHeight; if (r.bottom > vh - 80 && !wrap.hasAttribute('data-l-tippen')) scrollTo(scrollTop() + r.bottom - vh + 96, true); });
  }
  function naechsteOffen(t) { return t.kap + 1 < N && kapOffen(t.kap + 1); }
  function hinweisKlick(t) {
    var H = hints(t); if (!H.length) return;
    if (!t.hintAuf) { t.hintAuf = true; if (!t.hint) t.hint = 1; }
    else if (t.hint < H.length) t.hint++;
    else t.hintAuf = false;
    var m = parseInt(load('hint.' + t.key, '0'), 10) || 0; if (t.hint > m) save('hint.' + t.key, t.hint);
    malAufgabe(t);
    if (t.hintAuf) { var li = t.hbox.lastElementChild; if (li && !RM) li.classList.add('l-sanft'); }
  }
  function ueberspringe(t, zeigen) {
    var s = stOf(t), k = (t.kind === 'code' ? 'code.' : 'task.') + t.key;
    if (!DONE[s]) { save(k, 'skipped'); zaehle(t, undefined, true); }
    gate();
    if (zeigen) {
      if (t.kind === 'code') rueck(t, 'warn', w('ueberspr'), esc(w('codeSkip')));
      else rueck(t, 'warn', w('ueberspr'), esc(w('uebersprungen')), naechsterKnopf(t));
    }
  }
  function loesungText(t) {
    var a = t.a || {};
    if (a.c != null) { var l = t.el.querySelectorAll('label.nbrw-opt')[+a.c]; return l ? txt(l) : ''; }
    // nb192: die gezeigte Lösung muss selbst die strenge Prüfung bestehen — so viele Stellen, wie die Toleranz der Aufgabe verlangt
    // (±0,005 → zwei), sonst wie bisher drei (ab 100 eine); vorher zeigte 123,456 „123,5“, und das zählte bei ±0,005 nicht.
    return (a.f || []).map(function (x, i) { var fd = t.felder[i], tl = tol(t, x, i), nd = tl > 0 ? Math.max(0, Math.ceil(-Math.log(2 * tl) / Math.LN10 - 1e-9)) : 6;
      return (fd ? fd.name : x[0]) + ' = ' + zahlTxt(x[1], Math.min(12, Math.max(nd, Math.abs(x[1]) >= 100 ? 1 : 3))).replace(/([,.]\d*?)0+$/, '$1').replace(/[,.]$/, ''); }).join(de ? ' und ' : ' and ');
  }
  function loesungKlick(t) {
    t.sol = !t.sol;
    if (t.sol) {
      var s = stOf(t), k = (t.kind === 'code' ? 'code.' : 'task.') + t.key;
      if (t.kind === 'code') { if (s !== 'solved' && s !== 'wrong') save(k, 'wrong'); }
      else if (!DONE[s]) save(k, 'skipped');
      gate();
    }
    malAufgabe(t);
    if (t.sol) { try { t.sbox.focus({ preventScroll: true }); } catch (e) {} }
  }
  function malAufgabe(t) {
    var s = t.el.getAttribute('data-st') || 'open', lk0 = s === 'locked';
    t.pl.innerHTML = pille(s, t.kind);
    t.card.setAttribute('data-st', s);
    if (t.kind === 'code') return malCode(t);
    var H = hints(t), n = H.length;
    if (t.hint > n) t.hint = n;
    t.hb.hidden = !n || s === 'solved';
    t.hb.innerHTML = ic('lampe', 'l-k') + esc(!n ? '' : t.hintAuf && t.hint < n ? f('hinweisN', t.hint + 1, n) : t.hintAuf ? w('hinweiseZu') : t.hint ? w('hinweiseAuf') : f('hinweisN', 1, n));
    t.hb.setAttribute('aria-expanded', String(!!(t.hintAuf && n)));
    t.hbox.innerHTML = '';
    if (t.hintAuf) H.slice(0, t.hint).forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-hn', f('hinweis', i + 1))); var p = mk('p'); p.innerHTML = x; li.appendChild(p); t.hbox.appendChild(li); });
    t.hbox.hidden = !(t.hintAuf && n);
    t.kb.hidden = s === 'solved' || s === 'skipped';
    t.sb.innerHTML = esc(t.sol ? w('loesungZu') : w('loesung')); t.sb.setAttribute('aria-expanded', String(t.sol));
    // 10.12.2026 (Sase, Runde 7: „Lösung zeigen erst nach dem letzten Hinweis“): mit Hinweisen ist der Knopf erst da, wenn alle
    // Hinweise offen waren (t.hint, gemerkt wie der Fortschritt) oder die Aufgabe gelöst ist; vorher ist er NICHT in der Seite
    // (nicht nur versteckt), an seiner Stelle steht ein ruhiger Satz. Ohne Hinweise (auch „streng“) wie bisher.
    var frei = !n || t.hint >= n || s === 'solved' || t.sol;
    if (frei && t.sz.parentNode) t.sz.parentNode.replaceChild(t.sb, t.sz);
    else if (!frei && t.sb.parentNode) t.sb.parentNode.replaceChild(t.sz, t.sb);
    t.sbox.innerHTML = '';
    if (t.sol) {
      var LD = loesungDaten(t), lt = loesungText(t);
      t.sbox.appendChild(mkh('div', 'l-rueck l-sol', ic('auge') + '<div><b>' + esc(f('loesungIst', lt)) + '</b>' + (LD && LD.intro ? '<p>' + LD.intro + '</p>' : '') + (s !== 'solved' && !GAST ? '<p>' + esc(w('loesungZaehlt')) + '</p>' : '') + '</div>'));
      t.sbox.setAttribute('tabindex', '-1');
    }
    t.sbox.hidden = !t.sol;
    [t.hb, t.kb, t.sb].forEach(function (b) { b.disabled = lk0; });
    t.el.querySelector('.nbrw-check').disabled = lk0;
    [].forEach.call(t.el.querySelectorAll('input'), function (x) { x.disabled = lk0; });
    if (s === 'solved' && t.rueck.hidden) { rueck(t, 'ok', w('geloest') + '.', esc(w('richtigS')), naechsterKnopf(t)); t.felder.forEach(function (fd) { if (fd.inp.value) fd.inp.classList.add('l-ok'); }); }
  }

  // ---------------------------------------------------------------- Programmieraufgaben
  var KW = /^(False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)$/;
  function hl(src) {
    var re = /(#[^\n]*)|('{3}[\s\S]*?(?:'{3}|$)|"{3}[\s\S]*?(?:"{3}|$)|'(?:\\.|[^'\\\n])*'?|"(?:\\.|[^"\\\n])*"?)|(\b\d+(?:\.\d*)?(?:[eE][-+]?\d+)?j?\b)|([A-Za-z_]\w*)(\s*\()?/g;
    var out = '', i = 0, m, prevDef = false;
    while ((m = re.exec(src))) {
      out += esc(src.slice(i, m.index)); i = re.lastIndex;
      var wd = m[4] || m[0], c = m[1] ? 'c' : m[2] ? 's' : m[3] ? 'n' : KW.test(wd) ? 'k' : (prevDef || m[5]) ? 'f' : '';
      prevDef = m[4] ? (wd === 'def' || wd === 'class') : false;
      out += c ? '<span class="l-hl-' + c + '">' + esc(wd) + '</span>' : esc(wd);
      if (m[5]) out += esc(m[5]);
    }
    return out + esc(src.slice(i)) + '\n';
  }
  function zeilenBox(src, edit) {
    var z = mk('div', 'l-zeilen'), nrs = mk('div', 'l-nrs'), pre = mk('pre', 'l-hl nbrw-hl');
    z.setAttribute('data-ab-ok', 'code-scroll');   // Runde 6: der Code-Editor rollt waagerecht (lange Zeilen bleiben ungebrochen) — bewusst, abgeschnitten.js Regel c zählt den Rollbereich sonst als „rand“
    nrs.setAttribute('aria-hidden', 'true'); pre.setAttribute('aria-hidden', String(!!edit));
    z.appendChild(nrs); var box = mk('div', 'l-code-feld'); box.appendChild(pre); z.appendChild(box);
    function malNr(s) { var n = s.replace(/\n$/, '').split('\n').length; var a = []; for (var i = 1; i <= n; i++) a.push(i); nrs.textContent = a.join('\n'); }
    if (!edit) { pre.innerHTML = hl(src); malNr(src); pre.setAttribute('tabindex', '0'); return z; }
    z.__malNr = malNr; z.__pre = pre; z.__box = box;
    return z;
  }
  function pruefeLine(t) { var c = t.code0 || '', m = /^\s*pruefe\(.*$/m.exec(c); return m ? m[0].trim() : 'pruefe("' + t.key + '")'; }
  function codeKarte(det, out, ctx) {
    var el = det.querySelector('.nbrw-copy');
    var key = el ? el.getAttribute('data-task') : '', tn = key ? parseInt(key.replace(/\D+/g, ''), 10) || ctx.nr : ctx.nr;
    var card = mk('section', 'l-karte l-aufg l-code'); card.id = 'l-' + ID + '-k' + ctx.nr + '-code'; card.setAttribute('data-abschnitt', 'code');
    card.setAttribute('data-nur', 'code');
    var kz = mk('div', 'l-kopfz'); card.appendChild(kz);
    kz.appendChild(mkh('span', 'l-label', ic('code') + esc(w('prog') + ' ' + tn + ' · ' + w('python'))));
    var pl = mk('span', 'l-pille-platz'); kz.appendChild(pl);
    var cname = el ? el.getAttribute('data-cname') : '';
    var h = mk('h3', 'l-frage'); h.id = card.id + '-t'; card.setAttribute('aria-labelledby', h.id);
    if (cname) h.innerHTML = esc(w('schreibe')).replace('%s', '<code>' + esc(cname) + '</code>'); else h.textContent = w('prog') + ' ' + tn;
    card.appendChild(h);
    var src = mk('div'); [].slice.call(det.children).forEach(function (c) { if (c.tagName !== 'SUMMARY' && c !== el && !c.contains(el)) src.appendChild(c); });
    var tmp = mk('div'); bloecke(src, tmp, { nr: ctx.nr, ohneNr: true, abschnitte: [], merk: null, onP: null, inkWeg: true });
    while (tmp.firstChild) card.appendChild(tmp.firstChild);
    ctx.abschnitte.push({ id: card.id, art: 'code', name: f('codeN', tn) });
    out.appendChild(card);
    if (!el || !key) return;
    el.removeAttribute('style'); el.classList.add('l-code-box');
    var cd = [].filter.call(el.children, function (x) { return x.tagName === 'CODE'; }).pop();
    var t = { el: el, card: card, kind: 'code', key: key, nr: ctx.nr, tn: tn, kap: ctx.i, guard: el.getAttribute('data-guard') || '', code0: cd ? cd.textContent : '', cname: cname, sol: false };
    t.pl = pl;
    [].forEach.call(el.querySelectorAll('.nbrw-copytxt,.nbrw-copybtn'), function (x) { x.hidden = true; });
    if (cd) cd.hidden = true;
    var stub = (t.code0 || '').replace(/^\s*pruefe\(.*$\n?/m, '').replace(/\s+$/, '') + '\n';
    t.stub = stub;
    var ed = mk('div', 'l-editor');
    var ek = mk('div', 'l-ek'); ek.appendChild(mkh('span', '', ic('code', 'l-k') + esc(w('deinCode'))));
    ek.appendChild(btn('l-knopf l-leise l-klein', ic('zurueck', 'l-k') + esc(w('neu')), function () { t.ta.value = stub; t.draw(); del('src.' + key); t.ta.focus(); }));
    ed.appendChild(ek);
    var zb = zeilenBox(stub, true), pre = zb.__pre, ta = mk('textarea', 'nbrw-ta l-ta');
    ta.spellcheck = false; ta.setAttribute('autocomplete', 'off'); ta.setAttribute('autocapitalize', 'off'); ta.setAttribute('autocorrect', 'off');
    ta.setAttribute('aria-label', w('deinCode') + ', ' + w('prog') + ' ' + tn); ta.setAttribute('wrap', 'off');
    ta.value = load('src.' + key, stub);
    zb.__box.appendChild(ta); ed.appendChild(zb);
    function draw() { pre.innerHTML = hl(ta.value); zb.__malNr(ta.value); fit(); }
    // R5 (23.11.2026, Wunsch R6): die Höhe kam aus scrollHeight — auf einer noch verborgenen Seite 0, das Eingabefeld blieb
    // 24–28 px hoch über einem Code von 200 px (tippen nur in der ersten Zeile). Jetzt füllt es den Kasten (CSS inset:0);
    // gemessen wird nur, wenn die Seite sichtbar ist.
    function fit() { ta.style.height = ''; if (!ta.offsetParent) return; var hgt = Math.max(pre.scrollHeight, ta.scrollHeight); pre.style.minHeight = hgt + 'px'; }
    ta.addEventListener('input', function () { draw(); save('src.' + key, ta.value); zeitStart(t); });
    ta.addEventListener('scroll', function () { pre.scrollLeft = ta.scrollLeft; });
    ta.addEventListener('keydown', function (e) {
      if (e.key === 'Tab' && !e.shiftKey && !e.ctrlKey && !e.altKey && !e.metaKey) {
        e.preventDefault(); var a = ta.selectionStart, b = ta.selectionEnd;
        ta.value = ta.value.slice(0, a) + '    ' + ta.value.slice(b); ta.selectionStart = ta.selectionEnd = a + 4; draw(); save('src.' + key, ta.value);
      } else if (e.key === 'Enter' && (e.shiftKey || e.ctrlKey || e.metaKey)) { e.preventDefault(); run(t); }
      else if (e.key === 'Escape') { ta.blur(); }
    });
    el.appendChild(ed);
    var akt = mk('div', 'l-aktionen');
    t.rb = btn('nbrw-run l-knopf l-haupt', ic('start', 'l-k') + esc(w('ausfuehren')), function () { run(t); });
    akt.appendChild(t.rb); t.rs = mk('span', 'nbrw-runst l-runst'); t.rs.setAttribute('role', 'status'); akt.appendChild(t.rs);
    akt.appendChild(mk('span', 'l-abstand'));
    t.kb = btn('l-knopf l-leise nbrw-skipbtn', esc(w('ueberspringen')), function () { ueberspringe(t, true); }); akt.appendChild(t.kb);
    t.sb = btn('l-knopf l-leise nbrw-solbtn', esc(w('loesung')), function () { loesungKlick(t); }); akt.appendChild(t.sb);
    t.cb = btn('l-knopf l-leise', ic('kopie', 'l-k') + esc(w('kopieren')), function () { kopiere(t); }); t.cb.hidden = true; akt.appendChild(t.cb);
    el.appendChild(akt);
    t.aus = mk('div', 'l-ausgabe'); t.aus.hidden = true; el.appendChild(t.aus);
    t.out = mk('pre', 'nbrw-out'); t.out.hidden = true;
    t.fb = el.querySelector('.nbrw-fb') || mk('span', 'nbrw-fb'); t.fb.className = 'nbrw-fb l-sr';
    t.rueck = mk('div', 'l-rueck'); t.rueck.setAttribute('role', 'status'); t.rueck.hidden = true; el.appendChild(t.rueck); el.appendChild(t.fb);
    t.sbox = mk('div', 'l-loesung'); t.sbox.hidden = true; el.appendChild(t.sbox);
    t.sperr = mk('div', 'l-sperr-zeile'); t.sperr.hidden = true; el.insertBefore(t.sperr, ed);
    el.appendChild(mk('p', 'l-notiz-klein', w('pyNote')));
    card.appendChild(el);
    t.ta = ta; t.draw = draw;
    draw();
    tasks.push(t);
  }
  function malCode(t) {
    var s = t.el.getAttribute('data-st') || 'open', lk0 = s === 'locked';
    var rl = ic('start', 'l-k') + esc(w('ausfuehren')); if (t.rb.__l !== rl) { t.rb.innerHTML = rl; t.rb.__l = rl; }   // Stufe 9e
    t.rb.disabled = lk0 || !!t.busy; t.ta.disabled = lk0; t.kb.disabled = lk0; t.sb.disabled = lk0;
    t.kb.hidden = s === 'solved' || s === 'skipped';
    t.sperr.hidden = !lk0;
    if (lk0) {
      var g = parseInt(String(t.guard).replace(/\D+/g, ''), 10);
      t.sperr.innerHTML = ''; t.sperr.appendChild(mkh('p', '', ic('schloss', 'l-k') + esc(f('codeZu', g))));
      var gt = taskBy('code', t.guard);
      if (gt) t.sperr.appendChild(btn('l-knopf', esc(f('zuCode', g)), function () { geh('k' + (gt.kap + 1), 'code'); }));
    }
    t.sb.innerHTML = esc(t.sol ? w('loesungZu') : w('loesung')); t.sb.setAttribute('aria-expanded', String(t.sol));
    var LD = loesungDaten(t); t.sb.hidden = !LD || !LD.code;
    t.sbox.innerHTML = '';
    if (t.sol && LD && LD.code) {
      var box = mk('div', 'l-editor l-sanft-box'); box.appendChild(mkh('div', 'l-ek', '<span>' + ic('auge', 'l-k') + esc(w('loesung').replace(/ zeigen| solution/i, '') ) + '</span>'));
      box.appendChild(zeilenBox(LD.code.replace(/\s+$/, ''), false)); t.sbox.appendChild(box);
      if (!GAST) t.sbox.appendChild(mk('p', 'l-notiz-klein', w('loesungCode')));
    }
    t.sbox.hidden = !t.sol;
  }
  function trim(msg) {
    var ls = String(msg || '').split('\n'), o = [], skip = false;
    ls.forEach(function (l) { if (/^\s*File "\/lib\/python/.test(l)) { skip = true; return; } if (skip && /^\s{4}/.test(l)) return; skip = false; o.push(l); });
    return o.join('\n').trim();
  }
  function said(t, s) { t.rs.textContent = s; }
  function ausgabe(t, txt0, err, pr) {
    t.aus.hidden = false; t.aus.innerHTML = '';
    if (!pr) { t.aus.appendChild(mkh('div', 'l-ek', '<span>' + esc(w('ausgabe')) + '</span>')); t.out.textContent = txt0 || ''; t.out.hidden = !txt0; t.out.className = 'nbrw-out l-out' + (err ? ' l-err' : ''); t.aus.appendChild(t.out); return; }   // Stufe 9e: Gast
    var n = pr.filter(function (p) { return p[0] === true; }).length;
    var ek = mkh('div', 'l-ek', '<span>' + esc(w('ausgabe')) + '</span><span>' + esc(f('vonPr', n, pr.length)) + '</span>');
    t.aus.appendChild(ek);
    t.out.textContent = txt0 || ''; t.out.hidden = !txt0; t.out.className = 'nbrw-out l-out' + (err ? ' l-err' : ''); t.aus.appendChild(t.out);
    var ul = mk('ul', 'l-tests');
    pr.forEach(function (p) {
      var li = mk('li', p[0] === true ? 'l-ok' : p[0] === false ? 'l-no' : 'l-nicht');
      li.innerHTML = ic(p[0] === true ? 'haken' : p[0] === false ? 'zu' : 'info') + '<span>' + esc(p[1]) + (p[2] ? '<small>' + esc(p[2]) + '</small>' : '') + '</span>';
      ul.appendChild(li);
    });
    t.aus.appendChild(ul);
  }
  function run(t) {
    if (t.busy || t.el.getAttribute('data-st') === 'locked') return;
    t.busy = true; t.rb.disabled = true; zeitStart(t);
    if (!pyOk) said(t, w('pyLaedt'));
    var src = t.ta.value, chk = decTxt(t.el.getAttribute('data-check')), pk = (t.el.getAttribute('data-pkgs') || '').split(/[\s,]+/).filter(Boolean);
    function end() { t.busy = false; t.rb.disabled = t.el.getAttribute('data-st') === 'locked'; }
    py().then(function (P) {
      var fehlt = [], cb = { errorCallback: function (m) { fehlt.push(String(m)); }, messageCallback: function () {} };
      var need = pk.length ? P.loadPackage(pk, cb) : W.Promise.resolve();
      if (pk.length) said(t, f('pyPakete', pk.join(', ')));
      return need.then(function () { return P.loadPackagesFromImports(src + '\n' + chk, cb); }).then(function () {
        if (fehlt.length) throw new Error('pakete');          // ein Paket kam nicht an (kein Netz, Server ohne Pakete): ehrlich sagen, nicht abstürzen
        said(t, w('pyLaeuft'));
        var buf = [];
        P.setStdout({ batched: function (s) { buf.push(s); } }); P.setStderr({ batched: function (s) { buf.push(s); } });
        var ns = P.globals.get('dict')();
        var fnName = t.cname || '';
        return P.runPythonAsync(src, { globals: ns }).then(function () {
          var hat = null;
          if (fnName && /^[A-Za-z_]\w*$/.test(fnName)) { try { var o = ns.get(fnName); hat = !!o && (typeof o === 'function' || (o.type && /function|builtin/.test(String(o.type)))); if (o && o.destroy) o.destroy(); } catch (x) { hat = false; } }
          if (!chk) {
            var pr0 = [[true, w('prLaeuft')]]; if (hat != null) pr0.push([hat, f(hat ? 'prFn' : 'prFnNicht', fnName)]);
            ausgabe(t, buf.join('\n'), false, pr0); said(t, w('pyFertig')); return;
          }
          return P.runPythonAsync(chk + '\n_nbrw_r = _nbrw_check(globals())', { globals: ns }).then(function () {
            var r = ns.get('_nbrw_r'), ok = false, tip = '';
            try { var a = r && r.toJs ? r.toJs() : r; ok = !!(a && a[0]); tip = a && a[1] != null ? String(a[1]) : ''; } catch (x) {}
            if (r && r.destroy) r.destroy();
            tip = plain(tip);
            var pr = [[true, w('prLaeuft')]];
            if (hat != null) pr.push([hat, f(hat ? 'prFn' : 'prFnNicht', fnName)]);
            pr.push(hat === false ? [null, w('prErgNicht'), w('prNicht')] : [ok, w(ok ? 'prErg' : 'prErgNicht'), tip]);
            ausgabe(t, buf.join('\n'), false, pr);
            zaehle(t, ok ? '' : (tip || 'Prüfung').slice(0, 80), ok);
            if (ok) save('code.' + t.key, 'solved'); else if (stOf(t) !== 'solved') save('code.' + t.key, 'wrong');
            if (ok) { tip = tip.replace(/^\s*(Correct|Richtig|Stimmt)\s*[.:!]?\s*/i, ''); tip = !tip ? w('codeOk') : /^[a-zäöü]{2,}\s/.test(tip) ? tip.charAt(0).toUpperCase() + tip.slice(1) : tip; }      // die Überschrift sagt schon „Richtig.“: nicht doppelt
            if (ok) rueck(t, 'ok', w('ok'), esc(tip)); else rueck(t, 'no', w('nochNicht'), esc(tip));
            said(t, w('pyFertig')); gate();
          });
        }, function (e) {
          var m = trim(e && e.message), typ = (/(\w+(?:Error|Exception))/.exec(m) || [])[1] || 'Fehler';
          ausgabe(t, (buf.length ? buf.join('\n') + '\n' : '') + m, true, [[false, w('prLaeuftNicht'), typ]].concat(t.cname ? [[null, f('prFn', t.cname), w('prNicht')]] : []).concat(chk ? [[null, w('prErg'), w('prNicht')]] : []));
          zaehle(t, typ, false);
          said(t, '');
        });
      });
    }).then(end, function () { offline(t); end(); });
  }
  function offline(t) { var pl = pruefeLine(t); if (!/,/.test(pl)) pl = pl.replace(/\)\s*$/, ', …)'); said(t, f('pyOff', pl)); t.cb.hidden = false; }
  function kopiere(t) {
    var v = t.ta.value.replace(/\s+$/, ''), tx = /^\s*pruefe\(/m.test(v) ? v + '\n' : v + '\n\n' + pruefeLine(t) + '\n';
    function done(ok) { said(t, ok ? w('kopiert') : w('nichtKopiert')); }
    try { if (W.navigator.clipboard && W.isSecureContext) { W.navigator.clipboard.writeText(tx).then(function () { done(true); }, function () { done(false); }); return; } } catch (e) {}
    try { t.ta.focus(); t.ta.select(); done(D.execCommand('copy')); } catch (e) { done(false); }
  }
  W.addEventListener('storage', function (e) {       // pruefe() in einer anderen Zelle (Ausgabe) dieses Notebooks
    if (!e.key || e.key.indexOf(K + '.code.') !== 0) return;
    gate();
    tasks.forEach(function (t) { if (t.kind === 'code' && e.key === K + '.code.' + t.key) rueck(t, e.newValue === 'solved' ? 'ok' : 'no', e.newValue === 'solved' ? w('ok') : w('nochNicht'), ''); });
  });

  // ---------------------------------------------------------------- Kapitel bauen
  var KS = [];          // je Kapitel: {i, nr, seite, titel, tor, gateKind, gateKey, merk[], abschnitte[], ende, sperre, text}
  function minuten(i, abschnitte) {
    var L0 = lk(i); if (L0.minuten) return L0.minuten;
    var m = 3; abschnitte.forEach(function (a) { m += a.art === 'uebung' ? 5 : a.art === 'abbildung' ? 2 : 0; }); return m;
  }
  KAP.forEach(function (det, i) {
    var nr = i + 1, s = seite('k' + nr, 'kapitel', kopfText(det)), ctx = { i: i, nr: nr, abschnitte: [], merk: [], onP: randNotiz };
    eqn = 0;
    var kc = { i: i, nr: nr, seite: s, titel: s.titel, det: det, merk: ctx.merk, abschnitte: ctx.abschnitte };
    var g = det.querySelector('[data-nbrw-gate]');
    if (g) { var gs = (g.getAttribute('data-nbrw-gate') || '').split(':'); kc.gateKind = gs.length > 1 && gs[0] === 'code' ? 'code' : 'calc'; kc.gateKey = gs.length > 1 ? gs[1] : gs[0]; }
    var anker = det.querySelector(':scope > .nbread-b > span[id]') ;
    var hd = mk('header', 'l-kap-kopf'); hd.id = 'l-' + ID + '-k' + nr + '-text'; hd.setAttribute('data-abschnitt', 'text');
    hd.appendChild(mk('p', 'l-kicker', f('kapVon', nr, N)));
    var h1 = mk('h1', 'l-kap-titel', s.titel); h1.setAttribute('tabindex', '-1'); hd.appendChild(h1);
    s.el.appendChild(hd);   // Runde 9: keine Meta-Zeile (Minuten, Abbildungen, Übungen) unter dem Kapiteltitel
    var text = mk('div', 'l-text'); s.el.appendChild(text);
    var holder = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') holder.appendChild(c); });
    bloecke(holder, text, ctx);
    kc.tor = ctx.tor || null; kc.text = text;
    if (kc.tor) { kc.tor.setAttribute('data-st', 'open'); }
    // Kapitelanfang: Abschnitt „Text“ zuerst
    ctx.abschnitte.unshift({ id: hd.id, art: 'text', name: w('text') });
    kc.ende = mk('section', 'l-ende'); kc.ende.id = 'l-' + ID + '-k' + nr + '-ende'; kc.ende.setAttribute('data-abschnitt', 'ende');
    ctx.abschnitte.push({ id: kc.ende.id, art: 'ende', name: w('ende') });
    s.el.appendChild(kc.ende);
    kc.sperre = mk('div', 'l-zu-seite'); kc.sperre.hidden = true; s.el.insertBefore(kc.sperre, text);
    kc.min = minuten(i, ctx.abschnitte);
    s.abschnitte = ctx.abschnitte; s.kap = kc;
    // Notiz (nur lokal)
    KS.push(kc);
  });
  // erster Absatz: größer (Lead)
  KS.forEach(function (kc) { var p = erstP(kc.text); if (p) p.classList.add('l-erst'); });

  // ---------------------------------------------------------------- Randnotizen (Quellen, Glossar)
  var QUELLEN = {};
  function quelleText(id) { var q = QUELLEN[id]; if (q) return q; var el = D.getElementById('nbr-' + id) || D.getElementById(id) || root.querySelector('[id="nbr-' + id + '"]'); return el ? el : null; }
  function randNotiz(p) {
    var cites = [].slice.call(p.querySelectorAll('a.nbr-cite-link'));
    if (!cites.length) return;
    var as = mk('aside', 'l-rand'); as.setAttribute('data-quellen', '1');
    cites.forEach(function (a) {
      var tg = a.getAttribute('data-target') || (a.getAttribute('href') || '').replace(/^#nbr-/, '');
      a.classList.add('l-zitat'); a.setAttribute('data-ref', tg); a.setAttribute('role', 'button');
      a.setAttribute('aria-label', f('quelle', a.textContent.trim()));
      a.setAttribute('href', '#');
      var n = mk('div', 'l-notiz'); n.setAttribute('data-ref', tg); n.appendChild(mk('span', 'l-typ', f('quelle', a.textContent.trim())));
      n.appendChild(mk('span', 'l-qt')); as.appendChild(n);
    });
    p.parentNode.insertBefore(as, p.nextSibling);
    p.classList.add('l-mit-rand');
  }
  function quellenFuellen() {
    [].forEach.call(wrap.querySelectorAll('.l-rand .l-notiz[data-ref]'), function (n) {
      var tg = n.getAttribute('data-ref'), el = wrap.querySelector('[id="nbr-' + tg + '"]') || wrap.querySelector('[id="' + tg + '"]');
      var qt = n.querySelector('.l-qt'); if (!qt || !el) return;
      var c = el.cloneNode(true); c.removeAttribute('id'); var b = c.querySelector('b'); if (b && /^\[\d+\]$/.test(b.textContent.trim())) b.remove();
      qt.innerHTML = c.innerHTML.trim();
    });
  }
  var GLOSSAR = [];
  function glossarMarken() {
    if (!GLOSSAR.length) return;
    var keys = GLOSSAR.map(function (g, gi2) {
      var t = g.term.replace(/\s+[^\s]*[()=|̄][^\s]*$/, '').replace(/\s+[a-zA-Zφ]$/, '').trim();
      return { re: new RegExp('(^|[^\\wÄÖÜäöüß])(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '[a-zäöüß]{0,3})(?=$|[^\\wÄÖÜäöüß])', 'i'), gi: gi2, len: t.length };
    }).filter(function (k) { return k.len >= 4; }).sort(function (a, b) { return b.len - a.len; });
    KS.forEach(function (kc) {
      var used = {};
      [].forEach.call(kc.text.querySelectorAll('p.l-lt'), function (p) {
        if (p.closest('.l-karte')) return;
        var tw = D.createTreeWalker(p, 4, null), nodes = [], n;
        while ((n = tw.nextNode())) { if (n.parentNode.closest('svg,a,.l-glos,[data-nbrw-l="' + (de ? 'en' : 'de') + '"]')) continue; nodes.push(n); }
        keys.forEach(function (k) {
          if (used[k.gi]) return;
          for (var i = 0; i < nodes.length; i++) {
            var tn = nodes[i], m = k.re.exec(tn.nodeValue);
            if (!m) continue;
            var st = m.index + m[1].length, en = st + m[2].length;
            var after = tn.splitText(st); after.splitText(en - st);
            var sp = mk('button', 'l-glos'); sp.type = 'button'; sp.textContent = after.nodeValue; sp.setAttribute('data-g', String(k.gi));
            sp.setAttribute('aria-label', after.nodeValue + ', ' + w('glossarT'));
            after.parentNode.replaceChild(sp, after);
            nodes.splice(i, 1, tn, sp.nextSibling);
            used[k.gi] = 1; break;
          }
        });
      });
    });
  }
  // R7 (23.11.2026): Glossar-Wörter in direkt aufeinanderfolgenden Zeilen. Ihre Tippflächen (je 6 px Polster oben und unten,
  // R5) überlappten am Handy um ≈ 12 px; ein Tipp dort traf das falsche Wort. Wo sich zwei Flächen überlappen, teilt jetzt die
  // Mitte zwischen den beiden Wörtern: das obere endet dort, das untere beginnt dort. Sonst bleibt alles bei 6 px.
  // Polster und Rand an einem Inline-Element verschieben keine Zeile: der Fließtext springt nicht.
  var GP = 6;
  function glosAbstand() {
    if (!AKT) return;
    var bs = [].filter.call(AKT.el.querySelectorAll('.l-glos'), function (b) { return b.offsetParent !== null; });
    bs.forEach(function (b) { b.style.paddingTop = b.style.paddingBottom = b.style.marginTop = b.style.marginBottom = ''; });
    var R = bs.map(function (b) { return { b: b, rs: [].slice.call(b.getClientRects()), pt: GP, pb: GP }; });
    for (var i = 0; i < R.length; i++) for (var j = 0; j < R.length; j++) {
      if (i === j) continue;
      R[i].rs.forEach(function (a) { R[j].rs.forEach(function (c) {
        var aU = a.bottom - GP, cO = c.top + GP;                       // Unterkante Wort oben, Oberkante Wort unten (ohne Polster)
        if (!(cO > a.top + GP + 2) || c.top >= a.bottom || a.left >= c.right || c.left >= a.right) return;
        var mitte = (aU + cO) / 2;
        R[i].pb = Math.min(R[i].pb, Math.max(0, mitte - aU)); R[j].pt = Math.min(R[j].pt, Math.max(0, cO - mitte));
      }); });
    }
    R.forEach(function (x) {
      if (x.pt < GP) { x.b.style.paddingTop = x.pt.toFixed(1) + 'px'; x.b.style.marginTop = (-x.pt).toFixed(1) + 'px'; }
      if (x.pb < GP) { x.b.style.paddingBottom = x.pb.toFixed(1) + 'px'; x.b.style.marginBottom = (-x.pb).toFixed(1) + 'px'; }
    });
  }
  function glossarZeigen(b) {
    var p = b.closest('p,dd,li') || b.parentNode, g = GLOSSAR[+b.getAttribute('data-g')]; if (!g) return;
    var as = p.nextElementSibling && p.nextElementSibling.classList.contains('l-rand') ? p.nextElementSibling : null;
    if (!as) { as = mk('aside', 'l-rand'); p.parentNode.insertBefore(as, p.nextSibling); p.classList.add('l-mit-rand'); }
    var da = as.querySelector('.l-notiz[data-g="' + b.getAttribute('data-g') + '"]');
    if (da && as.hasAttribute('data-auf') && schmal()) { as.removeAttribute('data-auf'); b.setAttribute('aria-expanded', 'false'); return; }
    if (!da) {
      da = mk('div', 'l-notiz l-notiz-g'); da.setAttribute('data-g', b.getAttribute('data-g'));
      da.appendChild(mk('span', 'l-typ', w('glossar'))); da.appendChild(mkh('b', '', g.termHtml)); da.appendChild(mkh('span', 'l-qt', g.defHtml));
      as.appendChild(da);
    }
    [].forEach.call(wrap.querySelectorAll('.l-notiz.l-blink'), function (x) { x.classList.remove('l-blink'); });
    as.setAttribute('data-auf', '1'); b.setAttribute('aria-expanded', 'true'); if (!RM) { void da.offsetWidth; da.classList.add('l-blink'); }
  }
  function zitatZeigen(a) {
    var p = a.closest('p,li,dd') || a.parentNode, as = p.nextElementSibling && p.nextElementSibling.classList.contains('l-rand') ? p.nextElementSibling : null;
    if (!as) return;
    if (schmal()) { if (as.hasAttribute('data-auf')) { as.removeAttribute('data-auf'); a.setAttribute('aria-expanded', 'false'); } else { as.setAttribute('data-auf', '1'); a.setAttribute('aria-expanded', 'true'); } return; }
    var n = as.querySelector('.l-notiz[data-ref="' + a.getAttribute('data-ref') + '"]');
    if (n && !RM) { n.classList.remove('l-blink'); void n.offsetWidth; n.classList.add('l-blink'); }
  }

  // ---------------------------------------------------------------- Anhang: Fazit + Glossar, Quellen; Einführung
  function anhangSeite(det, id, titel, satz) {
    var s = seite(id, id, titel);
    var hd = mk('header', 'l-kap-kopf'); hd.id = 'l-' + ID + '-' + id + '-text'; hd.setAttribute('data-abschnitt', 'text');
    hd.appendChild(mk('p', 'l-kicker', id === 'einf' ? w('einfK') : w('amEnde')));
    var h1 = mk('h1', 'l-kap-titel', titel); h1.setAttribute('tabindex', '-1'); hd.appendChild(h1);
    s.el.appendChild(hd);   // Runde 9: kein Erklärsatz unter dem Titel
    var text = mk('div', 'l-text'); s.el.appendChild(text);
    s.abschnitte = [{ id: hd.id, art: 'text', name: w('text') }];
    return { s: s, text: text };
  }
  var fazitDet = null, quellDet = [];
  ANH.forEach(function (det) { var tt = kopfText(det); if (!fazitDet && /fazit|summary|conclusion|zusammenfassung/i.test(tt)) fazitDet = det; else quellDet.push(det); });
  if (fazitDet) {
    var fz = anhangSeite(fazitDet, 'fazit', w('fazit'), w('fazitS'));
    var hold = mk('div'); [].slice.call(fazitDet.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold.appendChild(c); });
    bloecke(hold, fz.text, { nr: 0, ohneNr: true, abschnitte: [], onP: randNotiz, breit: true });
    // Glossar erkennen: eine Zeile „Glossar“, dann eine Begriffsliste
    [].forEach.call(fz.text.querySelectorAll('.l-begriffe'), function (bx) {
      var pv = bx.previousElementSibling, lab = pv && /^(Glossar|Glossary)$/i.test(txt(pv)) ? pv : null;
      var first = !bx.previousElementSibling || (pv && pv.tagName === 'P' && /:\s*$/.test(txt(pv)));
      if (lab) {
        var h2 = mk('h2', 'l-zw2', txt(lab)); h2.id = 'l-' + ID + '-glossar'; lab.parentNode.replaceChild(h2, lab); bx.classList.add('l-glossar');
        [].forEach.call(bx.querySelectorAll('dt'), function (dt) { var dd = dt.nextElementSibling; GLOSSAR.push({ term: txt(dt), termHtml: dt.innerHTML, defHtml: dd ? dd.innerHTML : '' }); });
        fz.s.abschnitte.push({ id: h2.id, art: 'glossar', name: w('glossar') });
      } else if (pv && /:\s*$/.test(txt(pv))) { var h3 = mk('h2', 'l-zw2', txt(pv).replace(/:\s*$/, '')); pv.parentNode.replaceChild(h3, pv); }
    });
  }
  var einfPlatz = null;
  if (EINF.length) {
    var ef = anhangSeite(null, 'einf', w('einf'), w('einfS'));
    var so = mk('section', 'l-so'); so.appendChild(mk('h2', 'l-zw2', w('soLiest')));
    var ol = mk('ol', 'l-wichtig'); w('soLiestL').forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-n', String(i + 1))); li.appendChild(mk('span', i === 1 ? 'l-so2' : '', i === 1 && GAST ? w('soLiestG') : x)); ol.appendChild(li); });
    so.appendChild(ol);
    EINF.forEach(function (det, k) {
      var tt = kopfText(det);
      if (/benutz|how to use/i.test(tt)) { return; }     // die alte Bedienungsanleitung (Zeitleiste, Modus) ersetzt „So liest du“
      var sec = mk('section', 'l-teil'); var h2 = mk('h2', 'l-zw2', tt); h2.id = 'l-' + ID + '-einf-' + k; sec.appendChild(h2);
      var hold2 = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold2.appendChild(c); });
      bloecke(hold2, sec, { nr: 0, ohneNr: true, abschnitte: [], onP: randNotiz });
      ef.text.appendChild(sec); ef.s.abschnitte.push({ id: h2.id, art: 'text', name: tt });
    });
    ef.text.appendChild(so);
    einfPlatz = mk('div', 'l-aktionen l-einf-los'); ef.text.appendChild(einfPlatz);
    // Einführung vor die Kapitel
    main.insertBefore(ef.s.el, main.firstChild); SEITEN.splice(SEITEN.indexOf(ef.s), 1); SEITEN.unshift(ef.s);
  }
  if (quellDet.length) {
    var qs = anhangSeite(null, 'quellen', w('quellen'), w('quellenS'));
    quellDet.forEach(function (det, k) {
      var sec = mk('section', 'l-teil'); var tt = kopfText(det);
      if (quellDet.length > 1) { var h2 = mk('h2', 'l-zw2', tt); sec.appendChild(h2); }
      var hold3 = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold3.appendChild(c); });
      bloecke(hold3, sec, { nr: 0, ohneNr: true, abschnitte: [], onP: null });
      qs.text.appendChild(sec);
    });
    // Fakten (Titel/Autor:innen/Lizenz …): zwei Spalten als Liste
    [].forEach.call(qs.text.querySelectorAll('p.l-lt'), function () {});
  }
  // die Lesefassung ist umgezogen: übrig bleibt die Hülle (Titelkarte, Inhaltsliste) — sie bleibt versteckt in .nbreading
  quellenFuellen();
  glossarMarken();

  // ---------------------------------------------------------------- Gating (wie Lab) und Fortschritt
  function route() { return ST.rechnen ? 'calc' : ST.code ? 'code' : ''; }
  function torKey(kc) {           // die Aufgabe, auf die Kapitel kc wartet (Route der Einstellung)
    if (!kc.gateKey) return null;
    var r = route(); if (!r) return null;
    var kind = kc.gateKind === 'code' ? 'code' : r;
    var t = taskBy(kind, kc.gateKey);
    if (!t && kind === 'code' && taskBy('calc', kc.gateKey) && ST.rechnen) t = taskBy('calc', kc.gateKey);
    return t ? t : null;
  }
  // Stufe 3 (28.11.2026, Sase): EIN FALSCHER VERSUCH ÖFFNET NICHTS. Die Übung (Rechnen) öffnet das nächste Kapitel erst, wenn sie
  // gelöst oder übersprungen ist (auch: Lösung angesehen = übersprungen). Nur im Leser; im Lab bleibt es, wie es ist (toolkit _is_locked).
  // Programmieraufgaben bleiben wie bisher (ein Lauf mit Fehler zählt dort als Versuch, die Lösung ansehen als „aufgegeben“).
  // (behauptete bisher: jede Antwort — auch eine falsche — öffnet das nächste Kapitel, DONE = solved|wrong|skipped)
  var FREI = { solved: 1, skipped: 1 };
  function torOffen(t) { return t.kind === 'calc' ? !!FREI[stOf(t)] : !!DONE[stOf(t)]; }
  function kapOffen(i) { if (GAST) return true; var kc = KS[i]; if (!kc) return true; var t = torKey(kc); return !t || torOffen(t); }
  // R7 (23.11.2026): ein Kapitel ohne Rechenaufgabe zählt nicht mehr von selbst als fertig (ML zeigte beim ersten Öffnen
  // „13 von 13 Kapiteln fertig“). Reihenfolge: Aufgabe der Route (wie bisher, wie im Lab) → sonst alle Programmieraufgaben des
  // Kapitels (wenn „Programmieren“ an ist) → sonst gelesen (Kapitelende im Bild oder zum nächsten Kapitel weitergeblättert).
  // (behauptete bisher: ohne Aufgabe der Route ist ein offenes Kapitel fertig)
  function gelesen(i) { var kc = KS[i]; return !!kc && load('gelesen.' + kc.seite.id, '') === '1'; }
  function alsGelesen(kc) {
    if (!kc || load('gelesen.' + kc.seite.id, '') === '1') return;
    save('gelesen.' + kc.seite.id, '1'); malToc(); fpSoon();   // R9: geht als lesen.k<n> an die App (digiFortschritt)
  }
  // R9 (24.11.2026, Sase Punkt 9): EIN Maß für Leser und App — ein Kapitel ist fertig, wenn alle seine Aufgaben der Einstellung
  // (Rechenaufgabe bei „Rechnen“, Programmieraufgaben bei „Programmieren“) gelöst oder übersprungen sind; ein Kapitel ohne solche
  // Aufgabe (auch: beide aus = nur lesen), wenn es gelesen ist. Die App zählt mit denselben Regeln (app.html kapStand).
  // (behauptete bisher, R7: nur die Aufgabe der Route zählt, eine falsche Antwort machte das Kapitel fertig, nur lesen = nie fertig)
  var FERTIG = { solved: 1, skipped: 1 };
  function kapFertig(i) {
    if (GAST || !kapOffen(i)) return false;
    var ts = tasks.filter(function (x) { return x.kap === i && ((x.kind === 'calc' && ST.rechnen) || (x.kind === 'code' && ST.code)); });
    if (ts.length) return ts.every(function (x) { return !!FERTIG[stOf(x)]; });
    return gelesen(i);
  }
  var gateT = 0;
  function gate() {
    var prev = null, byKey = {};
    tasks.forEach(function (t) { if (t.kind === 'code') byKey[t.key] = t; });
    tasks.forEach(function (t) {
      var s = stOf(t), lock = false;
      if (t.kind === 'calc') lock = false;
      else { var g = byKey[t.guard]; lock = !!(t.guard && g && ST.code && !DONE[stOf(g)]); }
      if (!kapOffen(t.kap)) lock = true;
      if (lock && !DONE[s]) s = 'locked';
      if (t.el.getAttribute('data-st') !== s) t.el.setAttribute('data-st', s);
      if (t.kind === 'calc' && DONE[s] && !load('dset.' + t.key, '')) save('dset.' + t.key, diffLv());
      malAufgabe(t);
    });
    KS.forEach(function (kc) {
      var offen = kapOffen(kc.i);
      if (kc.tor) { kc.tor.setAttribute('data-st', offen ? 'open' : 'locked'); kc.tor.style.setProperty('display', offen ? '' : 'none', 'important'); }
      kc.seite.el.setAttribute('data-offen', offen ? '1' : '0');
      malSperre(kc, offen); malEnde(kc);
    });
    malToc(); malKopf();
    W.clearTimeout(gateT); gateT = W.setTimeout(function () { fpDiff(); }, 0);
  }
  function uebenSichtbar() {
    wrap.setAttribute('data-rechnen', ST.rechnen ? '1' : '0'); wrap.setAttribute('data-code', ST.code ? '1' : '0');
  }
  function malSperre(kc, offen) {
    kc.sperre.hidden = offen; kc.text.hidden = !offen; kc.ende.hidden = !offen;
    if (offen) { kc.sperre.innerHTML = ''; return; }
    var t = torKey(kc), vk = t ? t.kap + 1 : kc.nr - 1, cd = t && t.kind === 'code';
    kc.sperre.innerHTML = '';
    kc.sperre.appendChild(mkh('div', 'l-schloss', ic('schloss')));
    var erst = erstP(kc.text);
    if (erst) {
      kc.sperre.appendChild(mk('p', 'l-label', w('darum'))); var v = mk('div', 'l-vorschau'); v.setAttribute('aria-hidden', 'true'); v.setAttribute('data-ab-ok', 'vorschau');   /* Runde 6: Vorschau eines gesperrten Kapitels, bewusst weich ausgeblendet (abgeschnitten.js: Ausnahme mit Grund) */ var c = erst.cloneNode(true);
      [].forEach.call(c.querySelectorAll('[id]'), function (x) { x.removeAttribute('id'); });
      [].forEach.call(c.querySelectorAll('button,a'), function (x) { var s = mk('span'); while (x.firstChild) s.appendChild(x.firstChild); x.parentNode.replaceChild(s, x); });   // nichts Bedienbares in der Vorschau
      v.appendChild(c); kc.sperre.appendChild(v);
    }
    var k = mk('div', 'l-weg-frei');
    k.appendChild(mk('h2', '', f(cd ? 'sperrTc' : 'sperrT', vk)));
    k.appendChild(mk('p', '', f(cd ? 'sperrSc' : 'sperrS', vk)));
    var ak = mk('div', 'l-aktionen');
    ak.appendChild(btn('l-knopf l-haupt', esc(f(cd ? 'zurProg' : 'zurUeb', vk)), function () { geh('k' + vk, cd ? 'code' : 'uebung'); }));
    ak.appendChild(btn('l-knopf', esc(w(cd ? 'ueberWeiterC' : 'ueberWeiter')), function () { if (t) { ueberspringe(t, false); ansage(f('jetztOffen', kc.nr)); geh('k' + kc.nr, null, { fokus: true }); } }));
    k.appendChild(ak); kc.sperre.appendChild(k);
  }
  function erstesWichtig(kc) {      // 2–3 Sätze aus dem Merksatz des Kapitels
    var m0 = kc.merk[0]; if (!m0) return [];
    var m = m0.cloneNode(true); [].forEach.call(m.querySelectorAll('[data-nbrw-l="' + (de ? 'en' : 'de') + '"]'), function (x) { x.remove(); });
    [].forEach.call(m.querySelectorAll('[hidden]'), function (x) { x.removeAttribute('hidden'); });
    var h = m.innerHTML.replace(/<\/p>\s*<p[^>]*>/g, ' ').replace(/^<p[^>]*>|<\/p>$/g, '');
    var parts = [], cur = '', depth = 0;
    h.split(/(<[^>]+>)/).forEach(function (p) {
      if (p.charAt(0) === '<') { if (/^<svg/i.test(p)) depth++; else if (/^<\/svg/i.test(p)) depth--; cur += p; return; }
      if (depth) { cur += p; return; }
      var re = /([.!?])\s+(?=[A-ZÄÖÜ„“"(])/g, i = 0, m2;
      while ((m2 = re.exec(p))) { cur += p.slice(i, m2.index + 1); parts.push(cur); cur = ''; i = re.lastIndex; }
      cur += p.slice(i);
    });
    if (cur.replace(/<[^>]+>/g, '').trim()) parts.push(cur);
    parts = parts.map(function (x) { return x.trim(); }).filter(function (x) { return x.replace(/<[^>]+>/g, '').trim().length > 2; });
    if (parts.length > 3) { var long = parts.slice().sort(function (a, b) { return plain(b).length - plain(a).length; }).slice(0, 3); parts = parts.filter(function (x) { return long.indexOf(x) >= 0; }); }
    return parts;
  }
  function malEnde(kc) {
    var e = kc.ende, r = GAST ? null : route(), nx = KS[kc.i + 1];
    var tCalc = tasks.filter(function (t) { return t.kap === kc.i && t.kind === 'calc'; })[0], tCode = tasks.filter(function (t) { return t.kap === kc.i && t.kind === 'code'; })[0];
    var haupt = r === 'calc' ? tCalc : r === 'code' ? tCode : null;
    var fertig = !r || !haupt || torOffen(haupt), ueb = haupt && stOf(haupt) === 'skipped', fal = haupt && stOf(haupt) === 'wrong';
    var sig = [r, haupt ? stOf(haupt) : '', tCode ? stOf(tCode) : '', nx ? kapOffen(nx.i) : '', lg, GAST].join('|');
    if (e.__sig === sig) return; e.__sig = sig;
    e.innerHTML = '';
    if (fertig && r) {
      e.appendChild(mkh('div', 'l-haken' + (RM ? '' : ' l-zieh'), ic('haken')));
      e.appendChild(mk('h2', '', f(ueb || fal ? 'abgeschlossen' : 'geschafft', kc.nr)));
      e.appendChild(mk('p', 'l-ende-s', (ueb ? w('uebersprS') : fal ? w('falschS') : '') + w('geschafftS')));
    } else if (!r) {
      e.appendChild(mkh('div', 'l-offen-ring', esc(String(kc.nr))));
      // nb191 (21.12.2026): Gäste lesen mit Übungen, aber ohne Sperren — kein „abgeschlossen“, kein „ohne Übungen“
      e.appendChild(mk('h2', '', f(GAST ? 'kapEnde' : 'abgeschlossen', kc.nr)));
      e.appendChild(mk('p', 'l-ende-s', w(GAST ? 'gastEndeS' : 'lesenS')));
    } else {
      e.appendChild(mkh('div', 'l-offen-ring', esc(String(kc.nr))));
      e.appendChild(mk('h2', '', nx ? f(r === 'code' ? 'nochEineC' : 'nochEine', kc.nr + 1) : f('abgeschlossen', kc.nr)));
      if (nx) e.appendChild(mk('p', 'l-ende-s', f(r === 'code' ? 'nochEineSc' : 'nochEineS', kc.nr + 1, nx.titel)));
    }
    var wi = erstesWichtig(kc);
    if (wi.length) {
      e.appendChild(mk('h3', 'l-label', w('wichtig')));
      var ol = mk('ol', 'l-wichtig'); wi.forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-n', String(i + 1))); li.appendChild(mkh('span', '', x)); ol.appendChild(li); }); e.appendChild(ol);
    }
    if (r && (tCalc || tCode)) {
      e.appendChild(mk('h3', 'l-label', w('deineUeb')));
      var bz = mk('div', 'l-bilanz');
      function zeile(t, kind) {
        var s = stOf(t), z = zahl(t.kind, t.key), d = mk('div', s === 'solved' ? 'l-ok' : DONE[s] ? 'l-warn' : '');
        var tt = kind === 'calc' ? (s === 'solved' ? w('uebGeloest') : s === 'wrong' ? w('uebFalsch') : DONE[s] ? w('uebUeber') : w('uebOffen')) : (s === 'solved' ? w('codeGeloest') : s === 'skipped' ? w('codeUeber') : s === 'wrong' ? w('codeFalsch') : w('codeOffen'));
        var sub = s === 'solved' ? (kind === 'calc' ? ((z.versuche || 1) <= 1 ? w('ersterV') : f('nterV', z.versuche)) : w('allePr')) : s === 'wrong' && kind === 'calc' ? w('nochmal') : DONE[s] ? w('nachholen') : (kind === 'code' ? w('freiw') : '');
        d.innerHTML = '<b>' + ic(s === 'solved' ? 'haken' : DONE[s] ? 'ueber' : 'info') + esc(tt) + '</b><span>' + esc(sub) + '</span>';
        bz.appendChild(d);
      }
      if (ST.rechnen && tCalc) zeile(tCalc, 'calc');
      if (ST.code && tCode) zeile(tCode, 'code');
      bz.appendChild(mkh('div', '', '<b>' + ic('uhr') + esc(f('etwa', kc.min)) + '</b><span>' + esc(w('fuerKap')) + '</span>'));
      e.appendChild(bz);
    }
    // Runde 9 (Sase 10.12.): keine Notiz zum Kapitel mehr am Kapitelende. Alte Notizen („notiz.<n>“) bleiben im Browser und gehen
    // mit „Fortschritt zurücksetzen“ weg; die Notizen an Stellen (Randspalte, 24-rand.js) bleiben.
    if (nx && kapOffen(nx.i)) {
      var a = btn('l-naechstes', '<span><span class="l-klein">' + esc(f('weiterMit', nx.nr)) + '</span><b>' + esc(nx.titel) + '</b></span>' + ic('pfeilr'), function () { geh('k' + nx.nr, null, { fokus: true }); });
      e.appendChild(a);
    } else if (nx) {
      var z0 = mkh('div', 'l-naechstes l-zu', '<span><span class="l-klein">' + esc(f(r === 'code' ? 'oeffnetNachC' : 'oeffnetNach', nx.nr)) + '</span><b>' + esc(nx.titel) + '</b></span>' + ic('schloss'));
      e.appendChild(z0);
    } else if (SB.fazit) {
      e.appendChild(btn('l-naechstes', '<span><span class="l-klein">' + esc(w('weiterFazit')) + '</span><b>' + esc(w('fazit')) + '</b></span>' + ic('pfeilr'), function () { geh('fazit', null, { fokus: true }); }));
    }
    var un = mk('div', 'l-ende-unten');
    if (kc.i > 0) un.appendChild(btn('l-knopf l-leise', ic('links', 'l-k') + esc(f('kapZurueck', kc.nr - 1)), function () { geh('k' + (kc.nr - 1), null, { fokus: true }); }));
    e.appendChild(un);
  }

  // ---------------------------------------------------------------- Kopf, Inhaltsverzeichnis, Unten-Leiste
  var AKT = null;         // aktuelle Seite
  var ZUSCHREIB = false;  // Runde 10 (Werkstatt A, stufe5-app): „‹ Schreibtisch“ oben im Inhalt, wenn die App es anbietet
  var ZURUECK = false;    // ‹ Übersicht nur, wenn die App sie anbietet (digiLernen kam)
  function schmal() { return (wrap.clientWidth || W.innerWidth) <= 760; }
  var kopfSig = '';
  function malKopf() {
    var sig = [lg, ZURUECK, AUSW && AUSW.an(), STARTOK].join('|'), kk = AKT && AKT.art === 'kapitel' ? f('kapVon', AKT.kap.nr, N) : AKT ? AKT.titel : '';
    if (sig === kopfSig) { var sm = kopf.querySelector('.l-titel small'); if (sm) sm.textContent = kk; return; }
    kopfSig = sig;
    kopf.innerHTML = '';
    if (ZURUECK) kopf.appendChild(btn('l-wz l-zurueck', ic('links') + '<span class="l-wort">' + esc(w('uebersicht')) + '</span>', function () { anApp({ digiZurueck: true }); }, w('uebersichtT')));
    var ti = mk('div', 'l-titel'); ti.appendChild(mk('span', 'l-titel-t', TITEL));
    ti.appendChild(mk('small', '', kk)); kopf.appendChild(ti);
    var re = mk('div', 'l-rechts');
    re.appendChild(btn('l-wz l-nur-breit', ic('suche') + '<span class="l-wort">' + esc(w('suchen')) + '</span>', function () { oeffne('suche'); }, w('suchenT')));
    re.appendChild(btn('l-wz l-nur-mittel', ic('liste') + '<span class="l-wort">' + esc(w('inhalt')) + '</span>', function () { oeffne('inhalt'); }, w('inhaltT')));
    if (AUSW && AUSW.an() && !STARTOK) re.appendChild(AUSW.knopf('l-wz l-nur-breit l-vorschlag', ic('stift') + '<span class="l-wort">' + esc(w('vorschlag')) + '</span>', w('vorschlagT')));
    if (!APPO && !ST.app) re.appendChild(btn('l-wz l-nur-breit l-einst', ic('einst') + '<span class="l-wort">' + esc(w('aa')) + '</span>', function () { oeffne('aa'); }, w('aaT')));   // Runde 12: kein „Aa“; Einstellungen nur ohne App
    kopf.appendChild(re); kopf.appendChild(fort);
    if (AUSW && AUSW.hinweisEl()) kopf.appendChild(AUSW.hinweisEl());      // Runde 6: der Hinweis steht im Kopf (verdeckt nichts)
    [].forEach.call(re.children, function (b) { b.setAttribute('aria-expanded', 'false'); });
    // unten (Handy): Inhalt · Suchen · Einstellungen (nur ohne App) — im Daumenbereich
    unten.innerHTML = '';
    unten.setAttribute('aria-label', w('inhalt'));
    [['inhalt', 'liste', w('inhalt')], ['suche', 'suche', w('suchen')]].concat(!APPO && !ST.app ? [['aa', 'einst', w('aa')]] : []).forEach(function (x) {
      var b = btn('l-ub', ic(x[1]) + '<span>' + esc(x[2]) + '</span>', function () { oeffne(x[0]); });
      b.setAttribute('aria-expanded', 'false'); b.setAttribute('data-was', x[0]); unten.appendChild(b);
    });
    if (AUSW && AUSW.an() && !STARTOK) unten.appendChild(AUSW.knopf('l-ub l-vorschlag', ic('stift') + '<span>' + esc(w('vorschlagKurz')) + '</span>', w('vorschlagT')));
  }
  function statusKap(kc) {
    var off = kapOffen(kc.i), fe = off && kapFertig(kc.i);   // R9: auch „nur lesen“ zählt (gelesen)
    return fe ? 'fertig' : off ? 'offen' : 'zu';
  }
  // Stufe 3 (28.11.2026, Sase): DER FORTSCHRITT ALS RING um die Nummer des Kapitels — Anteil der Aufgaben der Einstellung, die gelöst
  // oder übersprungen sind (Rechnen und/oder Programmieren); ein Kapitel ohne solche Aufgabe: gelesen = voll. Voll = fertig (Haken).
  function kapAnteil(i) {
    if (GAST) return 0;
    var ts = tasks.filter(function (x) { return x.kap === i && ((x.kind === 'calc' && ST.rechnen) || (x.kind === 'code' && ST.code)); });
    if (!ts.length) return gelesen(i) ? 1 : 0;
    return ts.filter(function (x) { return !!FERTIG[stOf(x)]; }).length / ts.length;
  }
  function ring(p, inner, cls, sr) {
    var R = 12.5, U = 2 * Math.PI * R, a = Math.max(0, Math.min(1, p));
    return '<span class="l-nr l-ring' + (cls ? ' ' + cls : '') + '" data-anteil="' + Math.round(a * 100) + '">'
      + '<svg class="l-ring-s" viewBox="0 0 30 30" aria-hidden="true" focusable="false"><circle class="l-ring-g" cx="15" cy="15" r="' + R + '"/>'
      + (a > 0 ? '<circle class="l-ring-f" cx="15" cy="15" r="' + R + '" stroke-dasharray="' + (U * a).toFixed(2) + ' ' + U.toFixed(2) + '" transform="rotate(-90 15 15)"/>' : '')
      + '</svg><span class="l-ring-i">' + inner + '</span>' + (sr ? '<span class="l-sr">' + esc(sr) + '</span>' : '') + '</span>';
  }
  function tocListe(mitSub) {
    var ol = mk('ol', 'l-toc');
    function eintrag(id, nr, titel, st, sub, extraCls) {
      var li = mk('li', extraCls || ''), cur = AKT && AKT.id === id, kc1 = SB[id] && SB[id].kap, ant = kc1 ? kapAnteil(kc1.i) : 0;
      var mark = st === 'fertig' ? ring(1, ic('haken'), 'l-fertig', w('fertig') + ': ')
        : st === 'zu' ? '<span class="l-nr l-gesperrt">' + ic('schloss') + '<span class="l-sr">' + esc(w('zu')) + ': </span></span>'
        : st === 'neben' ? '<span class="l-nr l-neben">' + ic(nr) + '</span>'
        : ring(ant, esc(String(nr)), cur ? 'l-hier' : '', ant > 0 ? f('anteilT', Math.round(ant * 100)) + ': ' : '');
      var a = btn('l-toc-a', mark + '<span class="l-toc-t">' + esc(titel) + '</span>', function () { schliesse(); geh(id, null, { fokus: true }); });
      if (cur) a.setAttribute('aria-current', 'page');
      if (st === 'zu') { var kc0 = SB[id] && SB[id].kap, t0 = kc0 && torKey(kc0); a.title = t0 ? f(t0.kind === 'code' ? 'zuTc' : 'zuT', t0.kap + 1) : w('zu'); a.classList.add('l-zu'); }
      li.appendChild(a);
      if (cur && mitSub && sub && sub.length > 1) {
        var ul = mk('ul', 'l-unter');
        sub.forEach(function (x) {
          if ((x.art === 'uebung' && !ST.rechnen) || (x.art === 'code' && !ST.code)) return;
          var b = btn('l-unter-a', esc(x.name), function () { schliesse(); zuAbschnitt(x.id, true); }); b.setAttribute('data-ziel', x.id); ul.appendChild(mk('li')).appendChild(b);
        });
        li.appendChild(ul);
      }
      ol.appendChild(li);
    }
    if (SB.einf) eintrag('einf', 'info', w('einf'), 'neben', SB.einf.abschnitte, 'l-neben-li');
    KS.forEach(function (kc) { eintrag(kc.seite.id, kc.nr, kc.titel, statusKap(kc), kc.abschnitte); });
    if (SB.fazit || SB.quellen) ol.appendChild(mk('li', 'l-trenn')).setAttribute('aria-hidden', 'true');
    if (SB.fazit) eintrag('fazit', 'merk', w('fazit'), 'neben', SB.fazit.abschnitte, 'l-neben-li');
    if (SB.quellen) eintrag('quellen', 'buch', w('quellen'), 'neben', null, 'l-neben-li');
    return ol;
  }
  function zaehlen() {
    var r = route(), nf = 0, ng = 0, nt = 0;
    KS.forEach(function (kc) { if (kapFertig(kc.i) && kapOffen(kc.i)) nf++; });
    tasks.forEach(function (t) { if ((t.kind === 'calc' && !ST.rechnen) || (t.kind === 'code' && !ST.code)) return; nt++; if (stOf(t) === 'solved') ng++; });
    return { nf: nf, ng: ng, nt: nt };
  }
  function balken(z) { var b = mk('div', 'l-balken'); b.setAttribute('aria-hidden', 'true'); KS.forEach(function (kc) { var i = mk('i'); if (kapFertig(kc.i) && kapOffen(kc.i)) i.className = 'l-f'; b.appendChild(i); }); return b; }
  function malToc() {
    nav.innerHTML = ''; nav.setAttribute('aria-label', w('inhaltT'));
    if (ZUSCHREIB) nav.appendChild(btn('l-zur-app', ic('links') + '<span>' + esc(w('zumSchreib')) + '</span>', function () { anApp({ digiZurueck: 'schreibtisch' }); }));
    nav.appendChild(mk('h2', 'l-inhalt-h', w('inhalt')));
    nav.appendChild(tocListe(true));
    var z = zaehlen(), fu = mk('div', 'l-inhalt-fuss');
    if (GAST) { fu.classList.add('l-gast-fuss'); fu.appendChild(gastZeile()); nav.appendChild(fu); zeileEinpassen(); spy(); return; }
    nav.style.scrollPaddingBottom = '';   // Stufe 9e/9g: kein Fortschritt; die Zeile einmal je Notebook
    // R9: Kapitel zählen auch bei „nur lesen“ (gelesen), wie in der App; die Zeile „gelöst“ nur, wenn Aufgaben an sind
    fu.appendChild(mkh('p', 'l-fort', '<b>' + z.nf + '</b> <span>' + esc(f('fertigVon', N)) + '</span>'));
    fu.appendChild(balken(z));
    if (route()) fu.appendChild(mk('p', 'l-fort-s', f('geloestVon', z.ng, z.nt)));
    if (!ST.app) fu.appendChild(mk('p', 'l-fort-s', w('lokal')));
    nav.appendChild(fu);
    spy();
  }

  // ---------------------------------------------------------------- Seiten wechseln
  function abschnittVon(id) { var el = wrap.querySelector('[id="' + id + '"]'); return el; }
  function geh(id, abschnitt, o) {
    o = o || {};
    if (typeof o.y !== 'number') HOLEN = null;      // Stufe 9e: ein anderer Sprung beendet das Nachholen der Rollhöhe
    var s = SB[id]; if (!s) s = SEITEN.filter(function (x) { return x.art === 'kapitel'; })[0] || SEITEN[0];
    if (!s) return;
    var neu = AKT !== s;
    if (neu && AKT && AKT.art === 'kapitel' && s.art === 'kapitel' && s.kap && AKT.kap && s.kap.i === AKT.kap.i + 1) alsGelesen(AKT.kap);   // R7: weitergeblättert = gelesen
    if (neu) { ruheNeu(); SEITEN.forEach(function (x) { x.el.hidden = x !== s; }); AKT = s; malKopf(); malToc(); }
    if (neu && AUSW && AUSW.aktiv()) AUSW.markiere();      // Runde 5: auch die neue Seite trägt data-baustein
    W.requestAnimationFrame(function () {
      abbAlle(); if (neu) dichtPruefen('seite');
      var ziel = abschnitt ? s.el.querySelector('[data-abschnitt="' + abschnitt + '"]:not([hidden])') : null;
      if (typeof o.y === 'number') scrollTo(o.y, false);      // Stufe 9e: Rollhöhe vom letzten Mal
      else if (ziel && ziel.offsetParent !== null) zuEl(ziel, !neu && !o.still); else if (neu || o.oben) scrollTo(0, false);
      if (o.fokus) { var h = ziel ? (ziel.querySelector('h2,h3,.l-frage') || ziel) : s.el.querySelector('h1'); if (h) { if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1'); try { h.focus({ preventScroll: true }); } catch (e) {} } }
      spy(); ortMerken(true, ziel && ziel.offsetParent !== null ? abschnitt : null);
    });
    if (neu) ansage(s.art === 'kapitel' ? f('kapVon', s.kap.nr, N) + ': ' + s.titel : s.titel);
    if (HULL) { try { W.history.replaceState(null, '', '#' + s.id + (abschnitt ? '-' + abschnitt : '')); } catch (e) {} }
  }
  function zuAbschnitt(elId, sanft) {
    var el = abschnittVon(elId); if (!el) return;
    var s = el.closest('.l-seite'); if (s && s.hidden) geh(s.getAttribute('data-seite'));
    W.requestAnimationFrame(function () { zuEl(el, sanft); var h = el.querySelector('h2,h3,.l-frage,h1'); if (h) { if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1'); try { h.focus({ preventScroll: true }); } catch (e) {} } });
  }
  function ansage(s) { live.textContent = ''; W.setTimeout(function () { live.textContent = s; }, 30); }

  // Lesestelle: Abschnitt im Blick (Scrollspy), Fortschrittslinie im Kopf, Ort merken + an die App melden
  var spyT = 0, ORT = jload('ort', null), ortT = 0, ortZuletzt = '';
  // Stufe 9e: HOLEN = die Rollhöhe, die beim Öffnen wiederkommen soll (bis der Lesende selbst rollt, tippt oder klickt: NUTZER)
  var HOLEN = null, NUTZER = false;
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (ev) { D.addEventListener(ev, function () { NUTZER = true; }, { passive: true, capture: true }); });
  W.addEventListener('pagehide', function () { ortMerken(true); });
  function aktAbschnitt() {
    if (!AKT) return null;
    var y = kopfH() + 40 + (SC ? SC.getBoundingClientRect().top : 0), best = null;
    [].forEach.call(AKT.el.querySelectorAll('[data-abschnitt]'), function (el) {
      if (el.offsetParent === null) return;
      var r = el.getBoundingClientRect(); if (r.top <= y + 120) best = el;
    });
    return best || AKT.el.querySelector('[data-abschnitt]');
  }
  function spy() {
    if (!AKT) return;
    var a = aktAbschnitt(), id = a ? a.id : '';
    [].forEach.call(nav.querySelectorAll('.l-unter-a'), function (b) { b.classList.toggle('l-an', b.getAttribute('data-ziel') === id); if (b.getAttribute('data-ziel') === id) b.setAttribute('aria-current', 'location'); else b.removeAttribute('aria-current'); });
    // R7: Kapitelende im Bild (der Kasten „Kapitel geschafft“ ragt mindestens 40 px herein) = gelesen
    if (AKT.art === 'kapitel' && AKT.kap && !AKT.kap.ende.hidden && AKT.kap.ende.offsetParent !== null) {
      var er = AKT.kap.ende.getBoundingClientRect(), un = SC ? SC.getBoundingClientRect().bottom : W.innerHeight;
      if (er.height > 0 && er.top < un - 40) alsGelesen(AKT.kap);
    }
    var h = SC ? SC.scrollHeight - SC.clientHeight : D.documentElement.scrollHeight - W.innerHeight;
    fort.style.width = (h > 0 ? Math.min(100, scrollTop() / h * 100) : 0) + '%';
  }
  function ortMerken(sofort, ab0) {
    if (!AKT) return;
    var a = aktAbschnitt(), ab = ab0 || (a ? a.getAttribute('data-abschnitt') : 'text');
    var o = { seite: AKT.id, kapitel: AKT.art === 'kapitel' ? AKT.kap.nr : null, abschnitt: ab, zeit: now(), y: Math.round(HOLEN && !NUTZER && HOLEN.seite === AKT.id ? HOLEN.y : scrollTop()) };
    var sig = o.seite + '|' + o.abschnitt;
    save('ort', JSON.stringify(o)); ORT = o;          // Stufe 9e: immer, mit Rollhöhe (zum Neuladen); nur in diesem Browser
    if (sig === ortZuletzt) return;
    ortZuletzt = sig;
    W.clearTimeout(ortT);
    ortT = W.setTimeout(function () { anApp({ digiOrt: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', kapitel: o.kapitel, seite: o.seite, abschnitt: o.abschnitt, titel: AKT ? AKT.titel : '', von: N } }); }, sofort ? 300 : 1000);
  }
  var scT = 0, ySt = 0;
  (SC || W).addEventListener('scroll', function () {
    if (scT) return;
    scT = W.requestAnimationFrame(function () {
      scT = 0; spy(); W.clearTimeout(spyT); spyT = W.setTimeout(function () { ortMerken(false); }, 400);
      var y = scrollTop();                          // Leiste unten: beim Lesen nach unten weg, beim Zurückrollen wieder da
      if (Math.abs(y - ySt) > 24) { wrap.toggleAttribute('data-l-weg', y > ySt && y > 200); ySt = y; }
    });
  }, { passive: true });
  // Tastatur am Handy: die Leiste unten verschwindet, solange ein Feld den Fokus hat (sie deckt sonst die Eingabe)
  wrap.addEventListener('focusin', function (e) { if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) wrap.setAttribute('data-l-tippen', '1'); });
  wrap.addEventListener('focusout', function () { W.setTimeout(function () { var a = D.activeElement; if (!a || !/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) wrap.removeAttribute('data-l-tippen'); }, 50); });
  try {
    if (W.visualViewport) W.visualViewport.addEventListener('resize', function () {
      var a = D.activeElement;
      if (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && wrap.contains(a)) W.setTimeout(function () { var r = a.getBoundingClientRect(), vh = W.visualViewport.height; if (r.bottom > vh - 16 || r.top < kopfH()) a.scrollIntoView({ block: 'center' }); }, 60);
    });
  } catch (e) {}

  // ---------------------------------------------------------------- Schwebendes: Inhalt (Handy), Suche, Aa
  var OFFEN = '', vorFokus = null;
  function schliesse() {
    if (!OFFEN) return;
    schwebe.innerHTML = ''; OFFEN = '';
    [].forEach.call(wrap.querySelectorAll('[aria-expanded=true].l-wz,[aria-expanded=true].l-ub'), function (b) { b.setAttribute('aria-expanded', 'false'); });
    wrap.removeAttribute('data-l-blatt');
    if (vorFokus && vorFokus.isConnected) { try { vorFokus.focus({ preventScroll: true }); } catch (e) {} }
  }
  function falle(dlg) {          // Fokus bleibt im Blatt (Tab / Umschalt+Tab)
    dlg.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      var fs = [].filter.call(dlg.querySelectorAll('button,input,textarea,a[href],[tabindex]:not([tabindex="-1"])'), function (x) { return !x.disabled && x.offsetParent !== null; });
      if (!fs.length) return;
      var a = fs[0], z = fs[fs.length - 1];
      if (e.shiftKey && D.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && D.activeElement === z) { e.preventDefault(); a.focus(); }
    });
  }
  // ---------------------------------------------------------------- Runde 11 (Sase 12.12.): am Handy gehört das Inhaltsverzeichnis in den
  // Leser, als Seitenpanel links. Ein kleiner Griff am linken Rand öffnet es (tippen oder nach rechts wischen); nach links wischen, ein Tipp
  // daneben, Esc oder die Wahl eines Eintrags schließen es. Es ist dasselbe Verzeichnis wie am PC (mit „‹ Schreibtisch“, Fortschritt).
  // An die App: {digiInhalt:'auf'|'zu'}; von der App: {digiLeserZu:true} (alles schließen). Stufe 7: {digiLeserOeffne:'inhalt'} gibt es nicht mehr.
  if (!nav.id) nav.id = 'l-' + ID + '-inhalt';
  var griff = btn('l-inhalt-griff', '<span class="l-griff-strich" aria-hidden="true"></span>', function () { inhaltPanel(!wrap.hasAttribute('data-l-inhalt-auf')); }, w('inhaltAuf'));
  griff.setAttribute('aria-label', w('inhaltAuf')); griff.setAttribute('aria-expanded', 'false'); griff.setAttribute('aria-controls', nav.id);
  var nSchleier = mk('div', 'l-inhalt-schleier'); nSchleier.setAttribute('aria-hidden', 'true');
  nSchleier.addEventListener('click', function () { inhaltPanel(false); });
  wrap.appendChild(nSchleier); wrap.appendChild(griff);
  var vorFokusI = null, zeigerZeit = 0;
  wrap.addEventListener('pointerdown', function () { zeigerZeit = now(); }, { passive: true, capture: true });
  wrap.addEventListener('touchstart', function () { zeigerZeit = now(); }, { passive: true, capture: true });
  function inhaltAuf() { return wrap.hasAttribute('data-l-inhalt-auf'); }
  function inhaltPanel(auf, ohneFokus) {
    if (auf && !schmal()) return;
    if (!!auf === inhaltAuf()) return;
    if (auf) {
      schliesse(); vorFokusI = D.activeElement;
      wrap.setAttribute('data-l-inhalt-auf', ''); nav.setAttribute('role', 'dialog'); nav.setAttribute('aria-modal', 'true'); nav.setAttribute('aria-label', w('inhaltT'));
      W.setTimeout(function () { var cur = nav.querySelector('[aria-current=page]') || nav.querySelector('button'); if (cur) { try { cur.focus({ preventScroll: true, focusVisible: now() - zeigerZeit > 900 }); cur.scrollIntoView({ block: 'center' }); } catch (e) {} } }, 30);   // Runde 12: nach Tipp/Wischen ohne Fokusrahmen
    } else {
      wrap.removeAttribute('data-l-inhalt-auf'); nav.removeAttribute('role'); nav.removeAttribute('aria-modal');
      if (!ohneFokus) { var z = vorFokusI && vorFokusI.isConnected && !nav.contains(vorFokusI) ? vorFokusI : griff; try { z.focus({ preventScroll: true }); } catch (e) {} }
    }
    griff.setAttribute('aria-expanded', auf ? 'true' : 'false'); griff.setAttribute('aria-label', auf ? w('inhaltZu') : w('inhaltAuf'));
    [].forEach.call(wrap.querySelectorAll('.l-ub[data-was="inhalt"]'), function (b) { b.setAttribute('aria-expanded', auf ? 'true' : 'false'); });
    anApp({ digiInhalt: auf ? 'auf' : 'zu' });
  }
  // ein Eintrag gewählt (Kapitel, Abschnitt, „‹ Schreibtisch“): das Panel geht zu, der Leser springt
  nav.addEventListener('click', function (e) { if (inhaltAuf() && e.target.closest && e.target.closest('button')) W.setTimeout(function () { inhaltPanel(false, true); }, 0); });
  nav.addEventListener('keydown', function (e) {          // Fokus bleibt im offenen Panel
    if (!inhaltAuf()) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); inhaltPanel(false); return; }
    if (e.key !== 'Tab') return;
    var fs = [].filter.call(nav.querySelectorAll('button,a[href],[tabindex]:not([tabindex="-1"])'), function (x) { return !x.disabled && x.offsetParent !== null; });
    if (!fs.length) return;
    if (e.shiftKey && D.activeElement === fs[0]) { e.preventDefault(); fs[fs.length - 1].focus(); } else if (!e.shiftKey && D.activeElement === fs[fs.length - 1]) { e.preventDefault(); fs[0].focus(); }
  });
  // Wischen: vom Griff oder vom linken Rand (24 px) nach rechts öffnet, auf dem Panel oder daneben nach links schließt
  var wx0 = null, wy0 = 0, wAuf = false;
  wrap.addEventListener('touchstart', function (e) {
    wx0 = null; if (!schmal() || e.touches.length !== 1) return;
    var t = e.touches[0], auf = inhaltAuf(), z = e.target.closest ? e.target : null;
    if ((!auf && (t.clientX <= 24 || (z && z.closest('.l-inhalt-griff')))) || (auf && z && (z.closest('.l-inhalt') || z.closest('.l-inhalt-schleier')))) { wx0 = t.clientX; wy0 = t.clientY; wAuf = auf; }
  }, { passive: true });
  wrap.addEventListener('touchend', function (e) {
    if (wx0 === null) return; var t = e.changedTouches[0], dx = t.clientX - wx0, dy = t.clientY - wy0; wx0 = null;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.3) return;
    if (!wAuf && dx > 0) inhaltPanel(true); else if (wAuf && dx < 0) inhaltPanel(false);
  }, { passive: true });
  W.addEventListener('resize', function () { if (inhaltAuf() && !schmal()) inhaltPanel(false, true); });
  function oeffne(was, wort) {
    if (was === 'inhalt' && schmal()) { inhaltPanel(!inhaltAuf()); return; }     // Runde 11: am Handy das Seitenpanel statt des Blatts
    if (OFFEN === was) { schliesse(); return; }
    var war = OFFEN; schliesse(); if (!war) vorFokus = D.activeElement;
    OFFEN = was; wrap.setAttribute('data-l-blatt', was);
    [].forEach.call(wrap.querySelectorAll('.l-ub[data-was="' + was + '"]'), function (b) { b.setAttribute('aria-expanded', 'true'); });
    var sl = mk('div', 'l-schleier' + (schmal() ? '' : ' l-klar')); sl.addEventListener('click', schliesse); schwebe.appendChild(sl);
    var dlg = mk('div', 'l-blatt l-dialog l-blatt-' + was); dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true');
    dlg.appendChild(mkh('div', 'l-griff', '')).setAttribute('aria-hidden', 'true');
    var kz = mk('div', 'l-blatt-kopf'), h = mk('h2', '', was === 'suche' ? w('suchen') : was === 'aa' ? w('aa') : w('inhalt'));
    h.id = 'l-' + ID + '-blatt-h'; dlg.setAttribute('aria-labelledby', h.id);
    var hk = mk('div'); hk.appendChild(h);
    if (was === 'inhalt' && route()) { var z = zaehlen(); hk.appendChild(mk('p', 'l-blatt-s', z.nf + ' ' + f('fertigVon', N) + ', ' + f('geloestVon', z.ng, z.nt))); }
    kz.appendChild(hk); kz.appendChild(btn('l-wz l-zu-knopf', ic('zu'), schliesse, w('schliessen'))); dlg.appendChild(kz);
    if (was === 'suche' || was === 'inhalt') {
      var lab = mk('label', 'l-suchfeld'); lab.innerHTML = ic('suche', 'l-k');
      var inp = mk('input'); inp.type = 'search'; inp.placeholder = w('suchePh'); inp.setAttribute('aria-label', w('sucheL')); inp.value = wort || '';
      inp.setAttribute('enterkeyhint', 'search'); inp.setAttribute('autocomplete', 'off');
      lab.appendChild(inp); dlg.appendChild(lab);
      var tr = mk('div', 'l-treffer'); tr.setAttribute('aria-live', 'polite'); dlg.appendChild(tr);
      var tc = null;
      if (was === 'inhalt') { tc = mk('div', 'l-blatt-toc'); tc.appendChild(tocListe(true)); dlg.appendChild(tc); if (!ST.app) dlg.appendChild(mk('p', 'l-notiz-klein', w('lokal'))); }
      else tr.appendChild(mk('p', 'l-tk', w('sucheLeer')));
      inp.addEventListener('input', function () { suche(inp.value, tr); if (tc) tc.hidden = !!inp.value.trim(); });
      inp.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown') { var x = tr.querySelector('button'); if (x) { e.preventDefault(); x.focus(); } }
        if (e.key === 'Enter') { var y = tr.querySelector('button'); if (y) { e.preventDefault(); y.click(); } }
      });
      tr.addEventListener('keydown', function (e) {
        var bs = [].slice.call(tr.querySelectorAll('button')), i = bs.indexOf(D.activeElement);
        if (e.key === 'ArrowDown' && i >= 0 && i < bs.length - 1) { e.preventDefault(); bs[i + 1].focus(); }
        if (e.key === 'ArrowUp') { e.preventDefault(); if (i > 0) bs[i - 1].focus(); else inp.focus(); }
      });
      if (wort) suche(wort, tr);
      schwebe.appendChild(dlg);
      if (was === 'suche' || !schmal()) { try { inp.focus(); } catch (e) {} }
      else { var cur = dlg.querySelector('[aria-current=page]'); W.setTimeout(function () { (cur || inp).focus({ preventScroll: true }); if (cur) cur.scrollIntoView({ block: 'center' }); }, 20); }
    } else if (was === 'aa') {
      aaInhalt(dlg); schwebe.appendChild(dlg);
      W.setTimeout(function () { var hh = dlg.querySelector('h2'); hh.setAttribute('tabindex', '-1'); hh.focus(); }, 20);
    }
    falle(dlg);
    [].forEach.call(kopf.querySelectorAll('.l-wz'), function (b) { b.setAttribute('aria-expanded', 'false'); });
  }
  function seg(label, opts, aktiv, fn) {
    var g = mk('div', 'l-segment'); g.setAttribute('role', 'radiogroup'); g.setAttribute('aria-label', label);
    opts.forEach(function (o) { var b = btn('', esc(o[1]), function () { fn(o[0]); }); b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(o[0] === aktiv)); b.setAttribute('data-v', o[0]); g.appendChild(b); });
    return g;
  }
  function schalter(name, satz, an, fn) {
    var z = mk('div', 'l-schalter-zeile'), id = 'l-s-' + Math.random().toString(36).slice(2, 8);
    var t = mk('span'); t.appendChild(mk('b', '', name)); t.lastChild.id = id; if (satz) t.appendChild(mk('span', '', satz)); z.appendChild(t);
    var b = btn('l-schalter', '', function () { fn(b.getAttribute('aria-checked') !== 'true'); }); b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', String(an)); b.setAttribute('aria-labelledby', id);
    z.appendChild(b); z.addEventListener('click', function (e) { if (e.target !== b && !b.contains(e.target)) b.click(); });
    return z;
  }
  var CODEUI = { code: '', msg: '', ok: false, frage: false, rmsg: '' };
  function aaInhalt(dlg) {
    var bd = mk('div', 'l-aa');
    // 29.11.2026 (Sase 04:48): keine Zeile „Erscheinung“ mehr — hell/dunkel bestimmt die Umgebung bzw. die App
    if (!ST.app) {
      var z3 = mk('div', 'l-zeile'); z3.appendChild(mk('b', '', w('ueben'))); z3.appendChild(mk('p', 'l-erkl', w('uebenS')));
      z3.appendChild(schalter(w('rechenA'), w('rechenAS'), ST.rechnen, function (v) { ST.rechnen = v; save('rechnen', v ? '1' : '0'); einstellungenNeu(); aaNeu(); }));
      z3.appendChild(schalter(w('progA'), w('progAS'), ST.code, function (v) { ST.code = v; save('code', v ? '1' : '0'); einstellungenNeu(); aaNeu(); }));
      bd.appendChild(z3);
      var z5 = mk('div', 'l-zeile'); z5.appendChild(mk('b', '', w('sprache')));
      z5.appendChild(seg(w('sprache'), [['de', 'Deutsch'], ['en', 'English']], lg, function (v) { setLang(v, true); aaNeu(); })); bd.appendChild(z5);
      var z6 = mk('div', 'l-zeile'); if (GAST) z6.hidden = true; z6.appendChild(mk('b', '', w('fortschritt'))); z6.appendChild(mk('p', 'l-erkl', w('fortS')));
      var row = mk('div', 'l-knopf-reihe');
      row.appendChild(btn('l-knopf', esc(w('codeZeigen')), function () { pcCode().then(function (c) { CODEUI.code = c; CODEUI.msg = ''; }, function () { CODEUI.code = ''; CODEUI.msg = w('cInsec'); CODEUI.ok = false; }).then(aaNeu); }));
      z6.appendChild(row);
      if (CODEUI.code) {
        z6.appendChild(mk('p', 'l-erkl', w('codeKeep')));
        var pre = mk('pre', 'l-pcode', CODEUI.code); z6.appendChild(pre);
        z6.appendChild(btn('l-knopf l-leise', ic('kopie', 'l-k') + esc(w('kopieren').replace(/Code /, '')), function (b) { try { W.navigator.clipboard.writeText(CODEUI.code).then(function () { b.textContent = w('codeKopiert'); }, function () {}); } catch (e) {} }));
      }
      var ci = mk('input', 'l-eingabe'); ci.type = 'text'; ci.placeholder = w('codeEinPh'); ci.setAttribute('aria-label', w('codeEinPh')); ci.spellcheck = false; z6.appendChild(ci);
      z6.appendChild(btn('l-knopf', esc(w('codeLaden')), function () { pcApply(ci.value).then(function (r) { CODEUI.msg = r[1]; CODEUI.ok = r[0]; if (r[0]) CODEUI.code = ''; aaNeu(); }); }));
      if (CODEUI.msg) { var m = mk('p', 'l-meldung ' + (CODEUI.ok ? 'l-ok' : 'l-no'), CODEUI.msg); m.setAttribute('role', 'status'); z6.appendChild(m); }
      bd.appendChild(z6);
      var z7 = mk('div', 'l-zeile'); z7.appendChild(mk('b', '', w('vonVorn'))); z7.appendChild(mk('p', 'l-erkl', w('vonVornS')));
      if (!CODEUI.frage) z7.appendChild(btn('l-knopf l-gefahr', esc(w('vonVorn')), function () { CODEUI.frage = true; CODEUI.rmsg = ''; aaNeu(); }));
      else {
        z7.appendChild(mk('p', 'l-erkl l-frage-z', w('sicher')));
        var q = mk('div', 'l-knopf-reihe');
        q.appendChild(btn('l-knopf l-gefahr', esc(w('ja')), function () { CODEUI.frage = false; zuruecksetzen(); CODEUI.rmsg = w('zurueckgesetzt'); aaNeu(); }));
        q.appendChild(btn('l-knopf l-leise', esc(w('nein')), function () { CODEUI.frage = false; aaNeu(); }));
        z7.appendChild(q);
      }
      if (CODEUI.rmsg) z7.appendChild(mk('p', 'l-meldung l-ok', CODEUI.rmsg));
      bd.appendChild(z7);
      if (!GAST) bd.appendChild(mk('p', 'l-notiz-klein', w('konto')));
    }
    bd.appendChild(mk('p', 'l-notiz-klein l-nur-breit', w('tasten')));
    dlg.appendChild(bd);
  }
  function aaNeu() {
    var dlg = schwebe.querySelector('.l-blatt-aa'); if (!dlg) return;
    var fokus = D.activeElement, sel = fokus && fokus.getAttribute ? (fokus.getAttribute('data-v') ? '[data-v="' + fokus.getAttribute('data-v') + '"]' : fokus.classList.contains('l-gross') ? '.l-gross' : fokus.classList.contains('l-klein') ? '.l-klein' : '') : '';
    var bd = dlg.querySelector('.l-aa'), y = dlg.scrollTop; if (bd) bd.remove(); aaInhalt(dlg); dlg.scrollTop = y;
    var h = dlg.querySelector('h2'); if (h) h.textContent = w('aa');
    if (sel) { var x = dlg.querySelector(sel); if (x) x.focus(); }
  }
  function gastSetzen(b) {
    b = !!b; if (b === GAST) return; GAST = b; wrap.toggleAttribute('data-l-gast', GAST); MEM = GAST ? {} : null;
    tasks.forEach(function (t) { t.hint = Math.max(0, parseInt(load('hint.' + t.key, '0'), 10) || 0); t.hintAuf = false; if (t.rueck) t.rueck.hidden = true; });
    KS.forEach(function (kc) { kc.ende.__sig = null; }); tasks.forEach(function (t) { t.sol = false; }); gate(); malToc(); if (OFFEN === 'aa') aaNeu();
    var so2 = wrap.querySelector('.l-so .l-so2'); if (so2) so2.textContent = GAST ? w('soLiestG') : w('soLiestL')[1];   // nb191
  }
  function einstellungenNeu() { uebenSichtbar(); tasks.forEach(function (t) { malAufgabe(t); }); gate(); fpVoll(); }

  // ---------------------------------------------------------------- Suche
  var IDX = null;
  function index() {
    if (IDX) return IDX;
    IDX = [];
    SEITEN.forEach(function (s) {
      var kc = s.kap, wo0 = kc ? f('kap', kc.nr) : s.titel;
      IDX.push({ s: s, el: s.el.querySelector('h1'), art: w('artTitel'), t: s.titel, wo: wo0 });
      [].forEach.call(s.el.querySelectorAll('p.l-lt, p.l-mt, .l-begriffe dt, .l-ziel-t, h3.l-abb-t, .l-frage, h2.l-zw2, p.l-quelle'), function (el) {
        if (el.closest('.l-zu-seite,.l-rand')) return;
        var spr = el.closest('[data-nbrw-l]'); if (spr && spr.getAttribute('data-nbrw-l') !== lg) return;
        var dd = el.tagName === 'DT' ? el.nextElementSibling : null;
        var t = ohneZitat(el) + (dd ? ': ' + ohneZitat(dd) : '');
        if (!t) return;
        var art = el.closest('.l-merk') ? w('artMerk') : el.closest('.l-glossar') ? w('artGlossar') : el.closest('.l-begriffe') ? (s.id === 'fazit' ? w('artFazit') : w('artBegr')) : el.closest('.l-abb') ? w('artAbb')
          : el.closest('.l-code') ? w('artCode') : el.closest('.l-aufg') ? w('artUeb') : w('artText');
        IDX.push({ s: s, el: el, art: art, t: t, wo: wo0 });
      });
    });
    return IDX;
  }
  function ohneZitat(el) { var c = el.cloneNode(true); [].forEach.call(c.querySelectorAll('.l-zitat'), function (x) { x.remove(); }); return txt(c); }
  function norm(s) { return String(s).toLowerCase().normalize ? String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '') : String(s).toLowerCase(); }
  function suche(q, tr) {
    q = q.trim(); tr.innerHTML = '';
    if (!q) { tr.appendChild(mk('p', 'l-tk', w('sucheLeer'))); return; }
    var nq = norm(q), hits = [];
    index().forEach(function (e) { var nt = norm(e.t), i = nt.indexOf(nq); if (i >= 0) hits.push({ e: e, i: i }); });
    hits.sort(function (a, b) { return (a.e.art === w('artTitel') ? 0 : 1) - (b.e.art === w('artTitel') ? 0 : 1); });
    tr.appendChild(mk('p', 'l-tk', !hits.length ? w('nichts') : hits.length === 1 ? f('treffer1', q) : f('treffer', hits.length, q)));
    hits.slice(0, 12).forEach(function (h) {
      var e = h.e, kc = e.s.kap, zu = kc && !kapOffen(kc.i);
      var a = mk('button', 'l-treffer-a' + (zu ? ' l-zu' : '')); a.type = 'button';
      var t = e.t, st = Math.max(0, h.i - 60); st = st ? t.lastIndexOf(' ', st) + 1 : 0;
      var sn = (st ? '… ' : '') + t.slice(st, st + 170) + (t.length > st + 170 ? ' …' : '');
      var re = new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig');
      a.innerHTML = '<span class="l-wo">' + esc(e.wo + ' · ' + e.art + (zu ? ' · ' + w('nochZuS') : '')) + '</span><span class="l-was">' + esc(sn).replace(re, '<mark>$1</mark>') + '</span>';
      a.addEventListener('click', function () {
        schliesse(); geh(e.s.id);
        W.requestAnimationFrame(function () {
          if (e.el && e.el.offsetParent !== null) { zuEl(e.el, false); if (!RM) { e.el.classList.remove('l-fund'); void e.el.offsetWidth; e.el.classList.add('l-fund'); } }
        });
      });
      tr.appendChild(a);
    });
    if (hits.length > 12) tr.appendChild(mk('p', 'l-tk', f('mehrTreffer', hits.length - 12)));
  }

  // ---------------------------------------------------------------- Erscheinung, Schrift, Sprache
  // 29.11.2026 (Sase 04:48): HELL UND DUNKEL FOLGEN IMMER DER UMGEBUNG; der Leser hat keinen eigenen Schalter mehr (die Zeile
  // „Erscheinung“ im Aa-Fenster ist weg, der Leser schreibt digi.thema nicht mehr und schickt der App kein {digiThema}).
  // In der App (lesen.html) folgt er dem Schalter der App: {digiThema} per Nachricht, digiLernen.thema, sonst digi.thema der
  // App (gleicher Ursprung, Ereignis storage/digi-thema). Sonst die Umgebung: nbUmgebung().
  var TK = 'digi.thema', thMsg = '';
  function thStored() { if (!HULL) return ''; var v = gload(TK, ''); return v === 'dark' || v === 'light' ? v : ''; }
  // >>> umgebung — 29.11.2026 (Sase 04:48): HELL UND DUNKEL FOLGEN IMMER DER UMGEBUNG, das Notebook hat keinen eigenen
  // Schalter. Derselbe Text steht in 02-loading.js, 15-rail-theme.js und 20-reader.js (tests/regress/kein_schalter.py
  // vergleicht ihn und prüft ihn an nachgebauten Seiten). Reihenfolge: (1) JupyterLab, JupyterLite, Notebook 7:
  // body[data-jp-theme-light]; (2) VS Code: body.vscode-dark/-light/-high-contrast(-light), sonst die Farbe
  // --vscode-editor-background; (3) Colab: html[theme=dark|light], sonst die Farbe --colab-primary-surface-color
  // (Colab nicht echt gemessen); (4) prefers-color-scheme. Gelesen wird das eigene Dokument, dann das der Elternseite
  // (wo der Browser es erlaubt: Ausgabe-iframes in JupyterLab).
  function nbUmgebung(W) {
    var docs = [W.document], i, b, a, c, h;
    try { if (W.parent && W.parent !== W && W.parent.document) docs.push(W.parent.document); } catch (e) {}
    function hellDunkel(d, name) {
      var v = '', m, x;
      try { v = W.getComputedStyle(d.documentElement).getPropertyValue(name).trim(); } catch (e) {}
      m = /^#([0-9a-f]{6})$/i.exec(v) || /^#([0-9a-f]{3})$/i.exec(v);
      if (!m) return '';
      x = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1];
      return 0.2126 * parseInt(x.slice(0, 2), 16) + 0.7152 * parseInt(x.slice(2, 4), 16) + 0.0722 * parseInt(x.slice(4, 6), 16) < 128 ? 'dark' : 'light';
    }
    for (i = 0; i < docs.length; i++) {
      b = docs[i].body; a = b && b.getAttribute('data-jp-theme-light');
      if (a === 'true') return 'light';
      if (a === 'false') return 'dark';
    }
    for (i = 0; i < docs.length; i++) {
      c = (docs[i].body && docs[i].body.className) || '';
      if (typeof c !== 'string') c = '';
      if (/\bvscode-(high-contrast-light|light)\b/.test(c)) return 'light';
      if (/\bvscode-(dark|high-contrast)\b/.test(c)) return 'dark';
      h = hellDunkel(docs[i], '--vscode-editor-background'); if (h) return h;
    }
    for (i = 0; i < docs.length; i++) {
      h = docs[i].documentElement.getAttribute('theme');
      if (h === 'dark' || h === 'light') return h;
      h = hellDunkel(docs[i], '--colab-primary-surface-color'); if (h) return h;
    }
    try { return W.matchMedia && W.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; } catch (e) { return 'light'; }
  }
  // <<< umgebung
  function hostTheme() {     // nur noch für data-nbrw-host (Regeln für VS Code in 15-reader.css)
    var c = (D.body && D.body.className) || '';
    if (/\bvscode-/.test(c)) return 'vscode';
    try { return W.getComputedStyle(D.documentElement).getPropertyValue('--vscode-editor-background').trim() ? 'vscode' : ''; } catch (e) { return ''; }
  }
  function thNow() { return thMsg || thStored() || nbUmgebung(W); }     // die App (Nachricht, dann ihr digi.thema), sonst die Umgebung
  function paint() {
    var t = thNow(), alt = wrap.getAttribute('data-nbrw-theme');
    if (alt === t) return;
    wrap.setAttribute('data-nbrw-theme', t);
    if (hostTheme()) wrap.setAttribute('data-nbrw-host', 'vscode'); else wrap.removeAttribute('data-nbrw-host');
    if (HULL) D.documentElement.setAttribute('data-theme', t);
    if (alt && alt !== t) { W.clearTimeout(abbT); abbT = W.setTimeout(function () { ABB.forEach(function (A) { if (A.svg) { A.w0 = 0; } }); abbAlle(); }, 30); }
  }
  function setLang(x, merken) {
    if (x !== 'de' && x !== 'en') return;
    if (HULL && merken && x !== lgDoc) {
      // lesen.html: die Fassung der Sprache laden (Formeln, Zahlen und Rückmeldungen des Kernels stehen nur in ihr)
      save('lang', x); save('ort', JSON.stringify(ORT || {}));
      try { var u = new W.URL(W.location.href); u.searchParams.set('lang', x); W.location.replace(u.href); return; } catch (e) {}
    }
    lg = x; de = x === 'de'; if (merken) save('lang', x);
    wrap.setAttribute('data-nbrw-lang', x); wrap.setAttribute('lang', x); root.setAttribute('lang', x);
    // Wörter des Lesers neu, der Inhalt schaltet über [data-nbrw-l] (CSS)
    KS.forEach(function (kc) { kc.titel = kc.seite.titel = kopfText(kc.det); kc.seite.el.querySelector('h1').textContent = kc.titel; kc.ende.__sig = ''; });
    IDX = null;
    tasks.forEach(function (t) { if (t.rueck && !t.rueck.hidden && stOf(t) !== 'solved') t.rueck.hidden = true; });
    gate(); malKopf(); malToc();
  }
  W.addEventListener('storage', function (e) { if (e.key === TK || e.key === null) { thMsg = ''; paint(); } });
  W.addEventListener('digi-thema', function () { thMsg = ''; paint(); });
  try { var mq = W.matchMedia('(prefers-color-scheme: dark)'); (mq.addEventListener ? mq.addEventListener.bind(mq, 'change') : mq.addListener.bind(mq))(function () { paint(); }); } catch (e) {}
  // Wechsel zur Laufzeit: das Theme der Umgebung am eigenen Dokument und an der Elternseite (JupyterLab: Ausgabe-iframe)
  [D, (function () { try { return W.parent && W.parent !== W ? W.parent.document : null; } catch (e) { return null; } })()].forEach(function (d) {
    try {
      if (!d) return;
      var mo = new W.MutationObserver(function () { paint(); });
      if (d.body) mo.observe(d.body, { attributes: true, attributeFilter: ['class', 'data-jp-theme-light'] });
      mo.observe(d.documentElement, { attributes: true, attributeFilter: ['theme', 'style', 'class'] });
    } catch (e) {}
  });

  // ---------------------------------------------------------------- Fortschritt zur App (R2-Schnittstelle + versuche/zeit/fehler)
  var fpLast = null, fpT = 0, FPZ = 'fortschritt.zeit';
  function fpZeit() { try { return JSON.parse(load(FPZ, '{}')) || {}; } catch (e) { return {}; } }
  function fpRead() {
    var out = {}, re = /^(task|code|hint|dset)\.(.+)$/, rz = /^zahl\.(task|code)\.(.+)$/, rg = /^gelesen\.k([1-9][0-9]{0,2})$/;
    try {
      for (var i = 0; i < W.localStorage.length; i++) {
        var k = W.localStorage.key(i); if (!k || k.indexOf(K + '.') !== 0) continue;
        var kk = k.slice(K.length + 1), v = W.localStorage.getItem(k), m = re.exec(kk), z = rz.exec(kk), g = rg.exec(kk);
        if (g) { if (v === '1') out['lesen.k' + g[1]] = { status: 'gelesen' }; }   // R9: „gelesen“ je Kapitel (Protokoll: lesen.k<n>)
        else if (m) {
          var a = (m[1] === 'code' ? 'code.' : 'task.') + m[2], o = out[a] || (out[a] = {});
          if (m[1] === 'task' || m[1] === 'code') o.status = v; else if (m[1] === 'hint') o.hinweise = parseInt(v, 10) || 0; else o.stufe = v;
        } else if (z) {
          var b = z[1] + '.' + z[2], q = null; try { q = JSON.parse(v); } catch (e) {}
          if (q && typeof q === 'object') { var o2 = out[b] || (out[b] = {}); if (q.versuche > 0) o2.versuche = Math.floor(q.versuche); if (q.zeit > 0) o2.zeit = Math.floor(q.zeit); if (q.fehler) o2.fehler = String(q.fehler).slice(0, 80); }
        }
      }
    } catch (e) {}
    Object.keys(out).forEach(function (a) { if (!out[a].status && !out[a].hinweise && !out[a].stufe && !out[a].versuche) delete out[a]; });
    return out;
  }
  function fpSend(stand, voll) {
    if (GAST || !APPO || (!Object.keys(stand).length && !voll)) return;
    anApp({ digiFortschritt: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', stand: stand, voll: !!voll,
      gesamt: tasks.filter(function (t) { return (t.kind === 'calc' && ST.rechnen) || (t.kind === 'code' && ST.code); }).length } });
  }
  function fpDiff() {
    fpT = 0; if (!fpLast) return;
    var now0 = fpRead(), z = fpZeit(), t = now(), d = {}, n = 0;
    Object.keys(now0).concat(Object.keys(fpLast)).forEach(function (a) {
      if (d[a] !== undefined) return;
      var x = now0[a] ? JSON.stringify(now0[a]) : null, y = fpLast[a] ? JSON.stringify(fpLast[a]) : null;
      if (x === y) return;
      z[a] = t; d[a] = { stand: now0[a] || null, geaendert: t }; n++;
    });
    fpLast = now0;
    if (n) { try { W.localStorage.setItem(K + '.' + FPZ, JSON.stringify(z)); } catch (e) {} fpSend(d, false); }
  }
  function fpSoon() { if (fpLast && !fpT) fpT = W.setTimeout(fpDiff, 250); }
  function fpVoll() { if (!fpLast) return; var z = fpZeit(), d = {}; Object.keys(fpLast).forEach(function (a) { d[a] = { stand: fpLast[a], geaendert: z[a] || 1 }; }); fpSend(d, true); }
  function fpSetzen(q) {
    var z2 = fpZeit(), n = 0, STS = { open: 1, wrong: 1, skipped: 1, solved: 1 };
    var lesenNeu = 0;
    Object.keys(q.stand).forEach(function (a) {
      var lg = /^lesen\.k([1-9][0-9]{0,2})$/.exec(a), it0 = q.stand[a];   // R9: „gelesen“ aus dem Konto (anderes Gerät)
      if (lg) {
        if (!it0 || typeof it0 !== 'object' || typeof it0.geaendert !== 'number' || !(it0.geaendert > (z2[a] || 0))) return;
        if (it0.stand && it0.stand.status === 'gelesen') { try { W.localStorage.setItem(K + '.gelesen.k' + lg[1], '1'); } catch (x) {} }
        else if (it0.stand === null) { try { W.localStorage.removeItem(K + '.gelesen.k' + lg[1]); } catch (x) {} }
        else return;
        z2[a] = it0.geaendert; n++; lesenNeu++; return;
      }
      var m = /^(task|code)\.([A-Za-z0-9_.:-]{1,119})$/.exec(a), it = q.stand[a];
      if (!m || !it || typeof it !== 'object' || typeof it.geaendert !== 'number') return;
      if (!(it.geaendert > (z2[a] || 0))) return;
      var st = it.stand, key = m[2], rm = function (k) { try { W.localStorage.removeItem(K + '.' + k); } catch (x) {} }, put = function (k, v) { try { W.localStorage.setItem(K + '.' + k, String(v)); } catch (x) {} };
      if (st === null || typeof st !== 'object') { rm(a); rm('zahl.' + a); if (m[1] === 'task') { rm('hint.' + key); rm('dset.' + key); rm('eingabe.' + key); } }
      else {
        if (STS[st.status] && st.status !== 'open') put(a, st.status); else rm(a);
        if (m[1] === 'task' && typeof st.hinweise === 'number' && st.hinweise > 0) put('hint.' + key, Math.floor(st.hinweise));
        if (m[1] === 'task' && LV.indexOf(st.stufe) >= 0) put('dset.' + key, st.stufe);
        var zz = {}; if (st.versuche > 0) zz.versuche = Math.floor(st.versuche); if (st.zeit > 0) zz.zeit = Math.floor(st.zeit); if (typeof st.fehler === 'string') zz.fehler = st.fehler.slice(0, 80);
        if (Object.keys(zz).length) put('zahl.' + a, JSON.stringify(zz));
      }
      z2[a] = it.geaendert; n++;
    });
    if (!n) return;
    try { W.localStorage.setItem(K + '.' + FPZ, JSON.stringify(z2)); } catch (x) {}
    tasks.forEach(function (t) { t.hint = Math.max(0, parseInt(load('hint.' + t.key, '0'), 10) || 0); });
    gate(); if (lesenNeu) { try { malToc(); } catch (x) {} }
    var still = function () { if (fpT) { W.clearTimeout(fpT); fpT = 0; } fpLast = fpRead(); };
    still(); W.setTimeout(still, 0);
  }

  // ---------------------------------------------------------------- Fortschrittscode (wie Lab: progress_code, gleicher Schlüssel)
  var PCKEY = 'digichemjn/progress-code/2026-09', PCS = { open: 'o', locked: 'o', solved: 'd', skipped: 's', wrong: 'f' }, PCB = { o: '', d: 'solved', s: 'skipped', f: 'wrong' };
  function pcOrder() { var o = DAT && DAT.gating && W.Array.isArray(DAT.gating.order) ? DAT.gating.order.slice() : []; if (!o.length) tasks.forEach(function (t) { if (t.key && o.indexOf(t.key) < 0) o.push(t.key); }); return o; }
  function pcTag(body) {
    if (!(W.crypto && W.crypto.subtle && W.TextEncoder)) return W.Promise.reject(new Error('insec'));
    var E = new W.TextEncoder(), C = W.crypto.subtle;
    return C.importKey('raw', E.encode(PCKEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']).then(function (k) { return C.sign('HMAC', k, E.encode(body)); })
      .then(function (s) { var u = new W.Uint8Array(s), h = ''; for (var i = 0; i < 4; i++) h += (u[i] < 16 ? '0' : '') + u[i].toString(16); return h; });
  }
  function b64u(s) { var u = new W.TextEncoder().encode(s), b = ''; for (var i = 0; i < u.length; i++) b += String.fromCharCode(u[i]); return W.btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function unb64u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); var r = W.atob(s + '==='.slice((s.length + 3) % 4)), u = new W.Uint8Array(r.length); for (var i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new W.TextDecoder('utf-8', { fatal: true }).decode(u); }
  function pcCode() {
    var o = pcOrder();      // Stufe 9i: der vierte Teil (Genauigkeit je Aufgabe) ist fest „s“ — gleich lang wie bisher, ältere Leser lesen ihn
    var body = (ID || 'nb') + '|' + o.map(function (k) { return PCS[stKey('calc', k)] || 'o'; }).join('') + '|' + o.map(function (k) { return PCS[stKey('code', k)] || 'o'; }).join('') + '|' + o.map(function () { return 's'; }).join('');
    return pcTag(body).then(function (tg) { return b64u(body + '|' + tg); });
  }
  function pcApply(code) {
    var raw = String(code || '').replace(/\s+/g, ''), body, tag, p;
    try { var sg = unb64u(raw), cut = sg.lastIndexOf('|'); body = sg.slice(0, cut); tag = sg.slice(cut + 1); p = body.split('|'); if (cut < 0 || p.length < 3) throw 0; }
    catch (e) { return W.Promise.resolve([false, w('cBad')]); }
    return pcTag(body).then(function (tg) {
      if (tg !== tag) return [false, w('cTag')];
      if (p[0] !== (ID || 'nb')) return [false, f('cOther', JSON.stringify(p[0]))];
      var o = pcOrder(), a = p[1], c = p[2];      // Stufe 9i: p[3] (Genauigkeit) wird nicht mehr gelesen; alte Codes bleiben gültig
      if (a.length !== o.length || c.length !== o.length) return [false, f('cLen', a.length, o.length)];
      if (/[^odsf]/.test(a + c)) return [false, w('cBad')];
      o.forEach(function (k, n) {
        [['task.', a.charAt(n)], ['code.', c.charAt(n)]].forEach(function (q) { if (PCB[q[1]]) save(q[0] + k, PCB[q[1]]); else del(q[0] + k); });
        if (!PCB[a.charAt(n)]) del('dset.' + k);
      });
      gate(); fpDiff();
      return [true, f('cOk', o.length)];
    }, function () { return [false, w('cInsec')]; });
  }
  function zuruecksetzen() {
    var ks = [];
    try { for (var i = 0; i < W.localStorage.length; i++) { var k = W.localStorage.key(i); if (k && k.indexOf(K + '.') === 0 && /\.(task|code|hint|dset|zahl|eingabe|src|notiz|gelesen)\./.test(k.slice(K.length))) ks.push(k); } } catch (e) {}   // R7: gelesen.<seite> mit
    ks.forEach(function (k) { try { W.localStorage.removeItem(k); } catch (e) {} });
    del('ort');
    tasks.forEach(function (t) {
      t.hint = 0; t.hintAuf = false; t.sol = false; if (t.rueck) t.rueck.hidden = true; t.fb.textContent = '';
      if (t.felder) t.felder.forEach(function (fd) { fd.inp.value = ''; fd.fm.textContent = ''; fd.inp.classList.remove('l-ok'); fd.inp.removeAttribute('aria-invalid'); });
      [].forEach.call(t.el.querySelectorAll('input[type=radio]'), function (x) { x.checked = false; });
      if (t.kind === 'code') { t.ta.value = t.stub; t.draw(); t.aus.hidden = true; }
    });
    KS.forEach(function (kc) { kc.ende.__sig = ''; });
    gate(); fpSoon();
  }

  // ---------------------------------------------------------------- Nachrichten der App
  W.addEventListener('message', function (e) {
    var d = e && e.data; if (!d || typeof d !== 'object') return;
    if (!vonApp(e)) return;          // nur Elternfenster aus App- oder eigener Herkunft
    if (d.digiThema === 'dark' || d.digiThema === 'light') { thMsg = d.digiThema; paint(); }
    if (d.digiSprache === 'de' || d.digiSprache === 'en') { if (d.digiSprache !== lg) setLang(d.digiSprache, false); }
    if ('digiStift' in d) STIFT = !!d.digiStift;
    // 10.12.2026 (Sase, Runde 6, Werkstatt N): die App zeigt beim Lesen ihren eigenen Kopf (wie auf dem Schreibtisch); der Leser blendet
    // seinen Kopf aus und bestätigt mit {digiKopfAppOk} (erst dann lässt die App ihren Kopf stehen). Die Knöpfe Suchen, Inhalt, Aa im Kopf
    // der App kommen als {digiLeserOeffne}: Inhalt klappt das Verzeichnis links ein/aus, wenn es zu sehen ist, sonst das Blatt.
    // Runde 10 (Werkstatt A, stufe5-app): {unten:false} = am Handy zeigt die App ihre eigene Leiste unten, der Leser keine;
    // {zurueck:'schreibtisch'} = oben im Inhalt „‹ Schreibtisch“, ein Klick schickt {digiZurueck:'schreibtisch'}
    if (d.digiKopfApp === true) {
      wrap.classList.add('l-appkopf'); if (d.unten === false) wrap.classList.add('l-ohne-unten');
      if (d.zurueck === 'schreibtisch' && !ZUSCHREIB) { ZUSCHREIB = true; malToc(); }
      anApp({ digiKopfAppOk: true });
    }
    if (d.digiLeserZu === true) { inhaltPanel(false, true); schliesse(); }     // Runde 11: die App schließt Panel und Blatt (z. B. Zurück-Taste)
    if (d.digiLeserOeffne === 'suche') oeffne('suche');     // Stufe 7: nur noch die Suche ('inhalt' macht der Griff im Leser, 'aa' gibt es nicht)
    if (AUSW && 'digiVorschlagAn' in d) { AUSW.setze(d.digiVorschlagAn === true); malKopf(); }     // Stufe 3: nur mit Konto (die App weiß es)
    // Runde 5 (29.11.2026): der Stift der App startet die Auswahl (wie der eigene Knopf), nur nach {digiVorschlagAn: true}
    if (AUSW && d.digiVorschlagStart && AUSW.an()) AUSW.start({ hinweis: !(typeof d.digiVorschlagStart === 'object' && d.digiVorschlagStart.hinweis === false),
      zurueck: typeof d.digiVorschlagStart === 'object' && d.digiVorschlagStart.zurueck === true });   // R28 C: Weg „zurück“ = die Stelle geht an das Ideen-Fenster der App
    if (AUSW && d.digiVorschlagEnde && AUSW.aktiv()) AUSW.ende();     // R28 C: die App beendet das Zeigen (Fenster zu, Stift)   // Runde 6: {hinweis: false} = die App zeigt ihren eigenen
    if (AUSW && d.digiVorschlagOk) AUSW.antwort(true);
    if (AUSW && d.digiVorschlagFehler) AUSW.antwort(false, typeof d.digiVorschlagFehler === 'object' ? d.digiVorschlagFehler.grund : '');
    if (d.digiLernen && typeof d.digiLernen === 'object') {
      var L0 = d.digiLernen, war = ST.app;
      ST.app = true; ZURUECK = true;
      gastSetzen(L0.konto === false);      // Stufe 9e: fehlt konto (ältere Webseite) = mit Konto
      uebernehme(L0, true);
      if (AUSW && 'vorschlag' in L0) { AUSW.setze(L0.vorschlag === true); malKopf(); }
      if (L0.thema === 'dark' || L0.thema === 'light') { thMsg = L0.thema; paint(); }
      if (L0.sprache === 'de' || L0.sprache === 'en') { if (L0.sprache !== lg) setLang(L0.sprache, false); }
      einstellungenNeu(); malKopf(); if (OFFEN === 'aa') aaNeu();
      if (!war) malToc();
    }
    if (d.digiSprung && typeof d.digiSprung === 'object') {
      var j = d.digiSprung, k = parseInt(j.kapitel, 10), ab = /^(text|abbildung|uebung|code|ende)$/.test(j.abschnitt) ? j.abschnitt : null;
      var sid = typeof j.seite === 'string' && SB[j.seite] ? j.seite : k >= 1 && k <= N ? 'k' + k : null;
      if (sid) geh(sid, ab, { fokus: false, still: true });
    }
    if (d.digiFortschrittSetzen && typeof d.digiFortschrittSetzen === 'object') {
      var q = d.digiFortschrittSetzen; if (q.nb === ID && q.stand && typeof q.stand === 'object') fpSetzen(q);
    }
  });
  // Nadeln (Zentrale „Bearbeiten“): Klick-Ort melden, nur wenn die App den Stift einschaltet (wie der Stand-in-Leser)
  var STIFT = false;
  D.addEventListener('pointerup', function (ev) {
    if (!STIFT || !APPO || (ev.target.closest && ev.target.closest('button,a,input,textarea,label'))) return;
    var t = ev.target.closest && ev.target.closest('[data-abschnitt]');
    anApp({ digiOrt: { fx: ev.clientX / (W.innerWidth || 1), fy: ev.clientY / (W.innerHeight || 1), zelle: null, abschnitt: (AKT ? AKT.titel : '') + (t ? ' · ' + t.getAttribute('data-abschnitt') : ''), was: (ev.target.textContent || '').trim().slice(0, 40), kapitel: AKT && AKT.kap ? AKT.kap.nr : null } });
  }, true);

  // ---------------------------------------------------------------- Klicks im Text, Tasten
  wrap.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a');
    var g = e.target.closest && e.target.closest('.l-glos');
    if (g) { e.preventDefault(); glossarZeigen(g); return; }
    if (a && a.classList.contains('l-zitat')) { e.preventDefault(); zitatZeigen(a); return; }
    if (a && a.classList.contains('nbr-nbjump')) {
      e.preventDefault();
      var tg = a.getAttribute('data-target') || (a.getAttribute('href') || '').replace(/^#/, ''), el = wrap.querySelector('[id="nbr-' + tg.replace(/^nbr-/, '') + '"]') || wrap.querySelector('[id="' + tg + '"]');
      var m = /ch(\d+)__/.exec(tg);
      if (m && SB['k' + m[1]]) geh('k' + m[1], null, { fokus: true });
      else if (el) zuAbschnitt(el.id, true);
      return;
    }
    if (a && /^#nbr-/.test(a.getAttribute('href') || '')) { e.preventDefault(); var el2 = wrap.querySelector('[id="' + a.getAttribute('href').slice(1) + '"]'); if (el2) { var s2 = el2.closest('.l-seite'); if (s2) geh(s2.getAttribute('data-seite')); W.requestAnimationFrame(function () { zuEl(el2, true); }); } }
    if (a && a.getAttribute('href') && /^https?:/.test(a.getAttribute('href'))) { a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener noreferrer'); }
  });
  wrap.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (inhaltAuf()) { e.preventDefault(); inhaltPanel(false); return; } if (OFFEN) { e.preventDefault(); schliesse(); return; } }
    var t = e.target, tip = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable);
    if (tip || e.altKey || e.ctrlKey || e.metaKey || OFFEN) return;
    if (e.key === '/') { e.preventDefault(); oeffne('suche'); return; }
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && !(t && t.type === 'range') && AKT) {
      var i = SEITEN.indexOf(AKT), j = e.key === 'ArrowRight' ? i + 1 : i - 1, s = SEITEN[j];
      if (s && (!s.kap || kapOffen(s.kap.i))) { e.preventDefault(); geh(s.id, null, { fokus: true }); }
    }
  });
  if (HULL) D.addEventListener('keydown', function (e) { if (e.target === D.body && !e.defaultPrevented) { var ev = new W.KeyboardEvent('keydown', { key: e.key, bubbles: true, altKey: e.altKey, ctrlKey: e.ctrlKey, metaKey: e.metaKey }); if (e.key === '/' || e.key === 'Escape' || e.key === 'ArrowLeft' || e.key === 'ArrowRight') { main.dispatchEvent(ev); if (e.key === '/') e.preventDefault(); } } });

  // ---------------------------------------------------------------- Start: dort öffnen, wo man aufgehört hat
  ABB.forEach(function (A) { if (A.sl) regler(A); });
  uebenSichtbar(); paint(); malKopf();
  if (einfPlatz) {
    einfPlatz.appendChild(btn('l-knopf l-haupt', esc(w('losGehts')) + ic('rechts', 'l-k'), function () { geh('k1', null, { fokus: true }); }));
  }
  gate();
  fpLast = fpRead();
  var startSeite = null, startAb = null;
  (function () {
    var h = (W.location.hash || '').replace(/^#/, ''), m = /^(k\d+|fazit|quellen|einf)(?:-(text|abbildung|uebung|code|ende))?$/.exec(h);
    if (HULL && m && SB[m[1]] && m[1] !== 'einf') { startSeite = m[1]; startAb = m[2] || null; return; }
    // Runde 10 (Sase 11.12.): der Leser startet im Kapitel; „Über dieses Notebook“ bleibt im Inhalt, ist aber nie die Seite beim Öffnen
    if (ORT && ORT.seite && SB[ORT.seite] && ORT.seite !== 'einf') { startSeite = ORT.seite; startAb = ORT.abschnitt || null; return; }
    startSeite = KS.length ? 'k1' : SEITEN[0] && SEITEN[0].id;
  })();
  // Runde 6 (29.11.2026): ohne Silbentrennung brach der Browser Seitenangaben der Quellen nach dem Strich um („54–“ / „59.“);
  // ein unsichtbarer Wortverbinder (U+2060) hinter dem Strich zwischen zwei Ziffern hält sie zusammen
  [].forEach.call(wrap.querySelectorAll('.l-quelle, [id*="-ref"], [id^="nbr-ref"]'), function (q) {
    var tw = D.createTreeWalker(q, 4, null), n;
    while ((n = tw.nextNode())) if (/\d[\u2013\u2014-]\d/.test(n.nodeValue)) n.nodeValue = n.nodeValue.replace(/(\d[\u2013\u2014-])(?=\d)/g, '$1\u2060');
  });
  // ---------------------------------------------------------------- Runde 12 (12.12.2026, Sase): ruhiges Seitenende, knappe Seiten
  // 6. Sprung am Seitenende (Firefox, Handy): (a) Höhen im Fluss hängen an --l-vh in ganzen Pixeln, nicht an 100vh/100dvh (Bruchteile,
  //    Handy-Leisten). Neu gesetzt bei anderer Breite; bei anderer Höhe am PC sofort (höchstens alle 0,5 s), mit Touch erst ab 100 px.
  //    (b) Der Halter am Ende von main: wird die Seite unter dem Lesenden kürzer oder das Fenster höher, wächst er um genau so viel, dass
  //    die Rollposition bleibt (sonst klemmt der Browser sie, die Seite springt). Er schrumpft nur um den Teil, der unter dem Fenster liegt
  //    — das ändert die Rollposition nie. Keine Nachricht an die App, keine Höhe nach Inhalt (die App gibt dem Rahmen eine feste Größe).
  // 2. Knappe Seiten (bis 240 px über dem Fenster) rücken zusammen (data-l-dicht 1|2, 19-leser3o.css) — nur wenn es dann passt.
  //    Geprüft nur beim Seitenwechsel, bei anderer Breite/--l-vh und nach den Schriften, nie beim Rollen: keine Schleife.
  main.appendChild(halter);
  var VH = 0, VB = 0, vhZeit = 0, vhT = 0, HH = 0, TL = 0, DICHT_MAX = 240, PROT = HULL && gload('digi.lesen.protokoll', '') === '1', protEl = null, protN = { roll: 0, hoehe: 0, halter: 0, klemm: 0, vh: 0, dicht: 0 };
  function grob() { try { return W.matchMedia('(pointer: coarse)').matches; } catch (e) { return false; } }
  function dokEl() { return D.documentElement; }
  function vhSetzen(warum) {
    if (!HULL) return false;
    var h = Math.floor(dokEl().clientHeight || W.innerHeight || 0), b = Math.floor(dokEl().clientWidth || W.innerWidth || 0), t = now();
    if (!h) return false;
    var anders = b !== VB, dh = Math.abs(h - VH);
    if (VH && !anders && (dh === 0 || (grob() ? dh < 100 : t - vhZeit < 500))) { if (!grob() && dh) { W.clearTimeout(vhT); vhT = W.setTimeout(function () { vhSetzen('nach'); }, 520); } return false; }
    VH = h; VB = b; vhZeit = t; wrap.style.setProperty('--l-vh', h + 'px'); protN.vh++; prot('vh ' + h + ' (' + warum + ')');
    return true;
  }
  function halterSetzen(hh) { hh = Math.max(0, Math.round(hh)); if (hh === HH) return; HH = hh; halter.style.height = hh ? hh + 'px' : ''; protN.halter++; }
  function ruheNeu() { halterSetzen(0); TL = 0; }
  function maxRoll() { return SC ? SC.scrollHeight - SC.clientHeight : dokEl().scrollHeight - dokEl().clientHeight; }
  function ruheNachLayout() {          // nach jeder Größenänderung (Inhalt oder Fenster): Klemmen verhindern
    var m = maxRoll(), y = scrollTop();
    if (TL > m + 0.5) {
      halterSetzen(HH + (TL - m)); protN.klemm++;
      if (Math.abs(scrollTop() - TL) > 0.5) scrollTo(TL, false);
      prot('gehalten ' + Math.round(TL) + ' (Halter ' + HH + ')');
    } else { TL = y; if (HH) halterKuerzen(); }
  }
  function halterKuerzen() {           // nur der Teil unter dem Fenster geht weg (die Rollposition bleibt)
    var r = halter.getBoundingClientRect(), un = SC ? SC.getBoundingClientRect().bottom : (W.innerHeight || dokEl().clientHeight);
    var sicht = Math.max(0, Math.min(HH, un - r.top));
    if (sicht < HH) halterSetzen(sicht);
  }
  function ruheNachRollen() {          // der Teil des Halters unter dem Fenster geht weg (die Rollposition bleibt)
    TL = scrollTop(); protN.roll++;
    if (HH) halterKuerzen();
  }
  function dichtPruefen(warum) {
    if (!AKT) return;
    var hh = HH; halterSetzen(0);
    var vor = wrap.getAttribute('data-l-dicht') || '', u = function () { return Math.round(maxRoll()); }, stufe = '';
    wrap.removeAttribute('data-l-dicht');
    var ueber = u();
    if (ueber > 0 && ueber <= DICHT_MAX) {
      wrap.setAttribute('data-l-dicht', '1'); if (u() > 0) { wrap.setAttribute('data-l-dicht', '2'); if (u() > 0) wrap.removeAttribute('data-l-dicht'); else stufe = '2'; } else stufe = '1';
    }
    if (hh) halterSetzen(hh);
    if (stufe !== vor) { protN.dicht++; prot('dicht ' + (stufe || '0') + ' (' + warum + ', vorher ' + ueber + ' px)'); }
  }
  function pw(x) { var m = w('protW'); return (m && m[x]) || x; }
  function prot(t) {
    if (!PROT) return;
    t = String(t).replace(/[A-Za-zÄÖÜäöüß]+/g, pw);
    if (!protEl) { protEl = mk('div', 'l-protokoll'); protEl.setAttribute('aria-hidden', 'true'); wrap.appendChild(protEl); protEl.__z = []; }
    protEl.__z.unshift(new Date().toISOString().slice(14, 22) + ' ' + t); protEl.__z.length = Math.min(protEl.__z.length, 6);
    protEl.textContent = f('protKopf', protN.roll, protN.hoehe, protN.klemm, protN.vh, protN.dicht) +
      '\n' + f('protZeile', Math.round(scrollTop()), Math.round(maxRoll()), dokEl().clientHeight, HH) + '\n' + protEl.__z.join('\n');
  }
  if (HULL) {
    vhSetzen('start');
    var ruheRO = W.ResizeObserver ? new W.ResizeObserver(function () { protN.hoehe++; ruheNachLayout(); prot('Größe'); }) : null;
    if (ruheRO) ruheRO.observe(main);
    W.addEventListener('resize', function () { var b = Math.floor(dokEl().clientWidth || 0), neuB = b !== VB; if (vhSetzen('Fenster') || neuB) dichtPruefen('Fenster'); ruheNachLayout(); }, { passive: true });
    W.addEventListener('scroll', function () { ruheNachRollen(); if (PROT) prot('rollt'); }, { passive: true });
    try { if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { dichtPruefen('Schriften'); }); } catch (e) {}
  }
  // Stufe 9e: Neuladen — gleiche Seite wie zuletzt, dazu ungefähr die gleiche Rollhöhe; spätes Layout (Schriften, Abbildungen) holt sie nach
  if (ORT && ORT.seite === startSeite && typeof ORT.y === 'number' && ORT.y > 0) HOLEN = { seite: startSeite, y: ORT.y };
  geh(startSeite, startAb && startAb !== 'text' ? startAb : null, HOLEN ? { still: true, y: HOLEN.y } : { still: true });
  if (HOLEN) {
    var holT = [150, 500, 1200, 2500].map(function (ms) { return W.setTimeout(function () {
      if (!HOLEN || NUTZER || !AKT || AKT.id !== HOLEN.seite) return;
      if (Math.abs(scrollTop() - HOLEN.y) > 4) scrollTo(HOLEN.y, false);
      if (ms === 2500) { HOLEN = null; ortMerken(false); }
    }, ms); });
    try { if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { if (HOLEN && !NUTZER && AKT && AKT.id === HOLEN.seite) scrollTo(HOLEN.y, false); }); } catch (e) {}
  }
  // Stufe 9e: den ganzen Stand erst schicken, wenn klar ist, dass ein Konto da ist (sonst kommt er mit {digiLernen}, einstellungenNeu)
  if (APPO) { if (APPL && APPL.konto === true) fpVoll(); anApp({ digiBereit: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', kapitel: N, protokoll: 1 } }); }
  // Runde 5 (29.11.2026): in der App meldet der Leser, dass er {digiVorschlagStart} versteht — die App zeigt dann ihren Stift
  // auch im Lesemodus, und der eigene Knopf „Vorschlag machen“ im Kopf entfällt (ein Vorschlagsweg). Ohne App (Download, Lab,
  // IDE) gibt es weder Meldung noch Knopf: dort kommt nie {digiVorschlagAn: true}, es gibt keinen Server.
  if (APPO && AUSW) { anApp({ digiVorschlagStartOk: true, zurueck: true }); STARTOK = true; malKopf(); }   // R28 C: kennt den Weg „zurück“

  wrap.setAttribute('data-bereit', '1');

  // Lab später doch da (ein Frontend, das unsere Widgets spät zeichnet): der Leser tritt zurück
  function back() {
    if (!wrap.parentNode || !hosted()) return;
    wrap.parentNode.removeChild(wrap); root.style.removeProperty('display'); root.removeAttribute('data-nbrw');
  }
  [1500, 4000].forEach(function (t) { W.setTimeout(back, t); });
  var api = {
    v: V, id: ID, root: root, wrap: wrap, geh: geh, seite: function () { return AKT && AKT.id; }, einstellungen: function () { return JSON.parse(JSON.stringify(ST)); },
    lang: function () { return lg; }, oeffne: oeffne, schliesse: schliesse,
    gate: gate, kapOffen: kapOffen, tasks: function () { return tasks.map(function (t) { return { kind: t.kind, key: t.key, kap: t.kap + 1, st: t.el.getAttribute('data-st') }; }); },
    abb: function () { return ABB.length; }, ort: function () { return ORT; },
    tafel: function (figId) {     // Stufe 3 (Tests): Zustand einer Tafel und wo ihre Griffe liegen
      var A = ABB.filter(function (a) { return a.fig && a.fig.id === figId && a.sl; })[0];
      if (!A || !A.tafel) return null;
      return { plan: A.tT.p, v: JSON.parse(JSON.stringify(A.tv)), ms: A.tafel.ms, griffe: A.tafel.griffe.map(function (g, j) { return A.tafel.griffOrt(j); }) };
    },
    tafelSetze: function (figId, v) { var A = ABB.filter(function (a) { return a.fig && a.fig.id === figId; })[0]; if (A && A.tafel) tafelSetze(A, v, false); return !!(A && A.tafel); },
    auswahl: function () { return AUSW ? { an: AUSW.an(), aktiv: AUSW.aktiv(), letzter: null } : null; },
    baustein: function (el) { return AUSW && el ? AUSW.baustein(el) : null; },      // Runde 5 (Tests): {key, name} suche: function (q) { var d = mk('div'); suche(q, d); return d.querySelectorAll('button').length; }
  };
  try { (W.__nbReaders = W.__nbReaders || {})[ID] = api; } catch (e) {}
  W.__nbReader = api;
})();
