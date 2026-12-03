#!/bin/sh
# Install (or remove) the Starnoth add-on for Battle for Wesnoth (macOS / Linux).
#
#   ./install.sh                     install / update the add-on and the starmap route line
#   ./install.sh --no-overrides      install the add-on only (keep Wesnoth's footprints)
#   ./install.sh --remove-overrides  put Wesnoth's own footprint images back
#   ./install.sh --uninstall         remove the add-on and the route line
#   ./install.sh [options] PATH      use this Wesnoth user-data folder instead of finding it
#
# "Install Starnoth.command" runs this with --interactive: it then asks before changing anything outside the
# add-on, starts Wesnoth once if it has never been run, and offers to open the game at the end.
# Re-run after every `python3 tools/build.py`.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

MODE=install
OVERRIDES=yes
INTERACTIVE=""
USERDATA=""
for arg in "$@"; do
    case "$arg" in
        --remove-overrides) MODE=remove-overrides ;;
        --uninstall) MODE=uninstall ;;
        --no-overrides) OVERRIDES=no ;;
        --interactive) INTERACTIVE=1 ;;
        -*) echo "Unknown option: $arg"; exit 2 ;;
        *) USERDATA="$arg" ;;
    esac
done

ask() {  # ask "question" default(y/n) -> exit status 0 for yes
    [ -z "$INTERACTIVE" ] && { [ "$2" = y ]; return; }
    if [ "$2" = y ]; then printf "%s [Y/n] " "$1"; else printf "%s [y/N] " "$1"; fi
    read -r answer || answer=""
    case "$answer" in
        [Yy]*) return 0 ;;
        [Nn]*) return 1 ;;
        *) [ "$2" = y ] ;;
    esac
}

find_userdata() {
    # The Steam / App Store build is sandboxed, so its data lives in a container.
    found=""
    for d in "$HOME/Library/Application Support/Wesnoth_1.18" \
             "$HOME/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.18" \
             "$HOME/Library/Application Support/Wesnoth_1.20" \
             "$HOME/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.20" \
             "$HOME/.local/share/wesnoth/1.18" \
             "$HOME/.local/share/wesnoth/1.20"; do
        [ -d "$d" ] && found="$d"
    done
    echo "$found"
}

find_app() {
    for a in "$HOME/Library/Application Support/Steam/steamapps/common/wesnoth/The Battle for Wesnoth.app" \
             "/Applications/The Battle for Wesnoth.app" "/Applications/Wesnoth.app"; do
        [ -d "$a" ] && { echo "$a"; return; }
    done
    command -v mdfind >/dev/null 2>&1 && mdfind "kMDItemCFBundleIdentifier == 'org.wesnoth.Wesnoth'" 2>/dev/null | head -1
}

wesnoth_running() {
    pgrep -xi 'wesnoth|the battle for wesnoth|the battle for' >/dev/null 2>&1
}

[ -z "$USERDATA" ] && USERDATA="$(find_userdata)"

if [ -z "$USERDATA" ]; then
    APP="$(find_app)"
    if [ -n "$INTERACTIVE" ] && [ -n "$APP" ]; then
        echo "Wesnoth has not been started yet, so its folders do not exist."
        echo "Starting Wesnoth once now... (you can quit it again once it shows the main menu)"
        open "$APP"
        i=0
        while [ $i -lt 180 ] && [ -z "$(find_userdata)" ]; do sleep 1; i=$((i + 1)); done
        USERDATA="$(find_userdata)"
    fi
fi
if [ -z "$USERDATA" ]; then
    echo
    echo "Could not find Wesnoth's user data folder."
    if [ -z "$(find_app)" ]; then
        echo "Is Battle for Wesnoth installed? Get it from Steam or https://www.wesnoth.org, start it once, then run this again."
    else
        echo "Start Wesnoth once (until the main menu appears), then run this again."
    fi
    echo "Or pass the folder shown in Wesnoth's Game Version dialog (Paths -> User Data):"
    echo "  ./install.sh \"\$HOME/Library/Application Support/Wesnoth_1.18\""
    exit 1
fi
TARGET="$USERDATA/data/add-ons/Starnoth"

remove_overrides() {
    if [ -d "$HERE/userdata-overrides/images/footsteps" ]; then
        for f in "$HERE"/userdata-overrides/images/footsteps/*.png; do
            rm -f "$USERDATA/images/footsteps/$(basename "$f")"
        done
        echo "Removed the starmap route line; Wesnoth's footprints are back."
    fi
}

if [ "$MODE" = uninstall ]; then
    rm -rf "$TARGET"
    echo "Removed the Starnoth add-on from $TARGET"
    remove_overrides
    echo "Done. Restart Wesnoth if it is open."
    exit 0
fi
if [ "$MODE" = remove-overrides ]; then
    remove_overrides
    exit 0
fi

if wesnoth_running; then
    echo "Note: Wesnoth is open. The install works anyway, but restart Wesnoth afterwards to load the add-on."
fi

mkdir -p "$USERDATA/data/add-ons"
# Copy rather than symlink: the sandboxed app cannot follow links outside its container.
# Copying into the container is sometimes interrupted (EINTR), e.g. while Wesnoth is
# running, so retry a few times and verify the result.
for attempt in 1 2 3 4 5; do
    rm -rf "$TARGET"
    if command -v ditto >/dev/null 2>&1; then
        ditto "$HERE/Starnoth" "$TARGET" 2>/dev/null && diff -rq "$HERE/Starnoth" "$TARGET" >/dev/null && break
    else
        cp -R "$HERE/Starnoth" "$TARGET" 2>/dev/null && diff -rq "$HERE/Starnoth" "$TARGET" >/dev/null && break
    fi
    echo "Copy interrupted, retrying ($attempt)..."
    sleep 1
done
if ! diff -rq "$HERE/Starnoth" "$TARGET" >/dev/null; then
    echo "Install failed: the copy does not match. Quit Wesnoth and run the installer again."
    exit 1
fi
# Files from a downloaded zip carry macOS's quarantine flag; the game does not need it.
command -v xattr >/dev/null 2>&1 && xattr -dr com.apple.quarantine "$TARGET" 2>/dev/null || true
echo "Installed Starnoth into $TARGET"

# The starmap route line replaces Wesnoth's footprint images, which an add-on cannot do itself, so it applies
# to every Wesnoth game while installed.
if [ "$OVERRIDES" = yes ] && [ -d "$HERE/userdata-overrides/images/footsteps" ]; then
    if [ -n "$INTERACTIVE" ]; then
        echo
        echo "Starnoth can also draw planned moves as a glowing blue starmap course instead of footprints."
        echo "This changes the footprints in ALL Wesnoth games (Uninstall Starnoth.command puts them back)."
    fi
    if ask "Install the starmap route line?" y; then
        mkdir -p "$USERDATA/images/footsteps"
        cp "$HERE"/userdata-overrides/images/footsteps/*.png "$USERDATA/images/footsteps/"
        echo "Installed starmap route images into $USERDATA/images/footsteps (all Wesnoth games)"
    fi
fi

if [ -n "$INTERACTIVE" ]; then
    echo
    echo "All done! In Wesnoth: Multiplayer -> Local Game, choose the Starnoth era, then a Starnoth map."
    APP="$(find_app)"
    if wesnoth_running; then
        echo "Wesnoth is open: quit and restart it to load Starnoth."
    elif [ -n "$APP" ] && ask "Open Wesnoth now?" y; then
        open "$APP"
    fi
fi
