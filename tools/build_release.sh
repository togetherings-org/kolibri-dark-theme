#!/usr/bin/env bash
# Builds the files for a release into dist/: the plugin as one installable file (.whl), and SHA256SUMS.
# The Checks workflow runs it on every change, and the Release workflow attaches what it makes.
# Needs Python with the "build" package.
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf dist build
# The commit's time, not today's, so building the same commit again gives the same dates in the file.
SOURCE_DATE_EPOCH="$(git log -1 --format=%ct)"
export SOURCE_DATE_EPOCH
python -m build --wheel --outdir dist
rm -rf build

# Every file of the plugin has to be in it: one left out of pyproject.toml would only show once it's installed.
python - <<'PY'
import glob, subprocess, sys, zipfile
wheel, = glob.glob("dist/*.whl")
packed = set(zipfile.ZipFile(wheel).namelist())
tracked = subprocess.run(["git", "ls-files", "kolibri_dark_theme"], capture_output=True, text=True, check=True).stdout.split()
missing = [name for name in tracked if name not in packed]
if missing or not tracked:
    sys.exit("Not in %s: %s" % (wheel, ", ".join(missing) or "the plugin"))
print("%s has all %d files of the plugin" % (wheel, len(tracked)))
PY

(cd dist && sha256sum -- *.whl > SHA256SUMS && cat SHA256SUMS)
