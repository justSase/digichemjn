# DigiChemJN

Interaktive Lehr-Notebooks (Open Educational Resources) der Fakultät für Chemie und Pharmazie, Universität Freiburg.
Inhalte unter **CC BY-SA 4.0** (laut Antrag); Lizenz für den Code: noch offen.

Dieses Repo ist die **Quelle**: Kapiteldateien, Toolkit, Bau und Tests. Fertige Notebooks (`.ipynb`) und die Pakete für die digi App
(`dist/`) entstehen beim Bauen und kommen als **Release** dazu, nicht in den Baum.

## Bauen

    python3 -m pip install -r repo/requirements-build.txt   # matplotlib 3.10 (sonst anderer Build)
    python3 toolkit/build/notebook.py vorlage     # ein Notebook (id = Ordner in notebooks/)
    sh build_all.sh                               # alle Notebooks

Jeder Bau schreibt die `.ipynb` nach `notebooks/<id>/` und `dist/` (Hülle + Inhaltspaket, siehe `toolkit/paket.py`).

## Aufbau

| Ordner | Inhalt |
|---|---|
| `toolkit/` | gemeinsamer Werkzeugkasten (Python, `css/`, `js/`); `build/notebook.py` baut jedes Notebook, `chapters/` hält gemeinsame Kapitel-Teile |
| `notebooks/vorlage/` | die Vorlage: jeder Baustein einmal — Prüfstrecke für alles |
| `notebooks/<id>/` | Notebooks: `notebook.toml` (Titel, Ausgabename, Kapitelliste) + `chapters/` (nur der Inhalt) |
| `tests/` | Suiten und Regressionstests (Playwright, echtes JupyterLab) |
| `repo/` | Vorlagen für die spätere Veröffentlichung (Lite-Seite) |

Stand: v1.82 (19.10.2026). Arbeitsweise und Runden: Claude-Projekt „DigiChem | Sase“.
