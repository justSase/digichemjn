# Retired: tests that drove the Lab document in JupyterLab

Moved here on 24.12.2026 (track T, package 2) when the Lab document's page chrome was removed
(Sase's decision, 24.12.2026 12:54): Lab stylesheet css/01-14, page script 01-jump, panel 10-19-rail,
loading view 02-loading.

These scripts open a notebook in a running JupyterLab (or code-server) and press keys, drag the panel,
check covers, inputs, tables, formulas or capture the Lab stylesheet and scripts. What they test no
longer exists, so they cannot pass and are not run by tests/run_regress.py.

Still active (not here): the Python tests on a build with cargo (DIGICHEM_LAB=1 DIGICHEM_DIST=0):
test_answers, test_fixed, test_gating, test_loesung, test_merge, test_modes, test_nb, test_portable,
regress/nb_lab_*, nb_bau_antwort, py_e25_c, py_e38a_p4. They check Python code that still fills the
reading version and daten.json in every build. tests/lab_keys.py stays in tests/ because other
scripts import its helpers (CHROME, ensure_lab).
