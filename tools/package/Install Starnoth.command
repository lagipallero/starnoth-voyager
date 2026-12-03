#!/bin/sh
# Double-click in Finder to install or update Starnoth.
cd "$(dirname "$0")" || exit 1
echo "=== Starnoth installer ==="
echo
./install.sh --interactive
echo
printf "Press Return to close this window. "
read -r _
