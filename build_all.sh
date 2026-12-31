#!/bin/sh
# Rebuild EVERY notebook (all folders in notebooks/ with a notebook.toml). The toolkit
# is shared, so a change to it only reaches a notebook once that notebook is rebuilt:
# always build all of them, never a single one on its own before a release.
set -e
cd "$(dirname "$0")"
python3 toolkit/build/notebook.py all
