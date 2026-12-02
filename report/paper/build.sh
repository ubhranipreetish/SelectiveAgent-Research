#!/bin/sh
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rmdir "$build" 2>/dev/null || true' EXIT
SOURCE_DATE_EPOCH=1796169600 tectonic -X compile --untrusted --bundle https://relay.fullyjustified.net/default_bundle_v33.tar --outdir "$build" main.tex
mv "$build/main.pdf" integrated-report.pdf
