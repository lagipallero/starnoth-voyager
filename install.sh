#!/bin/sh
# Copy the Starnoth add-on into Wesnoth's user data directory (macOS / Linux).
# Re-run after every `python3 tools/build.py`.
# Usage: ./install.sh [path/to/wesnoth/userdata]
#        ./install.sh --remove-overrides [path]   (restore Wesnoth's own footprint images)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

REMOVE_OVERRIDES=""
if [ "$1" = "--remove-overrides" ]; then
    REMOVE_OVERRIDES=1
    shift
fi

if [ -n "$1" ]; then
    USERDATA="$1"
else
    # The Steam/App Store build is sandboxed, so its data lives in a container.
    for d in "$HOME/Library/Application Support/Wesnoth_1.18" \
             "$HOME/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.18" \
             "$HOME/Library/Application Support/Wesnoth_1.20" \
             "$HOME/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.20" \
             "$HOME/.local/share/wesnoth/1.18" \
             "$HOME/.local/share/wesnoth/1.20"; do
        [ -d "$d" ] && USERDATA="$d"
    done
fi

if [ -z "$USERDATA" ]; then
    echo "Could not find Wesnoth's user data folder. Start Wesnoth once, or pass the path:"
    echo "  ./install.sh \"\$HOME/Library/Application Support/Wesnoth_1.18\""
    exit 1
fi

mkdir -p "$USERDATA/data/add-ons"
TARGET="$USERDATA/data/add-ons/Starnoth"
# Copy rather than symlink: the sandboxed app cannot follow links outside its container.
# (rsync gets EINTR inside the macOS app container, so do a fresh copy.)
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
    echo "Install failed: the copy does not match. Quit Wesnoth and run ./install.sh again."
    exit 1
fi
echo "Installed Starnoth into $TARGET"

# Global image overrides (the starmap route line replaces Wesnoth's footprints in every game).
if [ -d "$HERE/userdata-overrides/images/footsteps" ]; then
    if [ -n "$REMOVE_OVERRIDES" ]; then
        for f in "$HERE"/userdata-overrides/images/footsteps/*.png; do
            rm -f "$USERDATA/images/footsteps/$(basename "$f")"
        done
        echo "Removed the starmap route images; Wesnoth's footprints are back."
    else
        mkdir -p "$USERDATA/images/footsteps"
        cp "$HERE"/userdata-overrides/images/footsteps/*.png "$USERDATA/images/footsteps/"
        echo "Installed starmap route images into $USERDATA/images/footsteps (all Wesnoth games)"
    fi
fi
