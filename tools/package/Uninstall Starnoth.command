#!/bin/sh
# Double-click in Finder to remove Starnoth (the add-on and its starmap route line).
cd "$(dirname "$0")" || exit 1
echo "=== Remove Starnoth ==="
echo
printf "Remove the Starnoth add-on from Wesnoth? [y/N] "
read -r answer
case "$answer" in
    [Yy]*) ./install.sh --uninstall ;;
    *) echo "Nothing was changed." ;;
esac
echo
printf "Press Return to close this window. "
read -r _
