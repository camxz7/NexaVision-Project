#!/bin/sh
set -eu
# Finder may launch with a minimal PATH. Include common Python locations.
PATH="/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/Current/bin:$PATH"
export PATH
cd "$(dirname "$0")/../Resources"
for py in python3 /usr/bin/python3; do
    if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
        exec "$py" puente.py "$@"
    fi
done
msg='NexaVision necesita Python 3.9 o posterior. Instala Python desde python.org y vuelve a abrir la app.'
printf '%s\n' "$msg" >&2
if [ "$(uname -s)" = Darwin ] && command -v osascript >/dev/null 2>&1; then
    osascript -e 'display alert "NexaVision" message "Instala Python 3.9 o posterior desde python.org y vuelve a abrir la app." as critical' || :
fi
exit 1
