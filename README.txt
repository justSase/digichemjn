DigiChemJN — Quellen-Bündel (Stand 2026-10-27, v1.84)

Arbeitsweise, Bauen, Prüfen: Projekt-Anweisungen + plan/STOP.md, plan/ZIELPLAN.md.
Bauen:  python3 toolkit/build/notebook.py <id>   (alle: sh build_all.sh)
Ausgang A (E36): jeder Bau legt dist/huelle/<TOOLKIT_VERSION>/ + dist/inhalt/<id>/<NB_VERSION>/ an (toolkit/paket.py; DIGICHEM_DIST=0 lässt es weg). dist/ gehört nicht ins Bündel.
Packen: python3 pack_bundle.py pack <baum> notebooks/quellen-buendel.txt
Alte Schnappschüsse und Notizen (24.09.): PC Desktop\DigiChem\Archiv\nur-im-buendel\2026-10-08\
