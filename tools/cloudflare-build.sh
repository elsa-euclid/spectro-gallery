#!/bin/sh
# Build step for Cloudflare Pages: copy only the website into dist/.
#   Build command:          sh tools/cloudflare-build.sh
#   Build output directory: dist
set -e
rm -rf dist
mkdir -p dist
cp index.html credits.html Elsa-BW-Transparent-reverse.png _headers LICENSE dist/
cp -R lib data hips dist/
# Leftovers that should never be published.
find dist \( -name '.DS_Store' -o -name '.ipynb_checkpoints' \) -prune -exec rm -rf {} +
echo "dist: $(find dist -type f | wc -l) files, $(du -sh dist | cut -f1)"
