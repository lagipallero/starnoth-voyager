#!/bin/sh
# Build the player zips: dist/Starnoth-<version>-macOS.zip and dist/Starnoth-<version>-Windows.zip, each with
# the add-on plus a double-click installer. Run after `python3 tools/build.py`. The zips can be shared with
# anyone who has Wesnoth 1.18.
#
#   ./tools/package.sh            build both
#   ./tools/package.sh macos      build only the macOS zip
#   ./tools/package.sh windows    build only the Windows zip
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="$(sed -n 's/^version="\(.*\)"/\1/p' "$ROOT/Starnoth/_server.pbl")"
PLATFORMS="${1:-macos windows}"

stage() {  # stage NAME -> fresh staging folder with the add-on and the route images
    STAGE="$ROOT/dist/$1"
    rm -rf "$STAGE" "$ROOT/dist/$1.zip"
    mkdir -p "$STAGE"
    ditto "$ROOT/Starnoth" "$STAGE/Starnoth"
    ditto "$ROOT/userdata-overrides" "$STAGE/userdata-overrides"
    find "$STAGE" -name .DS_Store -delete
}

finish() {  # finish NAME
    rm -rf "$ROOT/dist/$1"
    echo "Built $ROOT/dist/$1.zip ($(du -h "$ROOT/dist/$1.zip" | cut -f1))"
}

for platform in $PLATFORMS; do
    case "$platform" in
    macos)
        NAME="Starnoth-$VERSION-macOS"
        stage "$NAME"
        cp "$ROOT/install.sh" "$STAGE/install.sh"
        cp "$ROOT/tools/package/Install Starnoth.command" "$ROOT/tools/package/Uninstall Starnoth.command" "$STAGE/"
        sed "s/@VERSION@/$VERSION/" "$ROOT/tools/package/READ ME FIRST.txt" > "$STAGE/READ ME FIRST.txt"
        chmod +x "$STAGE/install.sh" "$STAGE/"*.command
        # ditto keeps the executable bits that Finder needs to run the .command files
        (cd "$ROOT/dist" && ditto -c -k --sequesterRsrc --keepParent "$NAME" "$NAME.zip")
        finish "$NAME"
        ;;
    windows)
        NAME="Starnoth-$VERSION-Windows"
        stage "$NAME"
        WIN="$ROOT/tools/package/windows"
        # Windows tools want CRLF line endings (cmd.exe misreads .bat files without them).
        for f in install.ps1 "Install Starnoth.bat" "Uninstall Starnoth.bat" "READ ME FIRST.txt"; do
            sed "s/@VERSION@/$VERSION/" "$WIN/$f" | perl -pe 's/\r?\n/\r\n/' > "$STAGE/$f"
        done
        # --norsrc: no __MACOSX folder or ._ files to confuse Windows users
        (cd "$ROOT/dist" && ditto -c -k --norsrc --noextattr --keepParent "$NAME" "$NAME.zip")
        finish "$NAME"
        ;;
    *) echo "Unknown platform: $platform (use macos or windows)"; exit 2 ;;
    esac
done
